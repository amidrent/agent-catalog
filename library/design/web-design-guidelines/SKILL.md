---
name: web-design-guidelines
description: Audit web UI accessibility, UX, responsive behavior and performance. Report terse file:line findings against the bundled Web Interface Guidelines.
---

# Web interface audit

Read the [review protocol](vendor/skills/web-design-guidelines/SKILL.md) and [pinned rules](vendor/skills/web-design-guidelines/references/command.md) offline. Ask for the files or pattern if missing. Review only that scope; do not fetch a moving ruleset or edit files as part of an audit.

- **Accessibility (a11y):** semantic controls, accessible names, keyboard order, visible focus, error announcements, contrast, zoom and reduced motion.
- **UX:** labels, paste, validation and recovery, navigation state, confirmation or undo, alternatives to gesture-only actions.
- **Typography & icons:** verify the actual render in the target locale and script (including Cyrillic where used) on both desktop and mobile viewports; apply `tabular-nums` strictly to aligned numeric columns, timers and counters (never globally on prose or labels); confirm each icon's semantics match the domain.
- **Responsive UI:** narrow widths, long text, safe areas, touch targets, sticky overlays, image sizing and layout shifts.

Apply the full checklist. Where rendering is available, try the critical flow by keyboard and touch at narrow and wide widths. Separate observed failures from checks that require a browser or assistive technology. A code review alone is not a WCAG certification.

Group findings by file. One line per issue, no preamble: `file:line - problem → concrete fix`. Mark a reviewed file with no findings as `✓ pass` and list any unverified checks separately.

```text
src/Search.tsx:24 - icon-only submit has no accessible name → add aria-label
src/Dialog.tsx:51 - sticky footer hides focused input → reserve scroll padding
```
