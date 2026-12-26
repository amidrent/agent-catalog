# ManimGL API Evolution (2020 → 2026) & Porting `3b1b/videos` Without `custom/`

`3b1b/manim` underwent two complete rendering architecture transitions between 2020 and 2026: **Cairo CPU (v0.1.x)** → **ModernGL OpenGL/GLSL (v1.0–v1.7.2 GL)** → **`wgpu` WebGPU/WGSL (ManimGL 1.7.2 `wgpu` on `cloud-worker`)**. Code copied blindly from pre-2021 tutorials, ManimCE docs, or unported `3b1b/videos` commits will fail or silently mis-render.

---

## 1. Three-Era Engine Evolution Table

| Subsystem | Era 1: Pre-2020 Cairo (`v0.1.x`) | Era 2: 2021–2024 ModernGL (`v1.0–1.7.2` GL) | Era 3: 2025–2026 `wgpu` (`manim-cube` 1.7.2 `wgpu`) |
|---|---|---|---|
| **Renderer Backend** | PyCairo CPU rasterizer (`v0.1.11`, May 2020) | ModernGL + OpenGL + `pyglet` (`v1.0.0`, Feb 2021; `unify-vbo` PR `#2163`, Sep 2024) | `wgpu` (`0.33.0`) + Lavapipe Vulkan headless (`wgpu-port` PRs `#2484`, `#2486`, `#2487`, Aug 2026) |
| **Shader Language** | None (CPU) | GLSL folders (`vert.glsl`, `geom.glsl`, `frag.glsl`) + `ShaderWrapper` | **Pure WGSL (`*.wgsl`, 22 built-in files, 0 `.glsl`)**, `Material` + bind groups (`FRAME_GROUP=0`, `MOBJECT_GROUP=1`, `RESOURCE_GROUP=2`) |
| **Custom Shader Mobject** | N/A | `shader_folder = "..."` + `set_uniform(...)` | `shader_file = "...wgsl"`, `data_dtype`, `verts_per_record`, `uniform_dtype = uniform_block_dtype(*COMMON_UNIFORMS, ...)`, `#INSERT *.wgsl` |
| **Inline Shader Patching** | N/A | `mob.replace_shader_code(old_glsl, new_glsl)` | `mob.replace_shader_code(old_wgsl, new_wgsl)` (mutates `mob.shader_code_replacements` with new dict; `set_shader_code_replacement` does **not** exist) |
| **Scene Base Class** | `Scene`, `ThreeDScene`, `GraphScene` | `InteractiveScene` introduced (Apr 2022, `c3afc84bf`); `InteractiveSceneEmbed` (PR `#2267`, Dec 2024) | **`InteractiveScene` standard everywhere** (unified 2D/3D `self.frame`, interactive embed/selection, z-axis grab PR `#2379`; `remove_all_except` PR `#2346` & `set_floor_plane` live on `Scene` and are inherited) |
| **Background Color** | `CONFIG = {"camera_config": {"background_color": ...}}` | `camera.background_color` or `FullScreenRectangle` | **`apply_theme(self)`** (`FullScreenRectangle` / vertical gradient at `z_index=-1000`, `fix_in_frame()`); mutating `self.camera.background_color` inside `construct()` is a no-op |
| **Camera Motion** | `self.move_camera(phi=..., theta=...)` (radians) | `self.frame.animate.reorient(theta, phi, gamma, center, height)` (**degrees**, height) | Same `reorient(...)` API; `frame.set_theta/phi/gamma` take **radians only** (only `frame.set_euler_angles(..., units=DEG)` accepts `units`) |
| **Z-Index Layering** | Painter's order only | Manual `self.bring_to_front` / partial sorting | **Renderer-level `set_z_index(int)`** (`#2508`, Aug 2026) handled natively in `wgpu` pass sorting |
| **Translucent 3D Surfaces** | Approximate | `surface.always_sort_to_camera(self.camera)` updater | Automatic depth ordering (`b45a0bd0`); `always_sort_to_camera` is a compat alias for `set_sort_to_camera()`; call **`.deactivate_depth_test()`** on translucent shells + `SurfaceMesh` to prevent depth-buffer holes |
| **Clip Planes** | None | Single `set_clip_plane(vect, threshold)` | **4 simultaneous clip planes** (`#2437`, Mar 2026) via `set_clip_planes(...)` and `mob.clip_to_box(box)` (`clip_test.wgsl`, fragment discard `#42d13d23`) |
| **GPU Buffer Dirty Flags** | N/A | Manual `refresh_shader_data` | `StructuredArray` write counting (`82e37b04`); wrap slice edits in `with mob.data.being_written():` or call `mob.data.note_change()` |
| **TeX Primitives** | `TexMobject`, `TextMobject` | `Tex(..., t2c=...)`, `TexText(...)`, `make_number_changeable` | Same `Tex` / `TexText` (`use_labelled_svg=True`), `dvisvgm` failure handling (`#2503`); `MathTex` never existed in ManimGL |
| **Textured & Media Mobjects** | `ImageMobject` | `TexturedSurface(uv_surface, img_file)` | `TexturedSurface.set_image_coords_by_uv_func(uv_func)` (`2c7209b1`), `VideoMobject` & `Sprite` (`#2521`, Sep 2026) |
| **Timing & Stagger** | `LaggedStart`, `Succession` | `time_span=(t0, t1)` via `.set_anim_args` or kwarg | Direct `time_span=(t0, t1)` kwarg + fixed `LaggedStart` `time_spans` (`#2511`, Aug 2026) |

---

## 2. Empirical Idiom Shift in `3b1b/videos` (`_2020` → `_2026`)

Measured across 5 sampled milestone years (`_2020`, `_2022`, `_2024`, `_2025`, `_2026` = 140 files out of 178 total `.py` files across `_2020.._2026`) in `3b1b/videos`:

| Idiom | `_2020` (22 files) | `_2022` (21 files) | `_2024` (24 files) | `_2025` (26 files) | `_2026` (47 files) | Engineering Takeaway |
|---|---:|---:|---:|---:|---:|---|
| `InteractiveScene` | 1 | 162 | 275 | 386 | 319 | Universal scene base class |
| `ThreeDScene` | 22 | 0 | 0 | 0 | 1 | Legacy pre-2021 class; replace with `InteractiveScene` |
| `frame[.animate].reorient` | 1 | 13 | 380 | 248 | 208 | Dominant 2D+3D camera API (`836` uses in 2024–2026) |
| `time_span=` | 0 | 27 | 185 | 238 | 205 | Preferred concurrent beat scheduling (`628` uses) |
| `set_z_index` | 0 | 0 | 22 | 70 | 170 | Rapid adoption with `wgpu` renderer z-sorting |
| `TransformFromCopy` | 115 | 92 | 205 | 312 | 228 | #1 morph primitive (`745` uses in 2024–2026) |
| `TransformMatchingTex` | 0 | 11 | 2 | 73 | 36 | Algebraic equation rewrites |
| `FadeTransform` | 0 | 90 | 100 | 115 | 29 | Cross-fade when glyph/mesh topology differs |
| `suspend_mobject_updating` | 3 | 0 | 59 | 39 | 71 | Essential guard for animating updater-driven mobjects |
| `set_clip_plane` | 0 | 0 | 13 | 26 | 25 | Cross-sections and box-clipped zooms (`clip_to_box`) |
| `t2c=` | 9 | 21 | 43 | 342 | 88 | Semantic symbol-to-color binding |

---

## 3. Porting `3b1b/videos` Scenes to `manim-cube` (Stripping `custom/`)

Ninety files in `_2024.._2026` begin with `from manim_imports_ext import *`, which imports Grant's private `custom/` package (Pi Creatures, Dropbox backdrops, end screens, deprecated helpers). Strip those cleanly when adapting any `3b1b/videos` pattern for `manim-cube`:

| Private `3b1b/videos` Construct | Clean `manim-cube` Replacement (`ManimGL 1.7.2 wgpu`) |
|---|---|
| `from manim_imports_ext import *` | `from manim_cube_ext import *` (re-exports `manimlib` + themes, `styled_tex`, `glow_dot`, `make_header`, `fibonacci_sphere`, `z_to_color`, `face_camera`, `camera_probe`) |
| `from manimlib.mobject.svg.old_tex_mobject import *` (`TexMobject`, `TextMobject`) | Native `Tex(R"...", t2c={...})` / `styled_tex(...)` and `TexText(R"...")` |
| `TeacherStudentsScene`, `PiCreatureScene`, `Randolph()`, `Mortimer()`, `Blink(randy)` | `InteractiveScene` with clean geometric focus; replace character reactions with purposeful `FlashAround`, `VHighlight`, or subtle camera framing |
| `FullScreenFadeRectangle` / `Spotlight` / `custom.backdrops` | `apply_theme(self, name="3b1b", gradient=True)` or `FullScreenRectangle(fill_color=BLACK, fill_opacity=0.85, stroke_width=0).fix_in_frame()` |
| Hardcoded local Dropbox paths (`<dropbox>/videos/2024/...`) | Pure procedural geometry (`Surface`, `Square3D`, `VectorField`) or local workspace paths passed explicitly; never reference Dropbox or network URLs |
| `from _2024.transformers.helpers import WeightMatrix, ContextAnimation` | Inline the minimal pure-`manimlib` helper class directly into your scene file (no cross-repo imports) |
| Legacy GLSL `shader_folder = "..."` | Write a `.wgsl` file following `manimlib/shaders/mandelbrot_fractal.wgsl` or `_2024/holograms/diffraction.wgsl` (`shader_file`, `uniform_block_dtype`, `#INSERT *.wgsl`) |
| `surface.always_sort_to_camera(self.camera)` | `surface.set_sort_to_camera()` (or `.deactivate_depth_test()` for translucent shells paired with `SurfaceMesh`) |

---

## 4. Subtle Verified Gotchas in ManimGL 1.7.2 (`wgpu`)

1. **`StreamLines` vs `VectorField` callback shape & `AnimatedStreamLines` 1.7.2 bug:** `VectorField.func` receives a vectorized `(N, d)` `ndarray` (`d = 2` on 2D `Axes`/`NumberPlane`, `d = 3` on `ThreeDAxes`) and must return `(N, d)`. By contrast, `StreamLines.draw_lines()` calls `scipy.integrate.solve_ivp` on a **single 1D point `coords` of shape `(d,)`** (and `init_style` passes a single point `cs.p2c(point)` at `vector_field.py:427`), despite its type hint saying `Callable[[VectArray], VectArray]`. Write `StreamLines` callbacks to accept 1D points (or use NumPy operations like `np.cross(p, OUT)` that work on both `(3,)` and `(N, 3)`). Furthermore, in installed 1.7.2 `wgpu`, `Scene.update_mobjects()` passes `frame_rate=...` into `AnimatedStreamLines.update(self, dt=0)` (`vector_field.py:472`), causing `TypeError` unless subclassed with `def update(self, dt=0, **kwargs): super().update(dt)`.
2. **`VMobject.set_backstroke` does not exist on `Group`:** `set_backstroke` is defined on `VMobject` (and `VGroup`), **not** `Mobject` or `Group`. Call `.set_backstroke(backstroke_color(), 4)` on each `Tex`/`Text`/`VGroup` individually rather than on a mixed `Group` containing `TrueDot`/`GlowDot`/`ImageMobject`.
3. **`TrueDot(point, radius=...)`:** The first positional argument is `center` (`point`), **not** `radius`. Calling `TrueDot(0.08)` creates a dot at `[0.08, 0.08, 0.08]` or errors on point shape. Always pass `TrueDot(pt, radius=0.055)` or `glow_dot(pt, color=YELLOW)`.
4. **`Tex` norm macros & raw strings:** Always write `R"..."` or `r"..."` for LaTeX strings; plain `"..."` corrupts `\frac`, `\theta`, `\alpha`, `\beta`, `\nu`, `\rho` into Python control escapes. Prefer `\lVert` / `\rVert` over `\|` and `\minus` for compact unary minus (`e^{\minus st}`) in the worker TeX template.
5. **Custom shader clock vs `.animate`:** Animating a custom shader `Mobject` (e.g., `wave.animate.set_opacity(0.5)`) interpolates a snapshot of `uniforms` taken when `.animate` started, which freezes any updater-incremented `time` uniform unless `interpolate()` saves and restores `self.uniforms["time"]` (`_2024/holograms/diffraction.py:164-185`). Custom shader `Mobject`s whose `data_dtype` omits `rgba` must also override `set_color` and `set_opacity` via `self.set_uniform(...)` (`diffraction.py:92-119`), or `Mobject.init_colors()` fails with `ValueError: no field of name rgba`.
