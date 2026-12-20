---
name: impeccable
description: Design, redesign or refine web and native mobile interfaces. Choose a surface mode and an anti-slop playbook for the task.
---

# Impeccable: choose the job of this screen

**The brief wins.** Inspect the current surface, product requirements, visual references and `DESIGN.md`. Name the user, their next action and the constraint the design must satisfy. A warning about an overused pattern is not a veto on an explicit brand choice. Never import another project's palette.

**Refinement preserves; redesign replaces.** A refinement keeps identity, copy, behavior and everything outside scope. For a redesign, capture live screenshots and current tokens first, preserve product facts, functions and native affordances, then replace the old layout, CSS and discarded design decisions rather than layering overrides. Missing `DESIGN.md` alone is not consent to redesign.

## Pick one mode per surface

- **Persuade:** help someone decide and act. Put the offer, evidence and action in the right order on a landing or pricing page.
- **Operate:** help someone complete a task. Optimize scan paths, predictable controls and recovery in a dashboard or tool.
- **Read:** help someone understand. Use type hierarchy, measure and navigation to support comprehension in articles or docs.
- **Experience:** let someone explore the work itself. In a gallery or showcase, let the artifact lead and keep controls out of its way.

For a new direction, read [new-work](vendor/.agents/skills/impeccable/reference/new-work.md) with [world](vendor/.agents/skills/impeccable/reference/new-work-world.md) or [approved comp](vendor/.agents/skills/impeccable/reference/new-work-comp.md). Lock `DESIGN.md` from references and compare [live prototypes](../ui-prototype/SKILL.md) before production CSS. Check the [craft floor](vendor/.agents/skills/impeccable/reference/craft-floor.md) before editing and inspect the result at actual shipping sizes.

## Command → reference

Use the [upstream guide](vendor/.agents/skills/impeccable/SKILL.md) and the matching playbook. For `ios`, `android` or `adaptive`, take the native link where listed. For a bare invocation, offer the [routing menu](vendor/.agents/skills/impeccable/reference/routing.md); do not auto-run it.

| Command | Playbook |
|---|---|
| `craft` | [Deprecated alias for new-work](vendor/.agents/skills/impeccable/reference/craft.md) |
| `shape` | [Plan UX and UI before code, then enter new-work](vendor/.agents/skills/impeccable/reference/shape.md) |
| `init` | [Capture PRODUCT.md (alias: teach)](vendor/.agents/skills/impeccable/reference/init.md) |
| `document` | [Generate DESIGN.md from code](vendor/.agents/skills/impeccable/reference/document.md) |
| `extract` | [Extract reusable tokens and components](vendor/.agents/skills/impeccable/reference/extract.md) |
| `critique` | [UX design review with heuristic score](vendor/.agents/skills/impeccable/reference/critique.md) |
| `audit` | [Accessibility, performance, and responsive checks](vendor/.agents/skills/impeccable/reference/audit.md) ([native](vendor/.agents/skills/impeccable/reference/audit.native.md)) |
| `polish` | [Final quality pass before shipping](vendor/.agents/skills/impeccable/reference/polish.md) |
| `bolder` | [Amplify safe or bland designs](vendor/.agents/skills/impeccable/reference/bolder.md) |
| `quieter` | [Tone down aggressive or loud designs](vendor/.agents/skills/impeccable/reference/quieter.md) |
| `distill` | [Strip to essence and remove complexity](vendor/.agents/skills/impeccable/reference/distill.md) |
| `harden` | [Production errors, i18n, and edge cases](vendor/.agents/skills/impeccable/reference/harden.md) |
| `onboard` | [First-run flows and empty states](vendor/.agents/skills/impeccable/reference/onboard.md) |
| `animate` | [Add purposeful motion](vendor/.agents/skills/impeccable/reference/animate.md) |
| `colorize` | [Add strategic color](vendor/.agents/skills/impeccable/reference/colorize.md) |
| `typeset` | [Improve typography and fonts](vendor/.agents/skills/impeccable/reference/typeset.md) |
| `layout` | [Fix spacing, rhythm, and hierarchy](vendor/.agents/skills/impeccable/reference/layout.md) |
| `delight` | [Add personality and memorable touches](vendor/.agents/skills/impeccable/reference/delight.md) |
| `overdrive` | [Push past conventional limits](vendor/.agents/skills/impeccable/reference/overdrive.md) |
| `clarify` | [Improve UX copy, labels, and error messages](vendor/.agents/skills/impeccable/reference/clarify.md) |
| `adapt` | [Adapt for devices and screen sizes](vendor/.agents/skills/impeccable/reference/adapt.md) ([native](vendor/.agents/skills/impeccable/reference/adapt.native.md)) |
| `optimize` | [Diagnose and fix UI performance](vendor/.agents/skills/impeccable/reference/optimize.md) |
| `live` | [Visual mode: pick elements in the browser](vendor/.agents/skills/impeccable/reference/live.md) |
| `generate` | [Variants or versions of a named element to choose from in the live browser; no manual picking](vendor/.agents/skills/impeccable/reference/generate.md) |

For an inline critique, include the [rubric](vendor/.agents/skills/impeccable/reference/critique-rubric.md). `live` and `generate` are web-only. [Hooks](vendor/.agents/skills/impeccable/reference/hooks.md) and [doctor](vendor/.agents/skills/impeccable/reference/doctor.md) are separate utilities, not routine design steps.

## Offline use

The catalog ships text, not the launcher, agent configuration or browser bundle. Read `PRODUCT.md` and `DESIGN.md` directly. For an authorized local web scan with a reviewed project installation, `npx impeccable detect src/` checks markup and styles (exit 2: findings; 1: scan failure). If unavailable, report the skipped check. Do not accept an installation prompt or enable hooks, network access or delegation on the strength of a reference.
