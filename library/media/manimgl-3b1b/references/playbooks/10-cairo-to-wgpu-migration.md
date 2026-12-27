# Playbook 10: Cairo (2015–2020) & `custom/` → `ManimGL 1.7.2 wgpu` Migration

Exhaustive AST-verified porting playbook covering **100% of `3b1b/videos/_2015.._2020`** (`233` files), **18/18 `once_useful_constructs/`**, and **11/11 `custom/`** files onto clean **`ManimGL 1.7.2 (wgpu)` + `manim_cube_ext.py`**.

---

## 1. Master Lookup Table: Legacy `2015–2020` → `ManimGL 1.7.2 wgpu` (AST Counts)

| Category | Legacy Pattern (`AST Count`) | Modern `ManimGL 1.7.2 wgpu` Equivalent |
|---|---|---|
| **Config** | `CONFIG = {...}` + `digest_config` (`1,837` + `35`) | Python class attributes (`default_frame_orientation`, custom attrs) + explicit `__init__` params |
| **LaTeX** | `OldTex` / `TexMobject` (`4,337`) | `Tex(R"...", t2c={...}, isolate=[...], font_size=48)` or `styled_tex(...)` |
| **Text + Math** | `OldTexText` / `TextMobject` (`4,073`) | `TexText(R"... $x$ ...")` (inline math) or `Text("...")` (Pango, no LaTeX) |
| **Raw Escapes** | `"\frac{1}{2}"` (`4,077`) | Raw strings `R"\frac{1}{2}"` / `r"..."` / `Rf"..."` (`MGL-07`) |
| **Size kwarg** | `OldTex(..., size=0.8)` (`53`) | `Tex(..., font_size=36)` (default `48`) |
| **Graphing** | `class S(GraphScene): setup_axes(); get_graph(f)` (`79` + `138`) | `class S(InteractiveScene): axes = Axes(x_range=(a, b, s), y_range=(c, d, s)); axes.get_graph(f)` |
| **Axes / Lines** | `Axes(x_min=-5, x_max=5)` / `NumberLine(tick_frequency=0.5)` (`112`) | `Axes(x_range=(-5, 5, 1), y_range=(-3, 3, 1))` / `NumberLine(x_range=(-5, 5, 0.5))` |
| **NumberPlane** | `NumberPlane(x_radius=8, secondary_line_ratio=4)` (`19`) | `NumberPlane(x_range=(-8, 8, 1), y_range=(-4, 4, 1), faded_line_ratio=4)` |
| **Graph Helpers** | `get_vertical_line_to_graph` / `get_area` (`73`) | `axes.get_v_line_to_graph(x, g)` / `axes.get_area_under_graph(g, x_range=(a, b))` / `axes.get_riemann_rectangles(...)` |
| **Linear Alg** | `LinearTransformationScene` + `self.apply_matrix(M)` (`100` + `44`) | `InteractiveScene` + `NumberPlane` + `self.play(ApplyMatrix(M, group))` |
| **3D Camera** | `set_camera_orientation(phi=70*DEG, theta=-45*DEG)` (`42`) | `self.frame.reorient(-45, 70, 0)` (**plain DEGREES, `theta` FIRST!**) |
| **3D Move/Orbit** | `move_camera(...)` (`83`) / `begin_ambient_camera_rotation` (`52`) | `self.play(self.frame.animate.reorient(...))` / `self.frame.add_ambient_rotation(angular_speed=5 * DEG)` |
| **3D HUD / Bill.** | `add_fixed_in_frame_mobjects(m)` (`42`) / `add_fixed_orientation_mobjects` | `m.fix_in_frame().set_z_index(10)` / `face_camera(m, self.frame)` |
| **2D Camera** | `MovingCameraScene` / `ZoomedScene` / `self.camera.frame` (`113`) | `InteractiveScene` + `self.frame.animate.reorient(center=pt, height=4.0)` |
| **Curves / Surf** | `ParametricFunction(..., t_min=0, t_max=TAU)` (`27`) / `Sphere.func` | `ParametricCurve(f, t_range=(0, TAU, 0.05))` / `ParametricSurface(uv_func, u_range=..., v_range=...)` |
| **Vector Fields** | `VectorField(lambda p: ..., delta_x=0.5)` / `StreamLines(f, virtual_time=3)` (`51`) | `VectorField(batch_fn, plane, density=2.0)` / `SafeAnimatedStreamLines(StreamLines(fn, plane, solution_time=3))` |
| **Method Anims** | `ApplyMethod(m.shift, RIGHT)` (`829`) / `(m.shift, RIGHT)` tuple (`TypeError`!) | `m.animate.shift(RIGHT)` (chaining supported) |
| **Fades / Intro** | `FadeInFromDown` (`404`) / `FadeInFromLarge` (`48`) / `ShimmerIn` (`175`) | `FadeIn(m, shift=UP)` / `FadeIn(m, scale=0.5)` / `LaggedStartMap(FadeIn, grp, lag_ratio=0.05)` |
| **Arc Transform** | `CounterclockwiseTransform(a, b)` (`35`) | `Transform(a, b, path_arc=120 * DEG)` |
| **Arrows** | `Arrow(..., stroke_width=6)` (`885`) / `DoubleArrow` (`35`) | `Arrow(..., thickness=3.5, stroke_width=0)` / `Line(a, b).add_tip().add_tip(at_start=True)` |
| **Live Numbers** | `ContinualChangingDecimal(dec, f)` (`24`) | `dec = eq.make_number_changeable("0.00"); f_always(dec.set_value, tracker.get_value)` |
| **Backstroke** | `.add_background_rectangle()` (`637`) / `set_stroke(..., background=True)` | `styled_tex(...)` or `.set_backstroke(BLACK, 4)` (`behind=True`) |
| **Shaders (GL)** | `ShaderWrapper` / `shader_folder = "foo"` (2021–2025) | Single `.wgsl` file (`shader_file`, `uniform_block_dtype`, `#INSERT`) |

---

## 2. Eleven Compact Before → After Porting Recipes

1. **`CONFIG` → class attributes:** Replace `CONFIG = {"x_max": 3}` with `x_range = (-3, 3, 1)` on `InteractiveScene` and call `apply_theme(self, gradient=True)` first in `construct()`.
2. **`OldTex` → `styled_tex`:** Replace `OldTex("\\frac{d}{dx}", "x^2")` with `styled_tex(R"\frac{d}{dx} x^2", t2c={"x": BLUE_C}, isolate=["x^2"])`.
3. **`GraphScene` → `Axes`:** Replace `self.setup_axes(); self.get_graph(f)` with `axes = Axes(...); g = axes.get_graph(f)`; replace removed `get_secant_slope_group` with 6 lines of `ValueTracker` + `always_redraw` using `axes.i2gp(x, g)` (remember `suspend_mobject_updating=True`!).
4. **`LinearTransformationScene` → `NumberPlane` + `ApplyMatrix`:** Keep a faint `bg_grid`, put `(grid, unit_sq, i_hat, j_hat)` in one `VGroup`, and animate `ApplyMatrix(M, group)`.
5. **Cairo 3D Camera → `self.frame.reorient`:** Replace `set_camera_orientation(phi=70*DEG, theta=-45*DEG)` with `self.frame.reorient(-45, 70, 0)` (degrees, `theta` first!), and `add_fixed_in_frame_mobjects(t)` with `t.fix_in_frame().set_z_index(10)`.
6. **VectorField & StreamLines:** Pass `coordinate_system` (`plane`/`axes`), write shape-agnostic callbacks (`(d,)` and `(N, d)`), and wrap `AnimatedStreamLines` in `SafeAnimatedStreamLines` (`def update(self, dt=0, **kwargs): super().update(dt)`).
7. **`ParametricFunction` → `ParametricCurve` / `ImplicitFunction`:** Replace `t_min/t_max` with `t_range=(a, b, dt)`.
8. **Bare tuples & directional fades:** Replace `self.play(mob.next_to, t, UP)` (`TypeError` in `1.7.2`!) with `self.play(mob.animate.next_to(t, UP))`, and `FadeInFromDown(m)` with `FadeIn(m, shift=UP)`.
9. **`ContinualChangingDecimal` → `make_number_changeable` + `f_always`:** Embed live `DecimalNumber` directly inside `styled_tex` with `edge_to_fix=LEFT`.
10. **Translucent `Surface` + `SurfaceMesh`:** Override `uv_func` (not `func`), never iterate `sphere.submobjects` (single GPU triangle mesh), and call `.deactivate_depth_test()` on both translucent surface and paired `SurfaceMesh`.
11. **`set_stroke(background=True)` & `Mobject.fade()` & `rate_func=None`:** Replace with `.set_backstroke(BLACK, 4)` (`behind=True`), `.set_opacity(0.5)` (base `Mobject.fade()` returns `None`, though `VMobject.fade()` returns `self`), and explicit `rate_func=linear`.

---

## 3. Complete Disposition of All 18 `once_useful_constructs/` Files

| File | Verdict in `ManimGL 1.7.2 wgpu` | Exact Replacement |
|---|---|---|
| `graph_scene.py` | **SUPERSEDED** | `Axes` (`CoordinateSystem`) methods in `manimlib` |
| `vector_space_scene.py` | **REWRITE IN SCENE** | `NumberPlane` + `ApplyMatrix` + `f_always` labels |
| `complex_transformation_scene.py` | **REWRITE IN SCENE** | `ComplexPlane.prepare_for_nonlinear_transform()` + `ApplyComplexFunction` |
| `sample_space_scene.py` | **PARTIALLY SUPERSEDED** | `SampleSpace` IS in `manimlib/mobject/probability.py`; animate directly |
| `reconfigurable_scene.py` | **SUPERSEDED** | `ValueTracker` + `always_redraw` + `save_state()` |
| `linear_algebra.py` | **PARTIALLY SUPERSEDED** | `Matrix`/`IntegerMatrix`/`DecimalMatrix` in `manimlib` |
| `fractals.py` | **PARTIALLY SUPERSEDED** | `MandelbrotFractal`/`NewtonFractal` in `manimlib/mobject/fractals.py`; port custom Hilbert curves without `CONFIG` |
| `light.py` / `graph_theory.py` | **PORTABLE MATH UTILITY** | Rewrite rendering cleanly with `VMobject`/`Dot`/`Line`/`glow_dot`/`set_z_index` |
| `butterfly_curve.py` | **SUPERSEDED** | 3-line `ParametricCurve` |
| `matrix_multiplication.py` | **REWRITE IN SCENE** | `Matrix` + `SurroundingRectangle` + `TransformFromCopy` |
| `arithmetic.py`, `combinatorics.py`, `counting.py` | **LEGACY ONE-OFF** | `Tex` + `VGroup.arrange()` + `Integer` + `LaggedStart` |
| `region.py` | **OBSOLETE** | `Polygon` + `BooleanOps` (`Intersection`, `Union`, `Difference`) |
| `dict_shenanigans.py`, `homeless.py`, `sed.py` | **OBSOLETE / DO NOT PORT** | Retired `CONFIG` / dead utilities |

---

## 4. Complete Disposition of All 11 `3b1b/videos/custom/` Files

Never import `manim_imports_ext` or `custom.*`. Remember `DieFace`, `Clock`, `Piano`, `Lightbulb`, `Checkmark`, `Exmark`, `SpeechBubble`, and `ThoughtBubble` are **built-in `manimlib`**, NOT `custom/`!

| `custom/` File | Private SVG / Brand? | Clean `manim-cube` Verdict |
|---|---|---|
| `backdrops.py` (`Spotlight`, `VideoWrapper`) | No | Inline `video_frame_box()` ([Playbook 09](09-choreography-staging-and-meta-layer.md)) + `apply_theme()` |
| `opening_quote.py` (`OpeningQuote`) | No | 10-line `styled_tex`/`Text` card on `#000000` |
| `drawings.py` (`PlayingCard`, SVG props) | Partial (suits/props) | Build `PlayingCard` procedurally with Unicode `♠♥♦♣`; skip private SVG props |
| `characters/*` (3 files: `PiCreature`, `TeacherStudentsScene`) | **YES (~40 private SVGs)** | **DO NOT COPY BRAND.** Use `VHighlight`, `FlashAround`, or native `SpeechBubble` |
| `end_screen.py`, `banner.py`, `logo.py` | **YES (3b1b branding)** | **DO NOT COPY.** Study `logo.py`'s `apply_complex_function(np.log)` idiom only |
| `deprecated.py`, `filler.py` | Legacy wrappers | **DO NOT COPY.** Use `FadeIn(..., shift=UP)` directly |
