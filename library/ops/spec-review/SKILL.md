---
name: spec-review
description: Review a spec against the original discussion and tickets before code is written.
---

# Blind specification review

Use a fresh reviewer for the Stage 3 check. Supply the complete authorized discussion, decisions, spec and tickets, including corrections. Withhold the author's conclusions. Record any unavailable evidence as a gap.

Apply the [review criteria](vendor/skills/engineering/spec-review/references/reviewer.md) before code is written. Reconcile agreed decisions, conflicting requirements, ambiguous wording, missing behavior and acceptance tests that could pass on an incorrect implementation. For each defect give a counterexample, precise locations and a check for closure.

## Convergence cap (5 rounds)

D-152 (updating D-142) limits blind Stage 3 spec review to **5 rounds** per case.

- **Round 1:** Audit the full spec and tickets against all five defect categories.
- **Rounds 2–5:** Recheck prior open P0/P1 findings and inspect revised sections for newly introduced P0/P1 defects. Do not reopen unrelated, untouched sections.

Withhold `pass` if a P0/P1 blocker remains open or the revision introduces a new one. Record P2 findings and style suggestions as advisory notes. They never block `pass`.

Escalate unresolved product trade-offs or policy conflicts to the owner as `User decision needed` instead of adding review rounds.

Never run Round 6 on the same case, even with owner approval. After Round 5, reopening requires explicit owner approval (via Observatory/Herdr 1-click `ROUND_CAP` button or `dfc decide --ref ROUND_CAP`) to start a **fresh case at Round 1**. That approval does not close any `User decision needed` finding. Each unresolved product blocker requires its own explicit owner decision.

The reviewer reports findings without editing the artifacts. The coordinator follows the [resolution guidance](vendor/skills/engineering/spec-review/SKILL.md) and tracks each finding to a decision or correction. Follow the project's review limits. This package cannot retrieve session logs, launch reviewers or apply changes.
