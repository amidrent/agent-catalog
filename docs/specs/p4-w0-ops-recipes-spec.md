# P4-W0: Platform v4 Wave 0 — Operational Recipes, Colab Wrapper Traps, and `D-137` Alignment (`agent-catalog`)

## 1. Context and Goal

This is the repository-relative Stage 2 specification for **Platform v4 Wave 0** (§1.2 of the owner-approved Platform v4 master contract `v1.3`). It updates two existing `library/ops/` wrappers and adds three portable public operational recipe skills so agents across all hosts can retrieve verified runtime procedures on demand without repeating known failure traps:

1. Add portable operational traps to the local wrapper `library/ops/colab-operator/SKILL.md` without modifying vendored upstream files under `library/ops/colab-operator/vendor/` or altering the vendored SHA-256 lock.
2. Align `library/ops/team-lead-contract/SKILL.md` with narrowed `D-137` (`security_audit` scope for OpenAI exclusions).
3. Add three new portable public Schema 2 recipe packages under `library/ops/`: `ml-gpu-runtime`, `herdr-ops` (including the exact `--ro` agent matrix), and `provider-quirks`, register them in `library/ops/INDEX.md`, and prove top-k routing discoverability for all four recipes (`colab-operator`, `ml-gpu-runtime`, `herdr-ops`, `provider-quirks`) in `tests/routing-ops-recipes.json` wired into `cmd/catalog/main_test.go`.

## 2. Public Hygiene & Boundary Invariants

- **Portable public prose only:** Zero hostnames, zero usernames, zero private filesystem paths, zero thread IDs (`thr_*`), zero `file://` URLs, zero secrets/tokens, and zero retired model identifiers that trigger `dfc hygiene-check`.
- **Protected paths untouched:** Do NOT modify `active/`, `scripts/`, `AGENTS.md`, or `library/ops/colab-operator/vendor/`.
- **Vendor SHA-256 lock preserved:** In `library/ops/colab-operator/catalog.json`, keep `"source"` (including `commit`, `tree`, `include`, and `sha256: "41f7a7de25ef83b9109d50c9805897a20fd7dc7d4e4c87a022a1ac138c743711"`) and `"runtime"` strictly unchanged.
- **Plain English documentation:** All Markdown files in `library/ops/` use standard Markdown with relative repository links only, valid Schema 2 YAML frontmatter (`name` matching folder ID, `description` 1–1024 chars), and every file under `library/` indexed in its package `INDEX.md` and `library/ops/INDEX.md`.

## 3. Ticket Specifications

### Ticket `P4W0-01`: Update `colab-operator` Local Wrapper and `team-lead-contract` (`D-137`)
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

### Ticket `P4W0-02`: Add 3 Portable Ops Recipes (`ml-gpu-runtime`, `herdr-ops`, `provider-quirks`), Index, and Routing Tests
- **`allowed_paths`:**
  - `library/ops/ml-gpu-runtime/SKILL.md`
  - `library/ops/ml-gpu-runtime/INDEX.md`
  - `library/ops/ml-gpu-runtime/catalog.json`
  - `library/ops/herdr-ops/SKILL.md`
  - `library/ops/herdr-ops/INDEX.md`
  - `library/ops/herdr-ops/catalog.json`
  - `library/ops/provider-quirks/SKILL.md`
  - `library/ops/provider-quirks/INDEX.md`
  - `library/ops/provider-quirks/catalog.json`
  - `library/ops/INDEX.md`
  - `tests/routing-ops-recipes.json`
  - `cmd/catalog/main_test.go`
- **Requirements:**
  1. **Schema 2 metadata for all 3 new packages:** Each package has `SKILL.md` (with YAML frontmatter `name` matching directory ID and concise `description`), `INDEX.md` (linking `[Catalog guide](SKILL.md)` and `[Catalog metadata](catalog.json)`), and `catalog.json` (`schema: 2`, `tier: "library"`, `cluster: "ops"`, `discovery: "search"`, `version: "1.0.0"`, `entry: "SKILL.md"`, bilingual `tags.en` and `tags.ru`, `source: {"mode": "local", "license": "MIT", "notices": []}`, `runtime: {"kind": "none", "requires": [], "commands": {}, "hosts": []}`, `network: "deny"`, `effects: "read"`).
  2. **`library/ops/ml-gpu-runtime/SKILL.md`:** Portable recipe covering:
     - `rtmlib` silently pulling CPU `onnxruntime` and disabling CUDA when installed alongside `onnxruntime-gpu` -> install `rtmlib`, uninstall CPU `onnxruntime`, reinstall `onnxruntime-gpu` with `--force-reinstall --no-deps`, and export `LD_LIBRARY_PATH` including PyTorch's `nvidia/*/lib` directories.
     - `Path.with_suffix(".mp4")` corrupting float-timestamp filenames (e.g., `clip_0.00_98.00` becoming `clip_0.00_98.mp4`) -> format full output filenames explicitly instead of using `.with_suffix()`.
     - GPU VRAM and precision preflight: 32B BF16 weights (~65 GB) exceed 40 GB A100 VRAM and Ampere lacks native FP8 -> run a live hardware preflight checking H100 (80 GB/FP8) vs A100 (pinned 4-bit AWQ/GPTQ) before coding training or inference loops.
     - Verify CUDA provider selection and non-empty GPU telemetry before committing to long runs.
  3. **`library/ops/herdr-ops/SKILL.md`:** Portable recipe covering:
     - Orthogonal parameterized `hc-space` launches (`--bg --name <n> --cwd <dir> [--agent pi|codex|agy] --model <provider/model> [--thinking low|medium|high|xhigh] [--ro] [--persist [--verify "<cmd>"] [--deliverable "<path>"]] "<task>"`) instead of spawning per-model template wrappers or headless `-p`/`--print`/`codex exec` runs.
     - Exact `--ro` enforcement matrix:
       - `pi`: enforces `--ro` mechanically via a read-only tool allowlist (`--tools read,grep,find,ls --no-mcp --no-context-files --no-approve`) plus a read-only system prompt.
       - `codex`: enforces `--ro` mechanically via the read-only sandbox (`-s read-only -a never`) plus a read-only prompt preamble.
       - `agy`: rejects `--ro` fail-closed (exit 2); use `--agent pi --ro` for tool-enforced read-only review, or omit `--ro` and rely on explicit prompt-only read-only instructions when invoking `agy`.
     - Herdr mod packaging rules: keep each `mods/<name>/` directory self-contained with zero relative `../` imports escaping the mod folder, and use dot-delimited command names (`mod.cmd`, not `mod:cmd`) in `keys.json`.
     - Lifecycle hygiene: collect outputs via `hc wait <name>` and `hc read --lines 150 <name>`, release keep markers (`hc keep --off <addr>`) before killing/removing completed batch tabs (`hc kill <name> && hc rm <name>`).
  4. **`library/ops/provider-quirks/SKILL.md`:** Portable recipe covering:
     - Session-header-required endpoints (such as OpenCode Go routes requiring `x-opencode-session`): never pass `--no-session` on those providers; isolate credentials per provider instead.
     - Rotating OAuth refresh tokens under concurrent isolated sandboxes: parallel read-only or write sandboxes copying a nearly expired access token can race to redeem the same single-use rotating refresh token and fail with `400 invalid_grant` -> run a serialized host-side keepalive refresher (under `flock`) well ahead of expiry so sandboxes inherit fresh access tokens.
     - Active ACP threads lacking mid-turn steering: sending follow-up messages to an `active` thread stalls as `steer pending` -> check for `idle` status first or queue handoffs until idle.
     - Cross-family review and model hygiene: avoid deprecated or rubber-stamp models and keep dual review lanes strictly across distinct model families.
  5. **`library/ops/INDEX.md`:** Add table rows linking `ml-gpu-runtime/INDEX.md`, `herdr-ops/INDEX.md`, and `provider-quirks/INDEX.md` while keeping all existing rows intact.
  6. **`tests/routing-ops-recipes.json` & `cmd/catalog/main_test.go`:**
     - Create `tests/routing-ops-recipes.json` with `"required_ids": ["colab-operator", "ml-gpu-runtime", "herdr-ops", "provider-quirks"]` and deterministic EN/RU routing `cases` proving `top_k <= 3` (including `top_k: 1` for specific operational queries) for all 4 recipes. Because `P4W0-01` and `P4W0-02` run in parallel from baseline `main`, keep `colab-operator` cases in `tests/routing-ops-recipes.json` matching stable `colab-operator` terms (`colab`, `Colab CLI`, `GPU session`, `сессия Colab`) so `P4W0-02` passes independently before merging with `P4W0-01`.
     - In `cmd/catalog/main_test.go`, add `TestEvalOpsRecipesRouting` running `catalog eval --root ../.. --suite ../../tests/routing-ops-recipes.json` so `go test -race -count=1 ./...` enforces routing discoverability of all 4 recipes automatically.

## 4. Verification & Post-Merge Acceptance Gates

- **Per-ticket L1 (Docker sandbox):** `go vet ./... && go test -race -count=1 ./... && python3 scripts/lint.py` exits `0` on both `P4W0-01` and `P4W0-02`.
- **Per-ticket Hygiene:** `dfc hygiene-check` exits `0` (`0` hits) and `git diff --name-only` touches only `allowed_paths` (and zero files under `vendor/`, `active/`, `scripts/`, `AGENTS.md`).
- **Post-merge Stage 6 (`main`):**
  1. `go vet ./... && go test -race -count=1 ./...` exits `0` (including `TestEvalOpsRecipesRouting`).
  2. `python3 scripts/lint.py` and `catalog lint` exit `0` (`0` errors, untouched `colab-operator/vendor/` SHA-256 `41f7a7de...`).
  3. `catalog eval --suite tests/routing-ops-recipes.json` and `catalog eval --suite tests/routing-full-24.json` pass 100%, and `catalog search "colab exec"` returns `colab-operator`.
  4. `catalog sync --plan` -> `catalog sync --apply` -> `catalog sync --verify` (`ok: true`, `issues: []`) and `catalog status` verified on reachable hosts (`cloud-worker`, `laptop`, plus explicit reporting for `cloud-hub` if one-way SSH requires hub-side pull).
  5. Clean `D-116` `git push origin main` after green L1 + cross-family L2 `APPROVE` + `0` hygiene hits.
