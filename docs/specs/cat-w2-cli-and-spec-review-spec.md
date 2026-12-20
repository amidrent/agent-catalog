# CAT-W2: Document Go `catalog` CLI and Align `spec-review` Wrapper with `D-142` (`agent-catalog`)

## 1. Context and Goal

Two user-facing artifacts in `agent-catalog` have drifted behind the live system:
1. `README.md` still describes only the legacy Python v1 `scripts/catalog.py` and `scripts/sync.py` CLI, omitting the production Go CLI (`cmd/catalog/`, `internal/`, `go.mod`) and its actual subcommands and Go test suite.
2. `library/ops/spec-review/SKILL.md` references generic review limits without stating the active `D-142` 3-round convergence rule (R1 full -> R2/R3 delta audit of prior open findings and newly introduced P0/P1 regressions; P2 non-blocking; unresolved product choices escalate as `User decision needed`; no same-case R4).

This plan fixes both gaps in two independent, parallelizable tickets with disjoint `allowed_paths`, without touching protected paths (`active/`, `scripts/`, `AGENTS.md`) or vendored upstream files (`vendor/`).

## 2. Requirements

### Ticket `CAT-W2-01` (`README.md`)
1. Update `README.md` in plain English using standard Markdown and relative repository links only (zero `file://` URLs, zero secrets/PII, zero deprecated model names).
2. Accurately document the repository layout:
   - `active/` (always-on router skills symlinked into `~/.agents/skills/`, capped at 12),
   - `library/` (on-demand Schema 2 skill clusters indexed by `library/INDEX.md`),
   - `cmd/catalog/` and `internal/` (production Go CLI, indexer, strict linter, atomic release sync, runtime runner, doctor),
   - `keys/` (release signing public key metadata),
   - `scripts/` (repository linter `scripts/lint.py` plus legacy Python v1 helpers `scripts/catalog.py` and `scripts/sync.py`).
3. Document building/installing the Go CLI clearly distinguishing standalone vs. release-managed installs:
   - Label `go build -o ~/.local/bin/catalog ./cmd/catalog` explicitly as **standalone local development only** (regular binary without managed `sync --auto-update`).
   - Show a separate build location (e.g., `go build -o ./bin/catalog ./cmd/catalog`) for signed release-managed installs so `~/.local/bin/catalog` remains absent or owned as a managed symlink by `catalog sync`, avoiding a file-ownership conflict during `sync --auto-update`.
   - Document actual Go CLI subcommands matching `cmd/catalog/main.go`:
     - `search`, `show`, `list`, `path`, `status`, `lint`, `eval`, `add`, `prepare`, `run`, `sync` (`--plan`, `--apply --plan-id DIGEST`, `--verify`, `--rollback`, `--auto-update`), `release promote`, and `doctor`.
4. Document the canonical verification command matching CI/Darkfactory L1:
   - `go vet ./... && go test -race -count=1 ./... && python3 scripts/lint.py`.
5. Preserve existing structure rules (12-skill cap in `active/`, index coverage in `library/`, write boundaries, hygiene checks) and the MIT license link (`[LICENSE](LICENSE)`).

### Ticket `CAT-W2-02` (`library/ops/spec-review/{SKILL.md,INDEX.md,catalog.json}`)
1. Update `library/ops/spec-review/SKILL.md`:
   - Preserve YAML frontmatter (`name: spec-review`, `description: ...`), existing blind Stage 3 review paragraphs, relative links to `vendor/skills/engineering/spec-review/references/reviewer.md` and `vendor/skills/engineering/spec-review/SKILL.md`, and the closing no-authority statement (`This package cannot retrieve session logs, launch reviewers or apply changes.`).
   - Add a concise `## Convergence cap (3 rounds)` section stating:
     - Cap blind Stage 3 spec review at 3 rounds on a case: Round 1 performs a full audit against all five defect categories; Round 2 and Round 3 audit prior open findings AND any newly introduced P0/P1 defects in the revised/touched sections (withholding `pass` if the revision introduces a new P0/P1 blocker, without reopening unrelated untouched scope).
     - `P2` / stylistic suggestions never block `pass`; record them as non-blocking advisory notes.
     - Escalate unresolved product trade-offs or policy conflicts with `User decision needed` instead of adding further review rounds.
     - Same-case Round 4 is never permitted, even with owner approval. Reopening after hitting the 3-round cap requires explicit owner approval to start a **fresh case at Round 1**, and that reset approval alone never clears any open `User decision needed` finding (each unresolved product blocker still requires its own explicit owner decision).
2. Update `library/ops/spec-review/INDEX.md` to briefly note the 3-round convergence guidance while preserving all existing relative links and headings.
3. Update `library/ops/spec-review/catalog.json`:
   - Bump `"version"` from `"2026-12-17"` to `"2026-12-20"`.
   - Add concise discovery tags for the 3-round convergence cap (`"three-round cap"` in `tags.en`, `"лимит трёх раундов"` in `tags.ru`).
   - Leave `"schema"`, `"id"`, `"tier"`, `"cluster"`, `"discovery"`, `"entry"`, `"summary"`, `"aliases"`, `"source"` (including `commit`, `tree`, `include`, `sha256`), `"runtime"`, `"network"`, and `"effects"` strictly unchanged.
4. Leave `library/ops/spec-review/vendor/`, `active/`, `scripts/`, and `AGENTS.md` 100% untouched.

## 3. Non-Goals

- Modifying Go source files, `active/`, `scripts/`, `AGENTS.md`, or vendored files under `vendor/`.
- Changing Schema 2 validation rules or package checksums.

## 4. Verification & Acceptance

- `go vet ./... && go test -race -count=1 ./...` exits `0` (all 9 Go packages pass).
- `python3 scripts/lint.py` exits `0` (`0` errors, all `library/` files indexed, no broken relative links, no `file://` URLs).
- `dfc hygiene-check` reports `0` hits.
- Disjoint `allowed_paths` across `CAT-W2-01` and `CAT-W2-02` allow parallel execution in `dfc`.
