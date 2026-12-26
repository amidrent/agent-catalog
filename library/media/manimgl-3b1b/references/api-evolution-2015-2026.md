# ManimGL API Evolution (2015 → 2026): Cairo → ModernGL → `wgpu` 1.7.2 Internals

Full 12-year architectural history verified via Python AST across **443 / 443 `.py` files** in `3b1b/videos` (`251` classic files in `_2015.._2020 + once_useful_constructs`, `4,498` `Scene` classes; `192` modern files in `_2021.._2026 + custom + outside_videos`, `2,883` `Scene` classes; **`7,381` total `Scene` classes**) and inspected directly against the live `manim-cube` runtime (`manimgl==1.7.2`, `wgpu==0.33.0`, exact 127/127 file match with `3b1b/manim` HEAD `fafa083a`).

---

## 1. Three-Era Engine Chronology (`2015 → 2020 → 2021 → 2026`)

| Subsystem | Era 1: Cairo CPU (`2015–2020`, `v0.1.x`) | Era 2: ModernGL OpenGL (`2021–2025`, `v1.0–1.7.1`) | Era 3: `wgpu` WebGPU/WGSL (`2026`, `manim-cube` `1.7.2`) |
|---|---|---|---|
| **Renderer** | PyCairo CPU rasterizer (`v0.1.11`, May 2020) | ModernGL + OpenGL 3.3 + `pyglet` (`#2163` unify-VBO, Sep 2024) | `wgpu` `0.33.0` + Lavapipe Vulkan headless (`#2484`, `#2486`, `#2487`; OpenGL deleted in `884374a0`) |
| **Shaders** | None (CPU) | `ShaderWrapper`/`VShaderWrapper` + GLSL `shader_folder` (`vert/geom/frag.glsl`) | **Pure WGSL (`*.wgsl`, 22 built-in, 0 `.glsl`)**, `Material` + `Renderer` + `Drawing`/`VDrawing`/`SurfaceDrawing` |
| **Scene Base & Config** | `Scene`, `ThreeDScene`, `GraphScene`, `LinearTransformationScene`, `CONFIG = {}` (`1,837` classes) | `InteractiveScene` (`c3afc84b`), `InteractiveSceneEmbed` (`#2267`), `checkpoint_paste()` | **`InteractiveScene`** universal (`1,142` uses in `2022–2026`); `CONFIG` & `digest_config` completely removed |
| **Camera API** | `move_camera` (`83`), `set_camera_orientation` (`42`), `begin_ambient_camera_rotation` (`52`), `add_fixed_in_frame_mobjects` (`42`) — radians, `phi` first | `self.frame.reorient(theta, phi, gamma, center, height)` (**degrees, `theta` first!**) + `mob.fix_in_frame()` | Same `reorient()` (`1,132` calls in `2021–2026`); `Slerp` quaternion drift (`2026`); animatable `is_fixed_in_frame` in `project_point.wgsl` |
| **TeX & Text** | `OldTex` (`4,337`), `OldTexText` (`4,073`), unprefixed escapes (`4,077`) | `Tex(R"...", t2c=...)`, `TexText`, `Text` (Pango), `make_number_changeable` | Same + `dvisvgm` error handling (`#2503`); `set_backstroke` (`338` uses in `2021–2026`) replaces `add_background_rectangle` (`637` in `2015–2020`) |
| **Z-Index & Depth** | Painter's order only | `Scene.add()` sorting + `always_sort_to_camera` | **Renderer-level `set_z_index(int)`** (`#2508`, stable sort in `Renderer.resolve()`); auto triangle sorting for translucent `Surface` (`b45a0bd0`); `.deactivate_depth_test()` for translucent shells + `SurfaceMesh` |
| **Clipping & Media** | None / `ImageMobject` | Single `set_clip_plane` | **4 clip planes** (`#2437`, `clip_to_box`, fragment discard in `clip_test.wgsl`); `TexturedSurface.set_image_coords_by_uv_func` (`2c7209b1`); `TexturedGeometry`/`ThreeDModel`; `MandelbrotFractal`/`NewtonFractal` in core (`73b9b0ee`); **`VideoMobject` & `Sprite`** (`#2521`) |
| **Background** | `CONFIG = {"camera_config": ...}` | `camera.background_color` or `FullScreenRectangle` | **`apply_theme(self, gradient=True)`** (`z_index=-1000`, `fix_in_frame()`); mutating `camera.background_color` in `construct()` is a silent no-op |

---

## 2. AST Census & `manim-cube` Compatibility Across All 443 Files

### Classic Era (`2015–2020`: `251` `.py` files = `233` in `_2015.._2020` + `18` in `once_useful_constructs/`)
- **AST-clean / syntax fallback:** `249 / 2` (`_2015/inventing_math.py:1020`, `_2015/ka_playgrounds/fluid_flow.py:164`).
- **Top breaking counts:** `OldTex` (`4,337`), `OldTexText` (`4,073`), unprefixed LaTeX escapes (`4,077`), `CONFIG = {}` (`1,837` classes in `172/251` files), `ApplyMethod` (`829`), `add_background_rectangle` (`637`), `FadeInFromDown/Large` (`452`), `ShimmerIn/DelayByOrder` (`198`), `LinearTransformationScene` (`100`), `GraphScene` (`79`), `ThreeDScene.move_camera` (`83`), `MovingCameraScene/ZoomedScene` (`55`).
- **Kept in 1.7.2 (do NOT rewrite to ManimCE!):** `ShowCreation` (`2,789` calls — **STILL CANONICAL**, `Create` does NOT exist!), `LaggedStartMap` (`1,330`), `.c2p`/`.coords_to_point` (`832`), `SampleSpace` (`manimlib/mobject/probability.py`).

### Modern Era (`2021–2026`: `192` `.py` files = `156` in `_2021.._2026` + `11` in `custom/` + `25` in `outside_videos/`)
- **`96 / 192` (`50.0%`):** `native_wgpu_ready` (runs on `manim-cube 1.7.2` with no shader/CONFIG rewrite).
- **`74 / 192` (`38.5%`):** `needs_custom_lib_shim` (modern API, but imports private `custom/` symbols; note `DieFace`, `Clock`, `Piano`, `Lightbulb`, `Checkmark`, `Exmark`, `SpeechBubble`, `ThoughtBubble` are **built-in `manimlib`**, NOT `custom/`!).
- **`21 / 192` (`10.9%`):** `requires_wgpu_or_api_port` (`20` files with `CONFIG = {}`, `2` with GLSL `shader_folder` in `_2021`, `1` with `shader_wrapper.texture_names_to_ids` at `_2024/transformers/ml_basics.py:325`).
- **`1 / 192` (`0.5%`):** source syntax error (`_2023/optics_puzzles/slowing_waves_insert_embed.py:676`).

For the full **50+ Cairo → `wgpu` lookup table**, 11 deep-dive Before→After recipes, and 18/18 `once_useful_constructs/` + 11/11 `custom/` dispositions, load [Playbook 10: Cairo → wgpu Migration](playbooks/10-cairo-to-wgpu-migration.md).

---

## 3. `wgpu` 1.7.2 Pipeline Internals (`manimlib/renderer/*`)

1. **Zero Vertex Buffers + `SharedBuffer` Arenas:** `Material` is cached per Mobject class; geometry is vertex-pulled from `@group(2) @binding(0) var<storage, read> data: array<f32>` using auto-generated `DATA_STRIDE` and `DATA_OFFSET_<field>`.
2. **Run-Merging & GPU Render Bundles:** `Renderer.draw()` runs two passes: (a) flushes dirty buffers tracked by `StructuredArray` write counters (`with mob.data.being_written():` / `mob.data.note_change()`); (b) merges contiguous same-material runs (`draw_together=True`) into single draw calls and caches `GPURenderBundle`s after `FRAMES_BEFORE_BUNDLING = 2` frames. Frame readback uses `FrameStream(camera, sink, behind=1)` asynchronously.
3. **Standard `BindGroup` & `#INSERT` Contract:**
   - `@group(0) @binding(0)` — `#INSERT frame_uniforms.wgsl` (`view`, `frame_rescale_factors`, `frame_scale`, `camera_position`, `pixel_size`, `light_position`).
   - `@group(1) @binding(0)` — `#INSERT mobject_uniforms.wgsl` (auto-emitted std140 block from `uniform_block_dtype(*COMMON_UNIFORMS, ...)` — array elements MUST have width `4` (`vec4f`)!).
   - `@group(2)` — `#INSERT read_data.wgsl` + `// TEXTURES` (`texture_2d` / `texture_2d_array` + `image_sampler`).
   - `replace_shader_code(old_wgsl, new_wgsl, code_target="fill"|"stroke")` targets **WGSL** (pass `code_target` on `VMobject` so fill and stroke pipelines compile cleanly).
4. **`VideoMobject` & `Sprite` (`#2521`, `video.wgsl`):**
   - Short clips (`preload=True`) load into a single shared GPU `texture_2d_array` where frame change updates one scalar uniform `mob.frame`; long videos (`preload=False`) stream frame-by-frame.
   - `Sprite(VideoMobject)` sets `texture_filter="nearest"` for razor-sharp pixel art (`_2026/turbo_the_snail/turbo.py`).
   - **Closure trap (`turbo.py:117`):** bind `self.time_tracker.add_updater(lambda _: self.set_time(self.time_tracker.get_value()))` — closing over the lambda parameter `t` causes `.animate` copy oscillation!

---

## 4. Eight Verified Runtime Traps in `manimlib 1.7.2 (wgpu)`

1. **Bare method-tuple `self.play(mob.shift, RIGHT)` raises `TypeError` (`animation.py:237`):** Always use `mob.animate.shift(RIGHT)` (or explicit `ApplyMethod`).
2. **`AnimatedStreamLines.update(self, dt=0)` crashes on `frame_rate` kwarg (`scene.py:272` → `vector_field.py:472`):** Always subclass `SafeAnimatedStreamLines(AnimatedStreamLines)` overriding `def update(self, dt=0, **kwargs): super().update(dt)`. Also note `VectorField` callbacks receive `(N, d)` batch arrays while `StreamLines` passes single `(d,)` 1D points!
3. **Custom WGSL `Mobject` omitting `rgba` crashes in `Mobject.init_colors()`:** Override `set_color` and `set_opacity` via `self.set_uniform(...)`, and preserve `self.uniforms["time"]` inside `interpolate()` so `.animate` never freezes shader clocks.
4. **`Surface`/`Sphere` is a single GPU triangle mesh (zero `submobjects`, `uv_func` not `func`):** Call `.deactivate_depth_test()` on both translucent `Surface` and paired `SurfaceMesh`; never call `apply_depth_test()` on 2D backdrop plates (`z = 0` clips `z < 0` 3D geometry!). Note `apply_depth_test()` zeroes `anti_alias_width` to avoid dark halo depth writes.
5. **`z_index` vs `depth_test` (`#2508`):** `Renderer.resolve()` sorts by `z_index` across the full mobject family, **but `depth_test=True` overrides `z_index` via the Z-buffer**. Keep 2D HUDs and `Tex` with backstroke at `depth_test=False` + `.fix_in_frame().set_z_index(10)`.
6. **`Arrow` is a filled polygon (`thickness=3.0`, `stroke_width=0.0`):** Setting `stroke_width=6` outlines the arrow shaft instead of thickening it.
7. **Base `Mobject.fade(0.5)` returns `None` (`mobject.py:1439`):** Although `VMobject.fade()` returns `self`, base `Mobject.fade()` returns `None`; prefer `.set_opacity(0.5).shift(UP)` universally when chaining.
8. **`set_stroke(..., background=True)` → `behind=True`; `axes.get_parametric_curve(fn)` applies `axes.c2p` internally; `Tex(..., color=...)` leaves fills white without `.set_fill(...)` or `t2c`; `LaggedStart` generator expressions need `group_type=Group` (or a materialized list); `set_backstroke` exists only on `VMobject`/`VGroup` (never `Group`).**
