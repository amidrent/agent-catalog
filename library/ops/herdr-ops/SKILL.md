---
name: herdr-ops
description: Launch Herdr reviewers and persistent Pi workers with hc-space, manage batch tabs, and package mods.
---

# Herdr operations

## Choose a launch mode

Pass the required positional `"<Space>"` first. Replace each `<placeholder>` with a value and quote paths with spaces. Omit optional groups in square brackets or supply them without brackets. For `--thinking`, choose one level. Use a unique tab name and the assigned working directory.

Set the agent, model and mode with flags instead of creating a template per model. Use interactive tabs even for background tasks. Do not use headless modes (`-p`, `--print`, `codex exec`).

### Read-only review

Pi takes a provider-qualified model. Codex takes a model name.

```text
hc-space "<Space>" --bg --name <n> --cwd <dir> --agent pi --model <provider/model> [--thinking low|medium|high|xhigh] --ro "<task>"
hc-space "<Space>" --bg --name <n> --cwd <dir> --agent codex --model <model> [--thinking low|medium|high|xhigh] --ro "<task>"
```

| Agent | How `--ro` works |
|---|---|
| `pi` | Enforces a read-only tool allowlist (`--tools read,grep,find,ls --no-mcp --no-context-files --no-approve`) and adds a read-only system prompt. |
| `codex` | Enforces the read-only sandbox (`-s read-only -a never`) and adds a read-only prompt preamble. |
| `agy` | Rejects `--ro` and fails closed (exit 2). Use `--agent pi --ro` for tool enforcement. If prompt-only review is acceptable, omit `--ro` and explicitly instruct `agy` to read only. This does not enforce isolation. |

### Persistent verification worker (Pi only)

```text
hc-space "<Space>" --bg --name <n> --cwd <dir> --agent pi --model <provider/model> [--thinking low|medium|high|xhigh] --persist [--verify "<cmd>"] [--deliverable "<path>"] "<task>"
```

To start a verified `/goal` loop, supply a nonempty task and a deterministic `--verify` command that exits nonzero on failure. Specify `--deliverable` for the expected output. A path alone does not start verification.

### Rejected or ineffective combinations

- `--verify` with `--ro` is rejected (exit 2), even with `--persist`.
- `--verify` or `--deliverable` without `--persist` is rejected (exit 2).
- `--agent codex --persist` is rejected (exit 2). Persistent verification requires `--agent pi`.
- `--agent agy` does not build a `/goal` loop even if passed `--persist`. Use `--agent pi --persist` with `--verify` instead.

## Collect output and close completed tabs

Wait for the named tab and read its output before cleanup:

```text
hc wait <name> && hc read --lines 150 <name>
```

Confirm the task finished and save the result. If the tab is still working or the output is incomplete, leave it open. For a completed batch tab, clear its keep marker at the matching address before killing the program and removing the tab:

```text
hc keep --off <addr> && hc kill <name> && hc rm <name>
```

## Package a Herdr mod

Keep each `mods/<name>/` directory self-contained. Do not use `../` imports that escape the mod folder. In `keys.json`, use dot-delimited command names (`mod.cmd`, not `mod:cmd`).
