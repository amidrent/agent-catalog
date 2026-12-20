# P4-W0: Platform v4 Wave 0 — Operational Recipes, Colab Wrapper Traps, and `D-137` Alignment (`agent-catalog`)

## 1. Context and Goal

This is the repository-relative Stage 2 specification for **Platform v4 Wave 0** (§1.2 of the owner-approved Platform v4 master contract `v1.3`). It updates two existing `library/ops/` wrappers and adds three portable public operational recipe skills so agents across all hosts can retrieve verified runtime procedures on demand without repeating known failure traps:

1. Add portable operational traps to the local wrapper `library/ops/colab-operator/SKILL.md` without modifying vendored upstream files under `library/ops/colab-operator/vendor/` or altering the vendored SHA-256 lock.
2. Align `library/ops/team-lead-contract/SKILL.md` with narrowed `D-137` (`security_audit` scope for OpenAI exclusions).
3. Add three new portable public Schema 2 recipe packages under `library/ops/`: `ml-gpu-runtime`, `herdr-ops` (including the exact `--ro` agent matrix and rejected flag combinations), and `provider-quirks`, register them sequentially in `library/ops/INDEX.md`, and prove top-k routing discoverability for all four recipes (`colab-operator`, `ml-gpu-runtime`, `herdr-ops`, `provider-quirks`) in `tests/routing-ops-recipes.json` wired into `cmd/catalog/main_test.go`.

## 2. Public Hygiene, Schema & Boundary Invariants

- **Portable public prose only:** Zero hostnames, zero usernames, zero private filesystem paths, zero thread IDs (`thr_*`), zero `file://` URLs, zero secrets/tokens, and zero retired model identifiers that trigger `dfc hygiene-check`.
- **Protected paths untouched:** Do NOT modify `active/`, `scripts/`, `AGENTS.md`, or `library/ops/colab-operator/vendor/`.
- **Vendor SHA-256 lock preserved:** In `library/ops/colab-operator/catalog.json`, keep `"source"` (including `commit`, `tree`, `include`, and `sha256: "41f7a7de25ef83b9109d50c9805897a20fd7dc7d4e4c87a022a1ac138c743711"`) and `"runtime"` strictly unchanged.
- **Frontmatter & Owning-Index Chain (`scripts/lint.py`):**
  - YAML frontmatter (`name` matching folder ID, `description` 1–1024 chars) applies strictly to **local package `SKILL.md` entries** (never to vendored upstream files under `vendor/`).
  - Follow the actual owning-index chain enforced by `scripts/lint.py`: each package's `INDEX.md` links its own local/vendored files, and `library/ops/INDEX.md` links each package's `<id>/INDEX.md` (do NOT list individual files directly in `library/ops/INDEX.md` or edit unrelated indexes).
  - All authored Markdown uses plain English and standard relative repository links only.
- **`D-103` Atomicity:** Every ticket modifies at most 4 primary files (excluding index files and test files) and leaves the repository green on `python3 scripts/lint.py` and `go test -race -count=1 ./...`.

## 3. Ticket Specifications (5 Cohesive Atomic Tickets)

### Ticket `P4W0-01`: Update `colab-operator` Local Wrapper and `team-lead-contract` (`D-137`)
- **Primary files:** 4 (`2 × SKILL.md`, `2 × catalog.json`) + 1 package index. Runs in parallel with `P4W0-02`.
- **`allowed_paths`:**
  - `library/ops/colab-operator/SKILL.md`
  - `library/ops/colab-operator/INDEX.md`
  - `library/ops/colab-operator/catalog.json`
  - `library/ops/team-lead-contract/SKILL.md`
  - `library/ops/team-lead-contract/catalog.json`
- **Requirements:**
  1. **`library/ops/colab-operator/SKILL.md`:** Preserve existing YAML frontmatter (`name: colab-operator`), relative link to `vendor/skills/colab-operator/SKILL.md`, and the existing 5-step operational guidance. Add a concise `## Operational traps` section covering:
     - Always pass a script file via `colab exec -f <script.py>` (positional inline code strings fail with unexpected extra argument errors).
     - Stream child subprocess output line-by-line (e.g., `subprocess.Popen(..., stdout=PIPE, stderr=STDOUT)` with flushed reads) so buffered stdout does not hide live progress or hang diagnostics.
     - Stop named sessions with `colab stop -s <name>` (use the `-s` flag, not a positional session name).
     - Inspect compute unit burn with `colab usage` before and after metered runs.
     - Preflight GPU VRAM and precision before coding controllers: 32B BF16 weights (~65 GB) do not fit on 40 GB A100 GPUs and Ampere lacks native FP8; verify H100 80 GB/FP8 availability or pin a 4-bit quantized (AWQ/GPTQ) checkpoint on A100 first.
  2. **`library/ops/colab-operator/INDEX.md`:** Preserve all existing links (`SKILL.md`, `catalog.json`, `vendor/LICENSE`, `vendor/skills/colab-operator/SKILL.md`) and mention the local operational traps section.
  3. **`library/ops/colab-operator/catalog.json`:** Add concise discovery tags (`"colab exec"`, `"colab stop"`, `"colab usage"`, `"VRAM FP8"` in `tags.en`; `"ошибки colab exec"`, `"расход VRAM"` in `tags.ru`) while leaving `"schema"`, `"id"`, `"tier"`, `"cluster"`, `"discovery"`, `"version"`, `"entry"`, `"summary"`, `"aliases"`, `"source"` (including `sha256`), `"runtime"`, `"network"`, and `"effects"` strictly unchanged.
  4. **`library/ops/team-lead-contract/SKILL.md`:** Preserve all existing sections and update the `D-88` bullet under `## Review and fast-track rules` (line 36) to match narrowed `D-137` (`security_audit`): exclude OpenAI from all roles and retries ONLY for tasks with live offensive red-team, prompt-injection fuzzing, or CVE-exploit harnesses (stop fail-closed if no eligible provider is available); explicitly state that ordinary defensive code, sandboxes, `bwrap`, authentication, webhooks, and code or spec review are permitted on OpenAI.
  5. **`library/ops/team-lead-contract/catalog.json`:** Bump `"version"` from `"1.0.0"` to `"1.1.0"` while keeping all other fields unchanged.

### Ticket `P4W0-02`: Add `ml-gpu-runtime` Portable Recipe and Register in `library/ops/INDEX.md`
- **Primary files:** 2 (`SKILL.md`, `catalog.json`) + 2 index files. Runs in parallel with `P4W0-01`.
- **`allowed_paths`:**
  - `library/ops/ml-gpu-runtime/SKILL.md`
  - `library/ops/ml-gpu-runtime/INDEX.md`
  - `library/ops/ml-gpu-runtime/catalog.json`
  - `library/ops/INDEX.md`
- **Requirements:**
  1. Create Schema 2 local package `ml-gpu-runtime` (`SKILL.md` with YAML frontmatter `name: ml-gpu-runtime`, `INDEX.md` linking `SKILL.md` and `catalog.json`, `catalog.json` with `schema: 2`, `tier: "library"`, `cluster: "ops"`, `discovery: "search"`, `version: "1.0.0"`, `entry: "SKILL.md"`, EN/RU tags, `source: {"mode": "local", "license": "MIT", "notices": []}`, `runtime: {"kind": "none", "requires": [], "commands": {}, "hosts": []}`, `network: "deny"`, `effects: "read"`).
  2. Cover in `library/ops/ml-gpu-runtime/SKILL.md`:
     - `rtmlib` silently pulling CPU `onnxruntime` and disabling CUDA when installed alongside `onnxruntime-gpu` -> install `rtmlib`, uninstall CPU `onnxruntime`, reinstall `onnxruntime-gpu` with `--force-reinstall --no-deps`, and export `LD_LIBRARY_PATH` including PyTorch's `nvidia/*/lib` directories.
     - `Path.with_suffix(".mp4")` corrupting float-timestamp filenames (e.g., `clip_0.00_98.00` becoming `clip_0.00_98.mp4`) -> format full output filenames explicitly instead of calling `.with_suffix()`.
     - GPU VRAM and precision preflight: 32B BF16 weights (~65 GB) exceed 40 GB A100 VRAM and Ampere lacks native FP8 -> run a live hardware preflight checking H100 (80 GB/FP8) vs A100 (pinned 4-bit AWQ/GPTQ) before coding training or inference loops.
     - Verify CUDA execution provider selection and live GPU telemetry before committing to long runs.
  3. Add the `ml-gpu-runtime/INDEX.md` row to `library/ops/INDEX.md` preserving all existing rows.

### Ticket `P4W0-03`: Add `herdr-ops` Portable Recipe and Register in `library/ops/INDEX.md`
- **Depends on:** `P4W0-02` (sequences shared `library/ops/INDEX.md` cleanly). Primary files: 2 + 2 index files.
- **`allowed_paths`:**
  - `library/ops/herdr-ops/SKILL.md`
  - `library/ops/herdr-ops/INDEX.md`
  - `library/ops/herdr-ops/catalog.json`
  - `library/ops/INDEX.md`
- **Requirements:**
  1. Create Schema 2 local package `herdr-ops` (`SKILL.md`, `INDEX.md`, `catalog.json` matching Schema 2 local package metadata above).
  2. Cover in `library/ops/herdr-ops/SKILL.md`:
     - Orthogonal parameterized `hc-space` launch syntax with the required positional `"<Space>"` operand:
       - Read-only review example (`pi`): `hc-space "<Space>" --bg --name <n> --cwd <dir> --agent pi --model <provider/model> [--thinking low|medium|high|xhigh] --ro "<task>"`
       - Read-only review example (`codex`): `hc-space "<Space>" --bg --name <n> --cwd <dir> --agent codex --model <model> [--thinking low|medium|high|xhigh] --ro "<task>"`
       - Persistent verification worker example (`pi` only): `hc-space "<Space>" --bg --name <n> --cwd <dir> --agent pi --model <provider/model> [--thinking low|medium|high|xhigh] --persist [--verify "<cmd>"] [--deliverable "<path>"] "<task>"`
       - Avoid per-model template sprawl and forbid headless modes (`-p`, `--print`, `codex exec`).
     - Exact `--ro` enforcement matrix:
       - `pi`: enforces `--ro` mechanically via a read-only tool allowlist (`--tools read,grep,find,ls --no-mcp --no-context-files --no-approve`) plus a read-only system prompt.
       - `codex`: enforces `--ro` mechanically via the read-only sandbox (`-s read-only -a never`) plus a read-only prompt preamble.
       - `agy`: rejects `--ro` fail-closed (exit 2); use `--agent pi --ro` for tool-enforced read-only review, or omit `--ro` and rely on explicit prompt-only read-only instructions when invoking `agy`.
     - Rejected and ineffective flag combinations (exact live `hc-space` contract):
       - `--verify` combined with `--ro` -> rejected (exit 2).
       - `--verify` or `--deliverable` without `--persist` -> rejected (exit 2).
       - `--agent codex --persist` -> rejected (exit 2; `--persist` requires `--agent pi`).
       - `--agent agy` does not construct a `/goal` persistent verification loop; use `--agent pi --persist` for verified loops.
     - Herdr mod packaging rules: keep each `mods/<name>/` directory self-contained with zero relative `../` imports escaping the mod folder, and use dot-delimited command names (`mod.cmd`, not `mod:cmd`) in `keys.json`.
     - Lifecycle hygiene: collect outputs via `hc wait <name>` and `hc read --lines 150 <name>`, clear keep markers (`hc keep --off <addr>`) before killing and removing completed batch tabs (`hc kill <name> && hc rm <name>`).
  3. Add the `herdr-ops/INDEX.md` row to `library/ops/INDEX.md` preserving all existing rows.

### Ticket `P4W0-04`: Add `provider-quirks` Portable Recipe and Register in `library/ops/INDEX.md`
- **Depends on:** `P4W0-03` (sequences shared `library/ops/INDEX.md` cleanly). Primary files: 2 + 2 index files.
- **`allowed_paths`:**
  - `library/ops/provider-quirks/SKILL.md`
  - `library/ops/provider-quirks/INDEX.md`
  - `library/ops/provider-quirks/catalog.json`
  - `library/ops/INDEX.md`
- **Requirements:**
  1. Create Schema 2 local package `provider-quirks` (`SKILL.md`, `INDEX.md`, `catalog.json` matching Schema 2 local package metadata above).
  2. Cover in `library/ops/provider-quirks/SKILL.md`:
     - Session-header-required endpoints (such as OpenCode Go routes requiring `x-opencode-session`): never pass `--no-session` on those providers; isolate credentials per provider instead.
     - Rotating OAuth refresh tokens under concurrent isolated sandboxes: parallel read-only or write sandboxes copying a nearly expired access token can race to redeem the same single-use rotating refresh token and fail with `400 invalid_grant` -> run a serialized host-side keepalive refresher (under `flock`) well ahead of expiry so sandboxes inherit fresh access tokens.
     - Active ACP threads lacking mid-turn steering: sending follow-up messages to an `active` thread stalls as `steer pending` -> check for `idle` status first or queue handoffs until idle.
     - Cross-family review and model hygiene: avoid deprecated or rubber-stamp models and keep dual review lanes strictly across distinct model families.
  3. Add the `provider-quirks/INDEX.md` row to `library/ops/INDEX.md` preserving all existing rows.

### Ticket `P4W0-05`: Add All-4 Ops Recipes Routing Suite and Go Eval Test (Join)
- **Depends on:** `P4W0-01`, `P4W0-04` (integrates all 4 recipes and updated `colab-operator` traps before evaluating routing). Primary files: 2 test files.
- **`allowed_paths`:**
  - `tests/routing-ops-recipes.json`
  - `cmd/catalog/main_test.go`
- **Requirements:**
  1. Create `tests/routing-ops-recipes.json` with `"required_ids": ["colab-operator", "ml-gpu-runtime", "herdr-ops", "provider-quirks"]` and deterministic EN/RU routing `cases` proving `top_k <= 3` (including `top_k: 1` for domain-specific operational queries across all 4 recipes, including `colab exec -f` / `colab stop -s` for `colab-operator`, `onnxruntime-gpu` / `Path.with_suffix` for `ml-gpu-runtime`, `hc-space --ro` / `Herdr mod` for `herdr-ops`, and `x-opencode-session` / `rotating refresh token` for `provider-quirks`).
  2. Add `TestEvalOpsRecipesRouting` in `cmd/catalog/main_test.go` invoking `catalog eval --root ../.. --suite ../../tests/routing-ops-recipes.json` so `go test -race -count=1 ./...` enforces routing discoverability of all 4 recipes automatically.

## 4. Verification & Acceptance Gates (SHA-Bound & 3-Host Strict)

### Per-Ticket Gates (Stage 4–5)
1. **L1 (`dfc` Docker sandbox):** `go vet ./... && go test -race -count=1 ./... && python3 scripts/lint.py` exits `0`.
2. **SHA-Bound Scope Gate:** `git diff --name-status -M <base>..<candidate_sha>` MUST list ONLY paths in the ticket's `allowed_paths` (checking new files and BOTH old and new paths of any rename), with `0` changes under `library/ops/colab-operator/vendor/`, `active/`, `scripts/`, or `AGENTS.md`.
3. **SHA-Bound Hygiene Gate:** `dfc hygiene-check --repo <dir> --range <base>..<candidate_sha>` exits `0` (`0` hits).

### Post-Merge Checkout & Live 3-Host Gates (Stage 6)
1. **Pinned Checkout Verification (`--root .` on merged `main`):**
   - `go vet ./... && go test -race -count=1 ./...` exits `0` (including `TestEvalOpsRecipesRouting`).
   - `python3 scripts/lint.py` exits `0` (`0` errors).
   - `catalog lint --root .` exits `0` (`0` errors) — this is the exact CLI verification corresponding to the master contract's vendor check (`internal/lint/lint.go:227`, `internal/schema/package.go:67-82`; verifies untouched `library/ops/colab-operator/vendor/` `sha256: 41f7a7de...`; there is no top-level `catalog verify` subcommand).
   - `catalog eval --root . --suite tests/routing-ops-recipes.json --json` and `catalog eval --root . --suite tests/routing-full-24.json --json` exit `0` with `0` failures.
   - `catalog search --root . "colab exec"` returns `colab-operator` at rank 1.
   - `dfc hygiene-check --repo . --range origin/main..HEAD` exits `0` (`0` hits over the entire outgoing range before push).
2. **Release Push (`D-116`):** Ordinary non-force `git push origin main` after green L1 + cross-family L2 `APPROVE` + `0` outgoing hygiene hits.
3. **3-Host Live Sync, Atomic Worktree + `--cli-bin` Cutover, Normal Agent User-Path & Installed-Revision Receipts (`D-118`):**
   - Limit Wave 0 rollout strictly to the **out-of-band Git worktree + `--cli-bin` reviewed sync procedure** on EACH of the 3 hosts (`cloud-worker`, `laptop`, `cloud-hub`) — never mutate the active serving root in place during planning or apply, and do NOT use `catalog sync --auto-update` or `.git`-less `releases/` snapshots for manual Wave 0 rollout:
     1. **Out-of-band immutable Git worktree & CLI build (zero live-read exposure of unapproved candidate):** Fetch `<wave0_sha>` into the host's Git checkout without altering the currently served installation (`<prior_serving_root>`, e.g., `releases/<prior_sha>` or a prior `worktrees/<prior_sha>`). Create a dedicated detached Git worktree `<wt>` off the serving path (`~/.local/share/agent-catalog/worktrees/<wave0_sha>` via `git -C <checkout_dir> worktree add --detach <wt> <wave0_sha>`) and build the candidate CLI inside it (`cd <wt> && go build -o <wt>/bin/catalog ./cmd/catalog`). Because `<wt>` is a Git worktree containing `.git` metadata AND is completely off the serving path, `release_commit` resolves to `<wave0_sha>` while concurrent bare `catalog` reads continue reading `<prior_serving_root>` exclusively.
     2. **Reviewed plan & atomic apply (switching both active skills and managed `~/.local/bin/catalog`):**
        - Run `catalog sync --root <wt> --cli-bin <wt>/bin/catalog --plan --json`. Inspect the plan and **REJECT before mutation** if `release_commit != "<wave0_sha>"`, `conflict_count != 0`, or `quarantine_count != 0` (removing `<wt>` and stopping rollout with zero live exposure and zero ledger mutation).
        - Run `catalog sync --root <wt> --cli-bin <wt>/bin/catalog --apply --plan-id <reviewed_plan_id> --json` (rejecting any plan drift before mutation). Because `<wt>/bin/catalog` is a new target path, `--apply` atomically switches `~/.local/bin/catalog` and active skill symlinks to `<wt>` in a single transaction with a non-empty `tx_id` and records `installed_revision == "<wave0_sha>"`.
     3. **Post-apply verification:** Run `catalog sync --root <wt> --cli-bin <wt>/bin/catalog --verify --json` -> require exit `0`, `"ok": true`, `"issues": []`, AND `"installed_revision" == "<wave0_sha>"`.
     4. **Normal Agent Environment Check (NO `--root` and NO `CATALOG_ROOT` override):** Run bare `catalog path`, `catalog status`, `catalog search "colab exec"`, `catalog search "onnxruntime-gpu"`, `catalog search "hc-space --ro"`, `catalog search "x-opencode-session"`, and `catalog show colab-operator` in the host's default agent environment. Prove on the managed-host path that:
        - the default serving root reported by `catalog path` / `catalog status` resolves to `<wt>` (`<wave0_sha>`, not an older `releases/<prior_sha>` tree),
        - all 3 new recipes (`ml-gpu-runtime`, `herdr-ops`, `provider-quirks`) and the updated `colab-operator` (`## Operational traps`) are retrieved through the default `catalog` CLI without any `--root` override, and
        - active skills report `OK`.
   - **Strict 3-Host Acceptance & Stop-on-Error Rule:** If any host shows `release_commit != <wave0_sha>`, a stale default serving root, or fails any plan, apply, verify, or default-CLI check, **execute §5 rollback on that host and STOP rollout immediately** (do not proceed to remaining hosts), keeping Wave 0 live acceptance pending. Wave 0 live acceptance is complete ONLY when all 3 hosts (`cloud-worker`, `laptop`, `cloud-hub`) have recorded receipts showing `installed_revision == <wave0_sha>` AND default-environment retrieval at `<wave0_sha>` (for `cloud-hub`, obtained via a hub-side run if one-way SSH blocks worker-to-hub push). A missing, stale, or unreachable host receipt NEVER closes live acceptance — label the rollout honestly `[CODE MERGED & PUSHED — PENDING <HOST> INSTALL RECEIPT]` until all 3 revision-matched receipts are captured.

## 5. Pre-Flight & Rollback Runbook (Outside `EnqueuePlan` Schema)

1. **Pre-Flight (before mutating any host):**
   - Record each host's exact prior serving installation before rollout: `<prior_serving_root>` (bare `catalog path`), `<prior_cli_bin>` (`readlink -f "$(command -v catalog)"`), `<prior_sha>` (`installed_revision` from `catalog sync --root <prior_serving_root> --verify --json` or host ledger), and prior bare `catalog status` output.
   - Keep `<prior_serving_root>` and `<prior_cli_bin>` completely intact on disk throughout rollout and verification (never delete or overwrite the previous release/worktree directory before all 3 hosts pass).
   - Confirm `git -C <checkout_dir> status --short` is clean on the target host.
2. **Rollout & Stop-on-Error:**
   - Apply one host at a time (`cloud-worker` -> `laptop` -> `cloud-hub`), keeping `<wt>` strictly off the serving path until `--apply --plan-id <reviewed_plan_id>` succeeds, and capturing `plan_id`, `status`, `tx_id`, `installed_revision`, and bare default-environment `catalog path` / `catalog status` / `catalog search` / `catalog show` output after each host.
   - If ANY failure occurs — **pre-transaction** (wrong `release_commit`, non-zero conflicts/quarantines, or drifted `--plan-id` rejected by `--apply`) OR **post-transaction** (failed `--verify` or failed/stale default-CLI retrieval) — **STOP rollout immediately** and execute step 3 on that host before touching any other host.
3. **Rollback Procedure (Pre-Transaction and Post-Transaction Paths):**
   - **Case A — Pre-transaction rejection (wrong SHA, conflicted `--plan`, or drifted `--plan-id` rejected by `--apply`):** No symlinks or ledger entries were mutated, and bare `catalog` reads NEVER saw `<wt>` even during the rejection. Simply remove `<wt>` (`git -C <checkout_dir> worktree remove --force <wt>`) and verify post-rollback checks below against `<prior_serving_root>`.
   - **Case B — Post-transaction failure (`tx_id` non-empty):** Run `catalog sync --rollback <tx_id> --json` to atomically restore `~/.local/bin/catalog` and active skill symlinks back to `<prior_serving_root>` / `<prior_cli_bin>` and restore the sync ledger's `installed_revision` to `<prior_sha>`. Once verified, remove `<wt>` (`git -C <checkout_dir> worktree remove --force <wt>`).
   - **Mandatory Post-Rollback Verification (against the actual saved prior installation, NOT the raw checkout):** On every rolled-back host, verify BOTH:
     1. **Prior ledger & symlink state:** `catalog sync --root <prior_serving_root> --cli-bin <prior_cli_bin> --verify --json` exits `0` with `"ok": true`, `"issues": []`, and `"installed_revision" == "<prior_sha>"`.
     2. **Prior serving content (default environment without `--root`):** bare `catalog path` resolves to `<prior_serving_root>`, bare `catalog status` reports active skills `OK`, and bare `catalog show colab-operator` / `catalog list ops` return the prior content before Wave 0.
   - **Release-Backed Fixture Verification Evidence:** Exercise the full out-of-band cutover and fault paths on a disposable release-backed fixture (starting from an installed `releases/<prior_sha>` CLI and active links):
     1. Verify a wrong-SHA `--plan` rejection and a drifted `--plan-id` `--apply` rejection — including a bare `catalog show colab-operator` read executed *during* the forced rejection as well as afterward — NEVER return candidate `B` and keep both ledger `installed_revision` and bare CLI content at `A`.
     2. Verify a valid out-of-band `<wt>` + `--cli-bin` cutover passes `catalog sync --verify --json` (`issues: []`, `installed_revision == B`) AND bare default-CLI retrieval at `B`, then force a rollback (`catalog sync --rollback <tx_id> --json`) and verify BOTH `catalog sync --root <prior_serving_root> --cli-bin <prior_cli_bin> --verify --json` (`issues: []`, `installed_revision == A`) AND bare default-CLI retrieval return cleanly to `A`.
   - If a failure originates from the repository commit on `main`, revert via a new `git revert` commit on `main` (never `git push --force`), re-verify L1 + hygiene, push, and re-sync hosts cleanly.
