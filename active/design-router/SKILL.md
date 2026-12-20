---
name: design-router
description: Route web/mobile UI, PWA, PDF, slides, charts and diagrams.
---

# Design router

Run `catalog search "<intent>" --cluster design --limit 3`, then read the matching guide with `catalog show <id>`.

**Web / mobile UI & PWA.** Lock `DESIGN.md` from visual references (`extract-taste` for screenshots, `design-extract` for live sites and token lint). Compare 3–4 divergent live variants with `ui-prototype` before production CSS. Use `impeccable` for design or redesign, `emil-design-eng` for touch and motion, `web-design-guidelines` for accessibility and UX audits.

**PDF / slides / charts / diagrams.** Choose a preset for the format and audience with `catalog list design`. Open its paired palette (e.g. `catalog show design/palettes/swiss.yaml`) and `catalog show design/pdf-craft-checklist.md`. Check rendered fonts, offline math, labels and figures against the data.
