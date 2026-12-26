# ManimGL Anti-Patterns Catalog (15 Concrete AI-Slop Defects)

Every defect below has been observed repeatedly in LLM-generated Manim scripts and causes either a runtime crash on ManimGL 1.7.2 (`wgpu`), a broken 3D/updater render, or visual neuro-slop. All 15 defects map 1-to-1 to rule IDs `MGL-01`..`MGL-15` in [lint_manimgl_scene.py](../scripts/lint_manimgl_scene.py).

---

## Runtime & API Breakage Gates (`ERROR`)

### `MGL-01` — ManimCE or Private `3b1b/videos` Imports
- **Bad:** `from manim import *`, `from manim_imports_ext import *`, `from custom.characters.pi_creature import *`.
- **Why it breaks:** ManimCE (`manim`) is not installed in `manim-cube`; `manim_imports_ext` and `custom/` only exist inside Grant's private `3b1b/videos` tree.
- **Fix:** Always import `from manim_cube_ext import *` (or `from manimlib import *`).

### `MGL-02` — ManimCE-Only Classes, Animations & Camera Methods
- **Bad:** `MathTex(...)`, `Create(mob)`, `MovingCameraScene`, `TexTemplate()`, `self.move_camera(...)`, `self.set_camera_orientation(...)`, `self.begin_ambient_camera_rotation(...)`, `self.add_fixed_in_frame_mobjects(...)`.
- **Why it breaks:** Raises `NameError` or `AttributeError` immediately on ManimGL 1.7.2. (Note: `self.camera.frame` does exist in ManimGL 1.7.2 as an alias for `self.frame`, so `self.camera.frame` is flagged as a style `WARN` under `MGL-08` rather than an `ERROR`.)
- **Fix:** Use `Tex`/`styled_tex`, `ShowCreation`, `InteractiveScene`, `self.frame.animate.reorient(...)`, `self.frame.add_ambient_rotation(angular_speed=...)`, and `mob.fix_in_frame()`.

### `MGL-03` — Mutating `self.camera.background_color` Inside `construct()`
- **Bad:** `self.camera.background_color = "#11141B"` inside `construct()`.
- **Why it breaks:** Silent no-op in ManimGL 1.7.2 `wgpu` headless renders (background stays pure `#000000` or config default, breaking `ink`/`paper` themes).
- **Fix:** Call `apply_theme(self, name="3b1b", gradient=True)` at the top of `construct()`.

### `MGL-04` — Passing Radius as First Positional Argument to `TrueDot`
- **Bad:** `TrueDot(0.08, color=YELLOW)`.
- **Why it breaks:** First positional arg of `TrueDot(center=ORIGIN, radius=...)` is `center` (`Vect3`), not radius.
- **Fix:** `TrueDot(point, radius=0.08)` or `glow_dot(point, color=YELLOW)`.

### `MGL-05` — Non-Existent Color Constant `CYAN`
- **Bad:** `curve.set_color(CYAN)`.
- **Why it breaks:** `CYAN` does not exist in `manimlib.constants` (`NameError`).
- **Fix:** Use `TEAL`, `TEAL_C`, or `BLUE_B`.

### `MGL-06` — Animating an `always_redraw` Mobject Without `suspend_mobject_updating=True`
- **Bad:**
  ```python
  tangent = always_redraw(lambda: axes.get_tangent_line(x.get_value(), graph))
  self.play(FadeIn(tangent))
  ```
- **Why it breaks:** The updater runs every frame during `FadeIn`/`ShowCreation`/`Write`, overwriting animated opacity/stroke progress so the object pops in instantly on frame 1.
- **Fix:** `self.play(FadeIn(tangent, suspend_mobject_updating=True))`.

### `MGL-07` — Non-Raw LaTeX String Containing Backslash Escapes
- **Bad:** `Tex("\frac{1}{2} + \theta + \alpha")` (missing `r`/`R` prefix).
- **Why it breaks:** Python silently turns `\f`, `\t`, `\a`, `\b`, `\n`, `\r`, `\v` into ASCII control characters (`0x0c`, tab, bell, backspace), crashing `pdflatex` with cryptic errors.
- **Fix:** Always prefix LaTeX strings with `R"..."` or `r"..."`.

---

## Visual Craft, 3D & Anti-Slop Gates (`WARN` / `--strict`)

### `MGL-08` — Legacy `Scene` / `ThreeDScene` or `self.camera.frame` Style Drift
- **Bad:** `class MyPlot(ThreeDScene):`, `class MyPlot(Scene):`, or `self.camera.frame.reorient(...)`.
- **Why it hurts:** `ThreeDScene` is a deprecated pre-2021 class (`0` uses in `_2024.._2025`); while base `Scene` already defines `remove_all_except` and `set_floor_plane` and aliases `self.frame = self.camera.frame`, `InteractiveScene` + `self.frame` is the universal 2024–2026 3b1b convention with interactive embed/selection parity.
- **Fix:** Inherit `class MyPlot(InteractiveScene):` and address the camera via `self.frame`.

### `MGL-09` — Missing `apply_theme(self)` Backdrop in `construct()`
- **Bad:** Adding mobjects directly without calling `apply_theme(self)` (or `FullScreenRectangle` backdrop).
- **Why it hurts:** Scene ignores `MANIM_CUBE_THEME` (`3b1b`/`ink`/`paper`) and loses subtle GPU backdrop depth.
- **Fix:** Call `apply_theme(self, gradient=True)` (or `apply_theme(self)`) as the first line of `construct()`.

### `MGL-10` — `Tex` / `TexText` Without Readability Backstroke
- **Bad:** Bare `Tex(R"f(x) = x^2")` placed near curves, grids, or axes with no `.set_backstroke(...)`.
- **Why it hurts:** Thin LaTeX strokes break up visually wherever an axis line or curve passes behind glyphs.
- **Fix:** Use `styled_tex(...)` (from `manim_cube_ext`) or chain `.set_backstroke(backstroke_color(), 4)`.

### `MGL-11` — Radians Passed Into `frame.reorient(...)`
- **Bad:** `self.frame.animate.reorient(30 * DEG, 70 * DEGREES, 0)` or `reorient(PI / 4, ...)`.
- **Why it hurts:** `reorient` expects **degrees** (`30`, `70`); multiplying by `DEG` (`0.01745`) tilts the camera by only `1.2°` so the 3D scene looks completely flat!
- **Fix:** Pass plain degrees: `self.frame.animate.reorient(30, 70, 0, ORIGIN, 7.5)`.

### `MGL-12` — Translucent 3D `Surface` + `SurfaceMesh` Missing `.deactivate_depth_test()`
- **Bad:** Creating a translucent `Surface` / `ParametricSurface` / `Sphere` (`opacity < 1.0`) alongside `SurfaceMesh` without calling `.deactivate_depth_test()`.
- **Why it hurts:** In ManimGL 1.7.2 `wgpu`, front-face depth writes punch black rectangular holes through rear surfaces and cause harsh wireframe z-fighting during camera orbits.
- **Fix:** Call `.deactivate_depth_test()` on both the translucent surface and its `SurfaceMesh`.

### `MGL-13` — Unpinned Title / HUD in a 3D Camera Scene
- **Bad:** Placing `title.to_edge(UP)` in a scene that calls `frame.reorient(...)` without `.fix_in_frame()`.
- **Why it hurts:** The header tilts edge-on and drifts off-screen as soon as the 3D camera rotates.
- **Fix:** Use `make_header(...)` or chain `.fix_in_frame().set_z_index(10)`.

### `MGL-14` — Missing Breathing Pauses (`self.wait`) or `AnimatedStreamLines` 1.7.2 Bug
- **Bad (a):** Two or more `self.play(...)` calls with zero `self.wait(...)` pauses, or five+ consecutive `self.play(...)` calls without a breathing wait — produces frantic, breathless animation.
- **Bad (b):** Instantiating bare `AnimatedStreamLines(...)` directly on ManimGL 1.7.2 (`wgpu`), where `Scene.update_mobjects()` passes `frame_rate=...` into `AnimatedStreamLines.update(self, dt=0)` and raises `TypeError`.
- **Fix:** Insert `self.wait(0.6)`–`self.wait(1.5)` after every conceptual beat, and wrap `AnimatedStreamLines` in a 3-line subclass accepting `def update(self, dt=0, **kwargs): super().update(dt)`.

### `MGL-15` — Visual Slop: Blunt `FadeOut`+`FadeIn` on Formulas or Chromatic Rainbow Overload
- **Bad (a):** `self.play(FadeOut(eq1))` immediately followed by `self.play(FadeIn(eq2))` on two `Tex` equations instead of morphing shared symbols.
- **Bad (b):** Using `> 5` distinct chromatic color families (`BLUE`, `TEAL`, `GREEN`, `YELLOW`, `GOLD`, `ORANGE`, `RED`, `PINK`, `PURPLE`, `MAROON`) in one scene, or adding `> 12` mobjects without any dimming/cleanup (`set_opacity`, `fade`, `FadeOut`, `remove`, `remove_all_except`).
- **Fix:** Morph formulas via `TransformMatchingTex`, `TransformFromCopy`, or `FadeTransform`; cap chromatic palette to `≤ 4` semantic roles; explicitly dim (`0.20–0.35`) or retire every mobject when advancing beats.
