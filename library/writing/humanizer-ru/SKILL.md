---
name: humanizer-ru
description: Fast primary Russian prose editor (67 RU patterns, 8 genres) with a lightweight offline razdel+pymorphy3 scanner and fact lock.
---

# Humanizer-RU (primary Russian prose editor)

Read the local calibration in [edit-log.md](edit-log.md) first, then follow the [upstream workflow](vendor/skills/humanizer-ru/SKILL.md) and its [pattern catalog](vendor/skills/humanizer-ru/references/catalog.md), [audit mode](vendor/skills/humanizer-ru/references/audit.md), [scan notes](vendor/skills/humanizer-ru/references/scan.md), [review notes](vendor/skills/humanizer-ru/references/review.md), [argument checks](vendor/skills/humanizer-ru/references/argument.md) and [chat wrapper notes](vendor/skills/humanizer-ru/references/chat-wrapper.md).

## Local overrides (supersede upstream defaults)

1. **Silent self-rewrite mode ("Свой черновик") is DISABLED.** Apply `humanizer-ru` **only** when explicitly asked to edit, audit, proofread or humanize Russian text. Never silently rewrite ordinary chat or engineering answers.
2. **Em-dash calibration:** see [edit-log.md](edit-log.md). Preserve a single appropriate Russian em dash (`—`) used for definition, pause or contrast; remove only excessive or mechanical chains of dashes (this overrides `scan.py`'s `Длинное тире` HARD BAN warning for a single valid dash).
3. **No unapproved installs / `uvx`:** upstream `uvx ru-humanizer` fallbacks in `references/audit.md` and `references/scan.md` are overridden — never download or install packages without explicit owner approval.

## Lightweight offline scanner (CLI only, no MCP)

The scanner runs offline in ~0.3 s using `razdel` + `pymorphy3` (~20 MB venv, safe on all 3 hosts including `cloud-hub`). Use the CLI `scan.py` only; do not start `--mcp` / `mcp_server.py`.

From `library/writing/humanizer-ru/`:

```sh
PY="${XDG_DATA_HOME:-$HOME/.local/share}/humanizer-ru/.venv/bin/python"
"$PY" -B vendor/skills/humanizer-ru/scripts/scan.py /path/to/input.txt
"$PY" -B vendor/skills/humanizer-ru/scripts/scan.py --genre academic /path/to/input.txt
"$PY" -B vendor/skills/humanizer-ru/scripts/scan.py --before /path/to/original.txt /path/to/draft.txt
```

If the venv is missing, run manually and report "manual review without scanner" — never install packages without explicit owner approval.

## Role boundary & cross-routing

For English prose or deep structural discourse/dependency-graph analysis (`Stanza`/`spaCy`/`MiniLM`), switch to `humanize-writing`. For Russian academic citation and similarity-report checks, use `antiplagiat` explicitly when asked.
