---
name: emil-design-eng
description: Make mobile web UI and PWAs feel native. Implement touch gestures, Apple-style interactions and interruptible animations, then review motion on real devices.
---

# Design engineering for touch and motion

Start with one interaction: what should follow the finger, what should happen on release, and how can the user change their mind? Keep the project's `DESIGN.md` and platform conventions. Read the narrowest matching guide, not six style prompts at once.

| Symptom or task | Guide | Check |
|---|---|---|
| A PWA feels like a desktop page on a phone | [mobile-native](vendor/skills/mobile-native/SKILL.md) | Safe areas, dynamic viewport, sticky hover, keyboard resize and scroll chaining. Preserve pinch zoom. |
| An iOS-style sheet feels disconnected from its trigger | [apple-design](vendor/skills/apple-design/SKILL.md) | Translate Apple interaction principles to the web: immediate feedback, spatial continuity and interruptibility. |
| A control, tooltip or popover needs polish | [emil-design-eng](vendor/skills/emil-design-eng/SKILL.md) | Press feedback, hit area, hover capability, origin and timing. |
| Swipe, drag or snap competes with scrolling | [gestures](vendor/skills/gestures/SKILL.md) | Track 1:1, preserve the other scroll axis, handle cancellation and use distance and velocity on release. Provide a tap and keyboard alternative. |
| A new transition needs a purpose and implementation | [animate](vendor/skills/animate/SKILL.md) and [recipes](vendor/skills/animate/RECIPES.md) | Decide whether to animate at all. Match easing or spring to intent and give reduced motion an equivalent end state. |
| Existing animations lag, jump or keep playing after reversal | [review-animations](vendor/skills/review-animations/SKILL.md) and [standards](vendor/skills/review-animations/STANDARDS.md) | Inspect the interrupted path, not only a recording of a completed cycle. |

Use the [UI cheatsheet](vendor/ui-cheatsheet.md) for spot checks. Try a slow drag, a fast flick, reversal mid-transition and cancellation. Repeat with reduced motion, keyboard navigation and a real touch device. Report the trigger, observed result and smallest fix. Distinguish browser emulation from hardware evidence; these web guides do not implement a native SDK.
