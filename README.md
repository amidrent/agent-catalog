# agent-catalog

A plain-Markdown registry for coding-agent skills, document presets, color palettes, and reusable technical notes.

Only router skills load at startup. Use the Go `catalog` CLI or the [library index](library/INDEX.md) to find and read everything else on demand.

## Layout

- [active/](active/) contains up to 12 always-on router skills symlinked into `~/.agents/skills/`.
- [library/](library/) groups Schema 2 skill packages and notes into clusters indexed by [library/INDEX.md](library/INDEX.md).
- [cmd/catalog/](cmd/catalog/) is the production Go CLI. [internal/](internal/) handles search indexing, strict linting, atomic release sync, skill execution, and `doctor` diagnostics.
- [keys/](keys/) holds public key metadata for release signing.
- [scripts/](scripts/) contains the repository linter [scripts/lint.py](scripts/lint.py) and the legacy Python v1 helpers [scripts/catalog.py](scripts/catalog.py) and [scripts/sync.py](scripts/sync.py).

## Build and install

Use Linux, Git, and Go 1.27.0 or newer (see [go.mod](go.mod)). From the checkout root, choose **one** installation method. Put `~/.local/bin` on your `PATH`.

### Standalone local development only

This installs a regular binary for use without `catalog sync --auto-update`. Do not overwrite a managed symlink.

```bash
go build -o ~/.local/bin/catalog ./cmd/catalog
catalog list
```

Run checkout commands from the repository, or select it with `--root DIR` or `CATALOG_ROOT`.

### Managed installation from a signed release

`catalog sync` manages the CLI symlink, skill links, and rules together. Leave `~/.local/bin/catalog` absent or as a symlink owned by `catalog sync`. A regular file there blocks `catalog sync --auto-update`.

This example assumes a staged signed release and a `laptop` profile in `~/.config/agent-catalog/hosts.json`. The profile needs absolute paths for `catalog_path`, `release_descriptor_path`, and `trusted_pubkey_path`. Keep the trusted public key outside both the catalog and staged releases.

Build a separate bootstrap CLI outside the checkout to keep the release source clean:

```bash
go build -o ~/.local/lib/agent-catalog/catalog ./cmd/catalog
~/.local/lib/agent-catalog/catalog sync --auto-update --profile laptop
```

## CLI

### Find and check entries

```bash
catalog search "tufte palette" --limit 3              # Rank matches and print their IDs
catalog show florilegium-tufte                        # Read an entry by ID
catalog list design                                   # Omit the cluster for the library index
catalog path                                          # Print the absolute catalog root
catalog status                                        # Check Git state, lint results, and skill links
catalog lint                                          # Check manifests, indexes, links, and hygiene
catalog eval --suite tests/routing-sdlc-writing.json  # Test search against expected results
```

Search uses a SQLite FTS5 index with a linear fallback. Set the result limit with `--limit N` (1–20, default 5) or restrict the search to one cluster with `--cluster NAME`.

Use `catalog show ID --path` for the entry path or `catalog show ID --resource NAME` to read a listed resource.

### Add a library entry

From the root of a Git checkout, use `--root .` to write to that checkout rather than an installed release:

```bash
catalog add --root . --cluster inbox --slug my-note \
  --summary "One-line index description" --file note.md --no-commit
```

`catalog add` updates the indexes, validates the changes, and commits locally by default. `--no-commit` leaves the changes unstaged for review. Use `--stdin` for a note or `--dir DIR` for a skill package instead of `--file`.

### Run and diagnose skills

Use `--profile ROLE` to select a host profile for runtime, sync, and diagnostic commands. Run `catalog COMMAND --help` for options.

- `catalog prepare ID` prepares a package's runtime from offline sources and caches.
- `catalog run ID OPERATION -- [ARGS...]` runs an allowed operation for that package.
- `catalog doctor` checks installed and desired revisions, runtime readiness, startup budget, and link conflicts.

### Sync and manage releases

- `catalog sync --plan` previews changes without writing and prints a plan ID. This is the default for `catalog sync`.
- `catalog sync --apply --plan-id DIGEST` applies the reviewed plan only if its digest still matches.
- `catalog sync --verify` checks installed links, rules, the CLI, and the ownership ledger.
- `catalog sync --rollback TX_ID` restores the state before a sync transaction.
- `catalog sync --auto-update` verifies a signed release and applies it only if there are no conflicts or quarantines.
- `catalog release promote --binary PATH --key-file PATH --descriptor PATH` lets release maintainers sign a descriptor for a validated catalog and binary.

## Verification (L1)

Run the same checks as CI and Darkfactory from the repository root. The repository linter requires Python 3.10+.

```bash
go vet ./... && go test -race -count=1 ./... && python3 scripts/lint.py
```

## Structure Rules

1. Keep `active/` at 12 skills or fewer. Put specialized guides, templates, and assets in `library/` so they add no startup context cost.
2. Link every cluster index from `library/INDEX.md`. Index every library file in its owning `INDEX.md`, including package resources. Unindexed files fail `catalog lint`.
3. Agents can add or update entries in `library/` via `catalog add`. Changes to `active/`, `scripts/`, and [AGENTS.md](AGENTS.md) require explicit maintainer review.
4. Use relative repository links. `scripts/lint.py` rejects broken links, local file URLs, paths that escape the repository, `.env` files, private keys, and common API token formats.

## License

MIT. See [LICENSE](LICENSE).
