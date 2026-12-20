#!/usr/bin/env bash
# Read-only weekly audit. Use the same Python standard library as scripts/lint.py.
set -euo pipefail
umask 077
export PYTHONDONTWRITEBYTECODE=1
exec python3 - "$@" <<'PY'
import argparse
import json
import os
from pathlib import Path
import re
import shutil
import socket
import subprocess
import sys
import tempfile
from urllib.parse import unquote, urlsplit

home = Path.home()
data_home = Path(os.environ.get("XDG_DATA_HOME") or home / ".local/share")
state_home = Path(os.environ.get("XDG_STATE_HOME") or home / ".local/state")
parser = argparse.ArgumentParser(prog="catalog-health.sh", description="Audit catalog content, routing and installed hosts.")
parser.add_argument("--repo", type=Path, metavar="DIR", default=home / "projects/agent-catalog")
parser.add_argument("--out-dir", type=Path, metavar="DIR", default=state_home / "agent-catalog")
parser.add_argument("--local-only", action="store_true", help="skip all host checks")
parser.add_argument("--json", action="store_true", help="print the JSON report")
args = parser.parse_args()
repo, out = args.repo.resolve(), args.out_dir.resolve()
binary = os.environ.get("CATALOG_BIN") or "catalog"
if not shutil.which(binary):
    parser.error(f"catalog executable not found: {binary} (set CATALOG_BIN or PATH)")
if out.is_relative_to(repo) or out.is_relative_to((data_home / "agent-catalog").resolve()):
    parser.error("report directory must be outside the repository and installed catalog")
md_path, json_path = out / "health-latest.md", out / "health-latest.json"
if md_path.is_symlink() or json_path.is_symlink():
    parser.error("refusing to replace a report symlink")

errors, warnings = [], []
checks, hosts, vendors = {}, {}, {}


def check(label, *command):
    # Force eval's in-memory fallback: opening the normal FTS cache can write fts.db.
    run = subprocess.run(command, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                         text=True, env=dict(os.environ, XDG_CACHE_HOME=os.devnull))
    checks[label] = {"exit_code": run.returncode, "output": run.stdout.strip()}
    if run.returncode:
        errors.append(f"{label} failed (exit {run.returncode})")
    return run.stdout


check("python lint", "python3", repo / "scripts/lint.py")
catalog = (binary, "--root", repo)
lint = check("catalog lint", *catalog, "lint")
match = re.search(r"\b(\d+)/400 expanded tokens\b", lint)
tokens = int(match[1]) if match else None
if tokens is None or tokens > 400:
    errors.append("missing or excessive expanded token count (limit 400)")

expected, ids, owners = set(), set(), {}
suites = sorted(repo.glob("tests/routing-*.json"))
if not suites:
    errors.append("no routing suites found")
for path in suites:
    check(path.name, *catalog, "eval", "--suite", path)
    try:
        suite = json.loads(path.read_text(encoding="utf-8"))
        cases = suite if isinstance(suite, list) else suite["cases"]
        expected.update(case["expect"] for case in cases if "expect" in case)
    except (OSError, ValueError, KeyError, TypeError) as exc:
        errors.append(f"{path.name}: invalid suite: {exc}")

for path in sorted([*repo.glob("active/*/catalog.json"), *repo.glob("library/*/*/catalog.json")]):
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        ident = data["id"]
        if not isinstance(ident, str) or not ident:
            raise ValueError("invalid catalog ID")
        ids.add(ident)
        aliases = data["aliases"]
        if not isinstance(aliases, list):
            raise ValueError("aliases must be a list")
        for field, values in (("summary", [data["summary"]]), ("alias", aliases)):
            for value in values:
                key = (field, " ".join(value.casefold().split()))
                owner = owners.setdefault(key, ident)
                if owner != ident:
                    errors.append(f"duplicate {field}: {owner} and {ident}")
        vendor = path.parent / "vendor"
        if vendor.is_dir():
            vendors[ident] = {"path": str(vendor.relative_to(repo)), "version": data["version"],
                              "source": {k: data["source"][k] for k in ("repo", "commit")}}
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as exc:
        errors.append(f"{path.relative_to(repo)}: invalid manifest: {exc}")

missing = sorted(ids - expected)
coverage = {"covered": len(ids & expected), "total": len(ids), "missing": missing}
if not ids:
    errors.append("no catalog IDs found")
if missing:
    errors.append("missing routing cases: " + ", ".join(missing))

# Assemble retired model tokens dynamically so hygiene scanners do not flag this detector.
banned_tokens = (
    "-".join(("deepseek", "v4", "pro")),
    "-".join(("gemini", "4", "hydrogen")),
    "-".join(("claude", "sonnet")),
    r"\bdf3\b",
)
stale = re.compile("|".join(banned_tokens), re.I)
retired_warn = re.compile(r"\bdevin\b", re.I)
fences = re.compile(r"^ {0,3}(`{3,}|~{3,})[^\n]*\n.*?(?:^ {0,3}\1[ \t]*$|\Z)", re.M | re.S)
links = re.compile(r"(?:\[[^\]\n]*\]\(\s*|^ {0,3}\[[^\]\n]+\]:\s*)(<[^>\n]+>|[^\s)]+)", re.M)
text_exts = {".md", ".json", ".yaml", ".yml", ".py", ".sh", ".txt", ".css", ".html", ".js", ".mjs", ".ts", ".tsx", ".toml", ".csv", ".go", ".lean"}
for root in (repo / "active", repo / "library"):
    for path in sorted(root.rglob("*")):
        rel = path.relative_to(repo)
        if "vendor" in rel.parts or path.is_symlink() or not path.is_file() or path.suffix.lower() not in text_exts:
            continue
        try:
            text = path.read_text(encoding="utf-8", errors="replace")
            for name in sorted(set(stale.findall(text))):
                errors.append(f"{rel}: stale model or tool: {name}")
            for name in sorted(set(retired_warn.findall(text))):
                warnings.append(f"{rel}: mention of disabled client/tool: {name}")
            prose = fences.sub("", text)
            if "file://" in prose.casefold():
                errors.append(f"{rel}: forbidden file:// URI")
            if path.suffix.lower() == ".md":
                for raw in links.findall(prose):
                    url = urlsplit(raw.strip("<>"))
                    if url.scheme or url.netloc or not url.path:
                        continue
                    dest = (path.parent / unquote(url.path)).resolve()
                    if not dest.is_relative_to(repo) or not dest.exists():
                        errors.append(f"{rel}: broken relative link: {raw}")
        except (OSError, RuntimeError, ValueError) as exc:
            errors.append(f"{rel}: {exc}")

# Run the identical probe locally and over stdin on each remote. Only SSH itself
# may return 255; a failed doctor is a reachable host failure, not a warning.
probe = r'''
import json, os, subprocess, sys
from pathlib import Path
role, binary = sys.argv[1:]
home = Path.home().resolve()
os.environ["PATH"] += os.pathsep + str(home / ".local/bin")
def _xdg(env, fallback):
    val = os.environ.get(env, "")
    return Path(val) if val and os.path.isabs(val) else home / fallback
data_dir = _xdg("XDG_DATA_HOME", ".local/share") / "agent-catalog"
state_dir = _xdg("XDG_STATE_HOME", ".local/state") / "agent-catalog"
current = data_dir / "current"
status = state_dir / "agent-catalog-status.json"
result = {"role": role, "link_ok": False, "doctor_healthy": False}
try:
    revision = json.loads(status.read_text(encoding="utf-8"))["installed_revision"]
    result["installed_revision"] = revision
    target = current.resolve(strict=True)
    result["current"] = str(target)
    releases_dir = (current.parent / "releases").resolve()
    result["link_ok"] = (current.is_symlink() and target.is_dir() and
                         target.parent == releases_dir and target.name == revision)
except (OSError, ValueError, TypeError, KeyError, RuntimeError) as exc:
    result["link_error"] = str(exc)
try:
    doctor = subprocess.run([binary, "doctor", "--profile", role, "--json"],
                            capture_output=True, text=True, timeout=30)
    result["doctor_exit"] = doctor.returncode
    result["doctor_healthy"] = doctor.returncode == 0 and json.loads(doctor.stdout)["healthy"] is True
except (OSError, ValueError, TypeError, KeyError, subprocess.TimeoutExpired) as exc:
    result["doctor_error"] = str(exc)
result["status"] = "drift" if not result["link_ok"] else "healthy" if result["doctor_healthy"] else "unhealthy"
print(json.dumps(result))
'''


OFFLINE_OR_AUTH_SSH = re.compile(
    r"permission denied|connection refused|connection timed out|operation timed out|"
    r"could not resolve hostname|name or service not known|no route to host|"
    r"network is unreachable|host is down|connection closed|connection reset by peer",
    re.I,
)
HOST_KEY_SSH = re.compile(
    r"host key verification failed|remote host identification has changed|"
    r"offending .* key|known_hosts",
    re.I,
)


def inspect_host(host, role, remote):
    if remote:
        cmd = ["ssh", "-o", "BatchMode=yes", "-o", "ConnectTimeout=5",
               "-o", "StrictHostKeyChecking=yes", "-o", "UpdateHostKeys=no",
               host, "python3", "-B", "-", role, "catalog"]
    else:
        cmd = [sys.executable, "-B", "-", role, binary]
    try:
        run = subprocess.run(cmd, input=probe, capture_output=True, text=True, timeout=45)
        if remote and run.returncode == 255:
            reason = (run.stderr or "").strip().splitlines()
            detail = reason[-1][:160] if reason else "ssh exit 255"
            if HOST_KEY_SSH.search(run.stderr or "") or not OFFLINE_OR_AUTH_SSH.search(run.stderr or ""):
                errors.append(f"{host}: ssh failed ({detail})")
                return {"role": role, "status": "error", "error": detail}
            warnings.append(f"{host}: unreachable ({detail})")
            return {"role": role, "status": "unreachable", "reason": detail}
        run.check_returncode()
        result = json.loads(run.stdout)
        if result["status"] != "healthy":
            errors.append(f"{host}: {result['status']}")
        return result
    except (OSError, subprocess.SubprocessError, ValueError, TypeError, KeyError) as exc:
        errors.append(f"{host}: probe failed: {exc}")
        return {"role": role, "status": "error"}


if not args.local_only:
    roles = {"cloud-worker": "worker", "cloud-hub": "hub", "laptop": "laptop"}
    local = os.environ.get("CATALOG_HOST") or socket.gethostname().split(".")[0]
    local_role = roles.get(local, local)
    if local_role not in roles.values():
        errors.append(f"unknown local host {local}; set CATALOG_HOST")
    else:
        hosts[local] = inspect_host(local, local_role, False)
    for host in sorted(roles):
        if roles[host] != local_role:
            hosts[host] = inspect_host(host, roles[host], True)
    local_rev = hosts.get(local, {}).get("installed_revision")
    if local_rev:
        for host, info in hosts.items():
            if host == local or info.get("status") in ("unreachable", "error"):
                continue
            rem_rev = info.get("installed_revision")
            if rem_rev and rem_rev != local_rev:
                info["status"] = "drift"
                msg = f"{host}: revision drift ({rem_rev[:8]} != {local_rev[:8]})"
                if msg not in errors:
                    errors.append(msg)

status = "FAIL" if errors else "PASS"
report = {"status": status, "checks": checks, "expanded_tokens": tokens, "coverage": coverage,
          "vendors": vendors, "hosts": hosts, "errors": errors, "warnings": warnings}
summary = (f"{status}: {tokens}/400 expanded tokens, {coverage['covered']}/{len(ids)} IDs covered, "
           f"{len(suites)} suites, {len(vendors)} vendored packages, {len(errors)} errors, {len(warnings)} warnings")
lines = ["# Catalog health", "", summary, "", "## Checks", ""]
for name, check_result in checks.items():
    lines.extend([f"### {name}", "", "```", check_result["output"], "```", ""])
lines.extend(["## Hosts", "", *[
    f"- {name}: {r['status']}" + (f" (rev `{r['installed_revision'][:8]}`)" if r.get("installed_revision") else "")
    for name, r in hosts.items()
]])
if args.local_only:
    lines.append("Skipped (--local-only).")
lines.extend(["", "## Findings", ""])
lines.extend([f"- {msg}" for msg in errors + warnings] or ["None."])
lines.extend(["", "## Vendored packages", ""])
for name, item in sorted(vendors.items()):
    source = item["source"]
    lines.append(f"- `{item['path']}` ({name} {item['version']}): {source['repo']} @ `{source['commit']}`")


def publish(path, text):
    tmp = tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=out, delete=False)
    try:
        with tmp:
            os.fchmod(tmp.fileno(), 0o600)
            tmp.write(text)
        os.replace(tmp.name, path)  # Atomic same-directory mv, never follow the destination.
    except OSError:
        Path(tmp.name).unlink(missing_ok=True)
        raise


payload = json.dumps(report, ensure_ascii=False, indent=2, sort_keys=True) + "\n"
try:
    out.mkdir(parents=True, exist_ok=True)
    publish(md_path, "\n".join(lines) + "\n")
    publish(json_path, payload)
except OSError as exc:
    sys.exit(f"cannot publish catalog health reports: {exc}")
if args.json:
    print(payload, end="")
else:
    print(summary, *errors, *warnings, md_path, json_path, sep="\n")
sys.exit(1 if errors else 0)
PY
