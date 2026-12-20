---
name: provider-quirks
description: Diagnose missing session headers, OAuth refresh races and stalled ACP handoffs, and choose independent review models.
---

# Provider quirks

## Missing session header

Some OpenCode Go routes require `x-opencode-session`. On these routes, never pass `--no-session`: it suppresses the required header. Check the launch flags and confirm the header is present without logging its value. To keep accounts separate, isolate credentials per provider instead of disabling sessions.

## OAuth refresh races in isolated sandboxes

If parallel runs fail with `400 invalid_grant` near access token expiry, check when the sandboxes copied their credentials. Both read-only and writable sandboxes can inherit the same nearly expired access token and race to redeem a single-use rotating refresh token. The first refresh invalidates the other copies.

1. Run a host-side keepalive refresher well ahead of expiry. Serialize refreshes with `flock` on a shared lock for the provider and account. Separate locks inside each sandbox cannot coordinate the refresh.
2. Under the lock, reread the current expiry, refresh only if needed, and atomically save the updated credentials before releasing the lock.
3. Start sandboxes with fresh access tokens that cover the expected run. Keep refresh authority on the host. If a run outlasts its token, obtain fresh access through the host rather than retrying a stale refresh token.

## ACP handoff stuck at `steer pending`

Some ACP providers do not support mid-turn steering. Check thread status immediately before sending a follow-up. Send only when the thread is `idle`. If it is `active` or status is unknown, queue the handoff and recheck before delivery. If a message is already pending, confirm whether it was delivered before resending it.

## Independent cross-family review

Choose two supported models from distinct model families for the two review lanes. Different aliases, versions or provider routes for the same family do not count. Exclude deprecated models and rubber-stamp reviewers that approve without evidence. Recheck the family pairing on retries and substitutions. If no independent second family is available, leave the second review pending.
