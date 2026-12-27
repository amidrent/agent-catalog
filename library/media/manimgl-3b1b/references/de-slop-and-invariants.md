# De-Slop & Invariants: Killing AI-Manim Slop + `MGL-01..MGL-15` Gate

LLMs trained on mixed ManimCE tutorials, old 2016 Cairo snippets, and generic slide decks carry a strong default prior toward **busy, broken, breathless "AI-Manim slop"**. Left uncorrected, that prior produces rainbow diagrams, colliding white equations, instant-popping updaters, flat 3D cameras, and runtime crashes on `ManimGL 1.7.2 (wgpu)`.

This file applies Serge Shima's **contrastive De-Slop discipline** (*concrete measured replacements, never vague adjectives*) alongside the **engine anti-hallucination barrier** and the 15 automated AST rules in [lint_manimgl_scene.py](../scripts/lint_manimgl_scene.py).

---

## 1. Contrastive Table: Default LLM-Manim Slop → Measured 3Blue1Brown Craft

Every row below names a concrete default trap and its measured 3b1b replacement:

| Visual / Code Axis | Default LLM-Manim Slop (Prior) | Measured 3Blue1Brown Craft (`ManimGL 1.7.2 wgpu`) |
|---|---|---|
| **Opening & Framing** | Cold definition + title banner + full equation dumped at `t = 0.0 s` | Pure `#000000` (or `#0B0D12→#1C212E` `apply_theme(self, gradient=True)`), concrete 1D/2D toy object first; algebra arrives *after* geometry |
| **Background Layering** | `self.camera.background_color = ...` (silent no-op in 1.7.2) or flat grey everywhere | `apply_theme(self, gradient=True)` (`z_index = -1000`, `fix_in_frame()`) for live math; `#1A1A1A` charcoal plate + thin grey border strictly for meta/recap cards |
| **Palette & Color Count** | 7–10 rainbow colors (`RED, ORANGE, YELLOW, GREEN, BLUE, PURPLE, PINK, GOLD`) + floating legend box | `≤ 4` chromatic semantic roles locked in one `T2C` dict (`YELLOW` spotlight, `BLUE_C`/`TEAL_C` primary, `RED_B` counterpoint/constraint, `GREEN_C` target/updated) + muted greys (`GREY_D`); zero legend boxes |
| **Active Focus & Dimming** | Every mobject stays at `opacity = 1.0` forever until the screen chokes | `Active Focus ≤ 1`: non-active context explicitly dimmed to `0.15–0.35`, demoted to a corner thumbnail (`scale(0.32).to_corner(...)`), morphed, or pruned via `FadeOut` / `remove_all_except` |
| **Equation Transitions** | `self.play(FadeOut(eq1))` then `self.play(FadeIn(eq2))` | `TransformFromCopy` (geometry → algebra), `TransformMatchingTex(..., key_map=...)` (algebraic rewrite), or `FadeTransform` (topology change) |
| **Text Readability** | Bare white `Tex(...)` colliding with curves, grids, or axes | `styled_tex(R"...", t2c=T2C)` (auto `.set_backstroke(backstroke_color(), 4)`) + `.set_max_width(FRAME_WIDTH - 1.2)` + explicit `.set_fill(...)` when tinting without `t2c` |
| **Pacing & Silence** | 6 chained `self.play(...)` calls with `0` `self.wait()` pauses, `run_time = 0.5 s` everywhere | Median transform `1.5–3.0 s`, 3D camera moves `2.5–5.0 s`, mandatory `self.wait(0.6)`–`self.wait(1.5)` breath after every conceptual reveal; calm static holds (`6–19 s` in narrated essays) |
| **Numbers & Math Truth** | Hand-typed fake approximations (`0.42`, `0.58`) that do not sum to `1.0` or match plotted curves | Compute all displayed numbers, softmax weights, curves, and switching times from one shared Python formula; verify with an independent numerical oracle (`1e-6` tolerance) |
| **Dynamic Updaters** | `FadeIn(always_redraw_mob)` (pops in at frame 1) or rebuilding `Tex` every frame | `FadeIn(mob, suspend_mobject_updating=True)` + `make_number_changeable("0.00")` + `f_always` (zero per-frame `pdflatex`) |
| **3D Camera & HUD** | `self.move_camera(phi=70*DEG)` or `reorient(30*DEG, 65*DEG, 0)` + unpinned `title.to_edge(UP)` | `self.frame.animate.reorient(30, 65, 0, center, height)` (**plain degrees, `theta` first!**) + `make_header(...)` or `.fix_in_frame().set_z_index(10)` |
| **Translucent 3D Shells** | Translucent `Sphere`/`Surface` + `SurfaceMesh` with default depth test (black dropouts & z-fighting) | Call `.deactivate_depth_test()` on **both** the translucent `Surface` and its `SurfaceMesh`; keep `.apply_depth_test()` on opaque solids & 3D `VectorField` |
| **StreamLines & Shaders** | Bare `AnimatedStreamLines(lines)` (`TypeError: frame_rate`) or GLSL `shader_folder` | `SafeAnimatedStreamLines` (`def update(self, dt=0, **kwargs): super().update(dt)`) + single `.wgsl` file (`shader_file`, `uniform_block_dtype`, 4-float array alignment) |
| **Private 3b1b Dependencies** | `from manim_imports_ext import *`, `Randolph()`, `TeacherStudentsScene`, hardcoded Dropbox paths | `from manim_cube_ext import *`, `InteractiveScene`, pure procedural geometry, `VHighlight`/`FlashAround` focus instead of Pi-creatures |

**Banned Booster Adjectives (in storyboards/treatments):** Never write *"cinematic"*, *"stunning"*, *"dynamic camera"*, *"clean modern aesthetics"*, *"visually engaging"*, or *"beautiful animation"*. State the exact hex, opacity, `reorient` angles, `time_span`, wait seconds, and geometric action instead.

---

## 2. Anti-Hallucination Engine Barrier (`ManimGL 1.7.2 wgpu` vs `ManimCE` vs `Cairo`)

Never mix APIs across engines. Verify every symbol against this barrier:

| Hallucinated / Legacy Symbol | Origin | Status in `ManimGL 1.7.2 (wgpu)` | Exact Verified Replacement |
|---|---|---|---|
| `from manim import *` | ManimCE | **CRASH (`ModuleNotFoundError`)** | `from manim_cube_ext import *` (or `from manimlib import *`) |
| `MathTex(...)` / `Create(m)` | ManimCE | **CRASH (`NameError`)** | `Tex(R"...", t2c=...)` or `styled_tex(...)` / `ShowCreation(m)` |
| `TexTemplate()` / `CYAN` | ManimCE | **CRASH (`NameError`)** | `Tex(..., additional_preamble=...)` / `TEAL`, `TEAL_C`, `BLUE_B` |
| `MovingCameraScene` / `move_camera` / `set_camera_orientation` / `begin_ambient_camera_rotation` / `add_fixed_in_frame_mobjects` | ManimCE & Pre-2020 Cairo | **CRASH (`NameError` / `AttributeError`)** | `InteractiveScene`, `self.frame.animate.reorient(theta, phi, gamma, center, height)`, `self.frame.add_ambient_rotation(...)`, `mob.fix_in_frame()` |
| `OldTex` / `OldTexText` / `TexMobject` / `TextMobject` | Pre-2020 Cairo | **NOT EXPORTED / REMOVED** | `Tex(R"...")`, `TexText(R"...")`, `Text("...")` |
| `CONFIG = {...}` / `digest_config` | Pre-2021 Cairo/GL | **REMOVED (silently ignored / `NameError`)** | Python class attributes + explicit `__init__` params |
| `GraphScene` / `LinearTransformationScene` / `ZoomedScene` / `SampleSpaceScene` | Pre-2020 Cairo | **REMOVED FROM `manimlib`** | `InteractiveScene` + `Axes` / `NumberPlane` + `ApplyMatrix` / `SampleSpace` + `self.frame` |
| `ParametricFunction` / `DoubleArrow` | ManimCE & Cairo | **REMOVED** | `ParametricCurve(fn, t_range=(a, b, dt))` / `Line(a, b).add_tip().add_tip(at_start=True)` |
| `self.play(mob.shift, RIGHT)` | Pre-2020 Cairo | **CRASH (`TypeError` at `animation.py:237`)** | `self.play(mob.animate.shift(RIGHT))` |
| `set_stroke(..., background=True)` | Pre-2020 Cairo | **CRASH (`TypeError`)** | `.set_backstroke(BLACK, 4)` (or `behind=True`) |
| `mob.fade(0.5).shift(UP)` | Silent 1.7.2 trap | **CRASH on base `Mobject` (`NoneType` has no `.shift`; only `VMobject.fade()` returns `self`)** | `mob.set_opacity(0.5).shift(UP)` |
| `Arrow(..., stroke_width=6)` | Silent 1.7.2 trap | **VISUAL BUG (outlines filled shaft)** | `Arrow(..., thickness=3.5, fill_color=..., stroke_width=0)` |
| `ShaderWrapper` / `VShaderWrapper` / `shader_folder` | ModernGL (2021–2025) | **DELETED IN `wgpu` 1.7.2** | `shader_file = "...wgsl"`, `data_dtype`, `uniform_block_dtype(*COMMON_UNIFORMS, ...)` |
| `manim_imports_ext` / `custom.*` | Private `3b1b/videos` | **CRASH (`ModuleNotFoundError`)** | `from manim_cube_ext import *` + pure `manimlib` helpers |

---

## 3. Automated Static Gate: 15 Concrete Defects (`MGL-01..MGL-15`)

All 15 defects below are enforced deterministically by [lint_manimgl_scene.py](../scripts/lint_manimgl_scene.py) (pure stdlib Python). Run with `--strict` before rendering:
```sh
python3 -B library/media/manimgl-3b1b/scripts/lint_manimgl_scene.py path/to/scene.py --strict
```

### Runtime & API Breakage Gates (`ERROR`)
- **`MGL-01` — Forbidden Imports:** `manim`, `manim_imports_ext`, `custom.*`. Fix: `from manim_cube_ext import *`.
- **`MGL-02` — ManimCE-Only Symbols & Camera Methods:** `MathTex`, `Create`, `MovingCameraScene`, `TexTemplate`, `.move_camera`, `.set_camera_orientation`, `.begin_ambient_camera_rotation`, `.add_fixed_in_frame_mobjects`.
- **`MGL-03` — Mutating `self.camera.background_color`:** Silent no-op in `wgpu` headless renders. Fix: `apply_theme(self, gradient=True)`.
- **`MGL-04` — `TrueDot(<numeric>)`:** First positional arg is `center` (`Vect3`), not `radius`. Fix: `TrueDot(pt, radius=0.055)` or `glow_dot(pt)`.
- **`MGL-05` — Non-Existent Constant `CYAN`:** Scope-aware check. Fix: `TEAL`, `TEAL_C`, or `BLUE_B`.
- **`MGL-06` — Animating `always_redraw` Without `suspend_mobject_updating=True`:** Causes instant frame-1 pop-in. Fix: pass `suspend_mobject_updating=True`.
- **`MGL-07` — Non-Raw LaTeX Strings / f-Strings:** Unprefixed `\frac`, `\theta`, `\alpha` turn into control escapes (`\f`, `\t`, `\a`). Fix: `R"..."` / `r"..."` / `Rf"..."`.

### Visual Craft, 3D & Anti-Slop Gates (`WARN` / Fails under `--strict`)
- **`MGL-08` — Legacy `Scene` / `ThreeDScene` or `self.camera.frame`:** Inherit `InteractiveScene` and address camera via `self.frame`.
- **`MGL-09` — Missing `apply_theme(self)` Backdrop:** Call `apply_theme(self, gradient=True)` as line 1 of `construct()`.
- **`MGL-10` — Bare `Tex`/`TexText` Without `.set_backstroke(...)`:** Use `styled_tex(...)` or chain `.set_backstroke(backstroke_color(), 4)`.
- **`MGL-11` — Radians Passed to `frame.reorient(...)`:** `reorient` expects **plain degrees** (`30`, `65`, `0`), never `30 * DEG` or `PI / 4`.
- **`MGL-12` — Translucent 3D `Surface` + `SurfaceMesh` Missing `.deactivate_depth_test()`:** Call `.deactivate_depth_test()` individually on both translucent surface and paired `SurfaceMesh`.
- **`MGL-13` — Unpinned HUD (`.to_edge` / `.to_corner`) in a 3D `reorient` Scene:** Pin via `make_header(...)` or `.fix_in_frame().set_z_index(10)`.
- **`MGL-14` — Breathless Animation (Missing `self.wait`) or Bare `AnimatedStreamLines`:** Insert `0.6–1.5 s` breathing waits (`≥ 1` wait for `≥ 2` plays; never `≥ 5` consecutive plays without a wait) and wrap `AnimatedStreamLines` in `SafeAnimatedStreamLines` (`update(self, dt=0, **kwargs)`).
- **`MGL-15` — Visual Slop:** (a) Blunt `FadeOut(eq1)` + `FadeIn(eq2)` on TeX; (b) `> 5` chromatic color families in one scene; (c) adding `> 12` mobjects without any dimming, morphing, or removal fate.

Inline escape hatch (only with explicit justification): append `# noqa: MGL-XX` as a real Python comment (`MGL-00` syntax errors cannot be suppressed).
