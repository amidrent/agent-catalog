---
name: manimgl-3b1b
description: Author, lint, and render 3Blue1Brown-grade mathematical animations in ManimGL 1.7.2 (wgpu) on cloud-worker using video/audio pacing, zero-excess visual economy, 2024-2026 3b1b idioms, WGSL shaders, and visual keyframe auditing.
---

# 3Blue1Brown × ManimGL 1.7.2 (`wgpu`) Mega-Skill

Build clear, high-craft mathematical animations in **ManimGL 1.7.2 (`wgpu` + `manimlib` + `manim_cube_ext`)** grounded in three-way synchronization across 2024–2026 3Blue1Brown videos/audio, timed scripts (`3b1b/captions`), and production scenes (`3b1b/videos/_2024.._2026`).

## Scope & Hard Engine Boundaries

- **Use for:** 2D/3D math visualizations, algorithm explainers, vector fields, surfaces, conformal maps, and animated proof beats rendered via `manim-cube` on `cloud-worker`.
- **Do NOT use for:** Manim Community Edition (`from manim import *`), pre-2020 Cairo Manim (`v0.1.x`), or static slide decks/PDFs (use `visual-story`).
- **Hard runtime invariants:**
  - Target `ManimGL 1.7.2 (wgpu)` with `from manim_cube_ext import *` and `class MyScene(InteractiveScene):`.
  - Never use ManimCE-only APIs (`MathTex`, `Create`, `MovingCameraScene`, `self.move_camera`, `CYAN`, `add_fixed_in_frame_mobjects`) or private `3b1b/videos` `custom/` imports (`manim_imports_ext`, `Randolph`, `Mortimer`); prefer `self.frame` over `self.camera.frame`.
  - Never mutate `self.camera.background_color` inside `construct()`; call `apply_theme(self)` at the top of `construct()`.
  - Custom shaders on 1.7.2 `wgpu` use **WGSL (`*.wgsl`)**, not ModernGL GLSL.
  - Render exclusively on `cloud-worker` via `render-and-sync.sh ... --no-sync` (or the offline `manim-render --no-upload --no-sync` adapter); never render on `cloud-hub` or a laptop, and never upload without explicit approval.

## Progressive-Disclosure Routing Map

Load **only** the reference matching the current design step or failure symptom:

| Task or Symptom | Load Reference |
|---|---|
| Pacing, transitions, silence windows, music/SFX sync, cut vs continuous morph | [Video & Audio Craft](references/video-audio-craft.md) |
| Cluttered canvas, too many colors, weak narrative arc, "zero excess" staging | [Pedagogy & Visual Economy](references/pedagogy-and-visual-economy.md) |
| Porting `3b1b/videos` scenes, stripping `custom/`, Cairo/ModernGL → `wgpu` breaks | [API Evolution 2020–2026](references/api-evolution-2020-2026.md) |
| `Tex`, `t2c`, `TransformFromCopy`, `TransformMatchingTex`, live numbers | [Playbook: TeX & Algebra Morphing](references/playbooks/tex-and-algebra-morphing.md) |
| `ValueTracker`, `always_redraw`, `f_always`, ODEs, `VectorField`, `StreamLines` | [Playbook: Dynamic Systems & Updaters](references/playbooks/dynamic-systems-and-updaters.md) |
| 3D `reorient`, `Surface`/`SurfaceMesh`, depth test, clip planes, conformal maps, WGSL | [Playbook: 3D Camera, Surfaces & Shaders](references/playbooks/3d-camera-surfaces-and-shaders.md) |
| `time_span`, `lag_ratio`, `MoveToTarget`, `VHighlight`, `fix_in_frame`, safe layout | [Playbook: Choreography & Staging](references/playbooks/choreography-and-staging.md) |
| Concrete 2024–2026 3b1b blueprints with timestamps and `manim-cube` ports | [Case Studies 2024–2026](references/case-studies-2024-2026.md) |
| Fixing AI-slop defects (`MGL-01`..`MGL-15`) or running the static gate | [Anti-Patterns](references/anti-patterns.md) · [Linter](scripts/lint_manimgl_scene.py) |
| Headless `manim-cube` render flags, `ffprobe`/`ffmpeg` audit, TeX cache safety | [Cloud Cube Ops](references/cloud-cube-ops.md) |

## Six-Step Production Loop

1. **Beat & Audio-Pacing Plan (Zero Excess).** Write a 3–6 beat storyboard (*Hook → Toy Case → Visual Reframe → Algebra After Geometry → Zoom-Out*). Lock one semantic color map (`1` primary, `1` highlight, `≤2` contrast roles; muted grey scaffolding), assign every mobject an explicit fate (dim `0.15–0.35`, morph, or exit), and budget `0.5–1.5s` breathing waits after every reveal.
2. **Scaffold (`InteractiveScene` + `manim_cube_ext`).** Inherit `InteractiveScene`, call `apply_theme(self)` first, isolate constants as class attributes, and factor reusable geometry into `get_*` helpers.
3. **Static Anti-Slop Lint.** Run the stdlib linter before burning render cycles:
   ```sh
   python3 library/media/manimgl-3b1b/scripts/lint_manimgl_scene.py path/to/scene.py
   ```
   Resolve all `ERROR` findings (and justify or clear every `WARN`) before rendering.
4. **Low-Res Render (`--low --no-sync`).** Verify compilation and motion cheaply on `cloud-worker`:
   ```sh
   ~/manim-cube/bin/render-and-sync.sh <project> path/to/scene.py <SceneName> --low --no-sync
   ```
   Confirm `ffprobe` reports positive dimensions, frame count, and duration.
5. **Keyframe & Motion Visual Audit.** Extract keyframes at beat boundaries (`ffmpeg -i clip.mp4 -vf fps=0.5 frame_%03d.png`) and inspect both the video and stills with multimodal vision. Check for text/curve overlap, frame clipping, depth-test holes on translucent 3D shells, orphaned clutter, and rushed transitions. Iterate until visually clean.
6. **Final Render.** Promote to `--hd --no-sync` (or `--uhd --no-sync`) only after lint + low-res visual audit pass cleanly.

## Fast-Check Invariants

| Wrong / Slop | Correct (`ManimGL 1.7.2 wgpu`) |
|---|---|
| `MathTex(r"\frac{a}{b}")` / `Create(m)` | `styled_tex(R"\frac{a}{b}", t2c={...})` / `ShowCreation(m)` |
| `self.camera.background_color = BLACK` | `apply_theme(self, name="3b1b", gradient=True)` |
| `TrueDot(0.08)` | `TrueDot(point, radius=0.08)` or `glow_dot(point, color=YELLOW)` |
| `FadeIn(always_redraw_mob)` | `FadeIn(always_redraw_mob, suspend_mobject_updating=True)` |
| `frame.animate.reorient(30 * DEG, ...)` | `frame.animate.reorient(30, 65, 0, center, height)` (degrees, height) |
| Translucent `Surface` + `SurfaceMesh` default | `.deactivate_depth_test()` on both translucent shell and mesh |
| `FadeOut(eq1)` then `FadeIn(eq2)` | `TransformFromCopy` / `TransformMatchingTex` / `FadeTransform` |
| Unpinned title in a 3D orbiting scene | `make_header(...)` or `.fix_in_frame().set_z_index(10)` |
