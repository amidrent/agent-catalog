---
name: ui-prototype
description: Compare 3–4 divergent throwaway UI prototypes on one live route with a variant switcher and state toggles before writing production CSS.
---

# Compare live UI variants before production CSS

Ask one [prototype question](vendor/skills/engineering/prototype/SKILL.md). For layout or interaction, follow the [UI branch](vendor/skills/engineering/prototype/UI.md). If the uncertainty is whether a state transition is valid, use the [logic branch](vendor/skills/engineering/prototype/LOGIC.md) instead: an in-memory model with visible actions, state and reset.

1. **Hold the task constant.** Start from the project's visual references and `DESIGN.md`. State the decision, for example: “Can a returning user find and resume the last draft on a phone?” Use the same real data, content, data density and surrounding navigation.
2. **Build 3–4 divergent, throwaway variants.** Change information hierarchy, layout and the route to the primary action. A resume-first timeline, a searchable list and a split preview answer different questions; three recolored grids do not. Do not commit to production CSS yet.
3. **Switch without losing context.** Use the existing route in development, or a clearly marked temporary route. A labeled switcher sets `?variant=A`, `B`, `C` or `D`. Support previous/next by touch and keyboard without intercepting input editing. Gate the variants and controls out of production.
4. **Add independent state toggles.** Keep the selected state across variant changes: populated, empty, loading, error, offline and long content. Show the current state, offer reset and simulate writes in memory. Never send a prototype mutation to a real service.
5. **Compare the same task live** on desktop and mobile. For previews behind an auth proxy, send `credentials: "same-origin"` on same-origin API requests (never `"omit"`), run the server detached so it survives turn exit, and verify live `200 OK` on both HTML and API endpoints before sharing the link. Share the run command, variant URLs and what to try. Check taps, focus order, clipping and recovery. Ask which direction wins and which part, if any, to borrow from another.
6. **Keep the decision, not the scaffolding.** Record the winner and rationale in `DESIGN.md`. Reimplement it with production tokens, behavior and tests. Keep the switcher, state controls, temporary routes and losing CSS out of the shipped build; archive only where authorized.
