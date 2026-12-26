# Playbook: 3D Camera, Surfaces, Conformal Maps & WGSL Shaders (`ManimGL 1.7.2 wgpu`)

Every `InteractiveScene` is natively 3D through `self.frame`. You never need `ThreeDScene`, and you can glide smoothly from flat 2D geometry (`phi=0°`) into 3D perspective (`phi=65–80°`) inside one continuous shot.

---

## 1. Camera Cinematography (`self.frame.reorient`)

### Verified Signature & Units Trap
```python
self.frame.reorient(
    theta_degrees=None,  # Azimuth around +z (DEGREES) — FIRST argument!
    phi_degrees=None,    # Tilt from +z: 0 = top-down 2D, 90 = horizon (DEGREES)
    gamma_degrees=None,  # Camera roll around view axis (DEGREES)
    center=None,         # Look-at point (x, y, z)
    height=None,         # Visible vertical height (default FRAME_HEIGHT=8; smaller = zoomed IN)
)
```
- **Degrees vs Radians trap:** `reorient(...)` takes **DEGREES** (`reorient(-28, 70, 0, ORIGIN, 7.5)`). Never multiply by `DEG` or `DEGREES` inside `reorient`! By contrast, `frame.set_theta/phi/gamma` take **radians only** (no `units` parameter; only `frame.set_euler_angles(..., units=DEG)` supports `units`).
- **Pass `None`** for any parameter you want to leave unchanged; reset smoothly with `frame.animate.to_default_state()`.
- **Slow, calm camera pace:** Use `run_time=2.5–6.0` for 3D camera reorientations so depth parallax reads effortlessly.
- **Ambient orbit:**
  ```python
  frame.clear_updaters()
  frame.add_ambient_rotation(angular_speed=4 * DEG)  # radians/sec (4 deg/sec)
  self.wait(4)
  frame.clear_updaters()                             # ALWAYS clear before the next reorient!
  ```
- **Perspective control:** `frame.set_field_of_view(35 * DEG)` (telephoto `15–25*DEG` minimizes distortion on mathematical solids; default `45*DEG`).
- **Logarithmic zoom over wide scales** (`_2026/print_gallery/exponential.py:110`, `_2026/pi_in_the_mandelbrot/mandelbrot.py:24`): Linearly interpolating `height` across large zoom factors feels sluggish then frantic. Always animate an exponent tracker linearly instead:
  ```python
  exp_tracker = ValueTracker(0.0)
  frame.add_updater(lambda m: m.set_height(FRAME_HEIGHT * np.exp(exp_tracker.get_value())))
  self.play(exp_tracker.animate.set_value(-4.5), rate_func=linear, run_time=6)
  ```
- **Coordinate calibration during authoring:** Decorate `construct` with `@camera_probe` (from `manim_cube_ext`) and run with `MANIM_CAMERA_PROBE=1` to overlay exact `theta/phi/gamma/center/height` in the top-left corner.

---

## 2. 3D Surfaces, Wireframes, and Transparency Hygiene (`wgpu`)

### Standard 3D Surface + Mesh Recipe
```python
axes = ThreeDAxes(x_range=(-3, 3, 1), y_range=(-3, 3, 1), z_range=(-2, 3, 1))
self.camera.light_source.move_to([0, -10, 10])

surface = axes.get_graph(lambda x, y: 0.25 * (x**2 - y**2), resolution=(81, 81))
surface.set_color(BLUE_D, opacity=0.45)
surface.set_shading(0.25, 0.35, 0.3)

mesh = SurfaceMesh(surface, resolution=(21, 21))
mesh.set_stroke(WHITE, width=1.0, opacity=0.22)

# CRITICAL in ManimGL 1.7.2 wgpu for translucent shells/spheres/bowls:
surface.deactivate_depth_test()
mesh.deactivate_depth_test()
```

### Why `.deactivate_depth_test()` Matters on Translucent Shells
Even though `wgpu` sorts translucent surface triangles back-to-front (`set_sort_to_camera`, commit `b45a0bd0`), depth-buffer writes from front walls or co-planar `SurfaceMesh` lines can punch black dropouts through back walls or cause harsh z-fighting during orbits.
- **Translucent bowls / spheres / Möbius bands + `SurfaceMesh`:** Call `.deactivate_depth_test()` on **both** the translucent `Surface` and its `SurfaceMesh` (and put opaque foreground vectors/dots at higher `z_index` or `apply_depth_test()`).
- **Opaque solid surfaces + 3D `VectorField`:** Keep default depth test (`apply_depth_test()`) on opaque solids and `VectorField` arrows (`_2026/hairy_ball/spheres.py:135`) so rear arrows occlude cleanly behind the sphere!
- **Phase / domain coloring on surfaces:** `surface.color_by_uv_function(lambda u, v: z_to_color(f(complex(u, v))))` (using `z_to_color` from `manim_cube_ext`).
- **Tangent planes & 3D labels:** Orient flat shapes onto a sphere normal with `z_to_vector(normal)` (`_2026/hairy_ball/spheres.py:239`) or orient 3D text toward the camera with `face_camera(label, self.frame)` (`manim_cube_ext.py:179`). Pin screen-space HUD titles with `.fix_in_frame().set_z_index(10)`.

---

## 3. Clip Planes, Box Clipping & Conformal `TexturedSurface`

### Clip Planes (Up to 4 Simultaneous Planes in 1.7.2 `wgpu`)
- **Single cross-section plane** (keeps fragments where `dot(p, vect) + threshold >= 0`; remember `OUT = (0, 0, 1)` is `+Z`, while `UP = (0, 1, 0)` is `+Y`!):
  ```python
  surface.set_clip_plane(OUT, 0.0)                      # Keep z >= 0 (upper hemisphere)
  self.play(surface.animate.set_clip_plane(OUT, -1.5))  # Slice upward to keep z >= +1.5
  ```
- **Rectangular viewport mask** (`_2026/print_gallery/exponential.py:210`):
  ```python
  box = ScreenRectangle().set_height(4.5).set_stroke(RED_B, 3)
  surface.always.clip_to_box(box)  # Sets clip_plane0..3 to box edges
  ```

### Conformal Maps & `TexturedSurface` (`_2026/print_gallery/exponential.py:19-66`)
```python
grid = TexturedSurface(Square3D(resolution=(51, 101)), image_path)
grid.set_shading(0, 0, 0)         # Flat unlit colors for crisp artwork
grid.deactivate_depth_test()
# Optional UV sub-crop (v goes 1 -> 0 top-to-bottom):
grid.set_image_coords_by_uv_func(lambda u, v: (u_min + delta_u * u, v))
# Warp conformally in the complex plane:
grid.apply_complex_function(np.exp)
```
For procedural conformal demos without external image assets, warp a fine `ComplexPlane` (which implements `.prepare_for_nonlinear_transform()`), or subdivide each cell of a `Square().get_grid(12, 12, buff=0)` via `for sq in grid: sq.insert_n_curves(25)` before calling `grid.apply_complex_function(func)` (`VGroup` does not implement `prepare_for_nonlinear_transform()`).

---

## 4. Custom Shaders in ManimGL 1.7.2 (`wgpu` / WGSL)

ManimGL 1.7.2 `wgpu` compiles **WGSL (`*.wgsl`)**, not GLSL (`0` `.glsl` shaders remain in `manimlib`).

### Architecture of a Custom WGSL `Mobject` (Verified on 1.7.2 `wgpu`)
When a custom shader `Mobject` omits `rgba` from `data_dtype`, you **must** override `set_color` and `set_opacity` to write uniforms (otherwise `Mobject.init_colors()` raises `ValueError: no field of name rgba`, see `_2024/holograms/diffraction.py:92-119`):

```python
from pathlib import Path
import numpy as np
from manim_cube_ext import *

class WaveFieldQuad(Mobject):
    shader_file: str = str(Path(__file__).with_suffix(".wgsl"))
    data_dtype: np.dtype = np.dtype([("point", np.float32, (3,))])
    verts_per_record: int = 6
    uniform_dtype: np.dtype = uniform_block_dtype(
        *COMMON_UNIFORMS,
        ("color", 3),
        ("opacity", 1),
        ("time", 1),
        ("wave_number", 1),
    )

    def init_data(self) -> None:
        super().init_data(length=4)
        self.data["point"] = [UL, DL, UR, DR]

    def set_color(self, color=None, opacity=None, recurse=False):
        if color is not None:
            self.set_uniform(color=color_to_rgb(color))
        if opacity is not None:
            self.set_uniform(opacity=opacity)
        return self

    def set_opacity(self, opacity: float, recurse=False):
        self.set_uniform(opacity=opacity)
        return self

    def interpolate(self, m1, m2, alpha, path_func=straight_path):
        # Preserve updater-driven clock so .animate calls do not freeze time!
        t = self.uniforms["time"]
        super().interpolate(m1, m2, alpha, path_func)
        self.set_uniform(time=t)
        return self
```

Companion `.wgsl` boilerplate:
```wgsl
#INSERT mobject_uniforms.wgsl
#INSERT frame_uniforms.wgsl
#INSERT read_data.wgsl
#INSERT project_point.wgsl
#INSERT quad_corners.wgsl
#INSERT clip_test.wgsl

@vertex
fn vs_main(@builtin(vertex_index) index: u32) -> VertexOutput { ... }

@fragment
fn fs_main(in: VertexOutput) -> @location(0) vec4f {
    clip_test(in.clip_distances);
    // Access uniform fields via mob.time, mob.color, mob.opacity
    ...
}
```

### Quick Shader Rules
- **Built-in GPU fractals:** `MandelbrotFractal(plane, n_steps=300)` and `JuliaFractal(plane, parameter=...)` work out of the box via `shaders/mandelbrot_fractal.wgsl` and `newton_fractal.wgsl`.
- **Minor shader tweaks:** Use `mob.replace_shader_code(old_wgsl_regex, new_wgsl)` — valid in 1.7.2 (`mobject.py`) and targets **WGSL** syntax, never GLSL (`vec4f`, `f32`, `mob.*` instead of `vec4`, `float`, `uniform`).
- **Uniform array alignment:** In WGSL uniform blocks, array elements align to 4 floats (`vec4f`); pack 3D points as `(N, 4)` arrays (`sources[:len(pts), :3] = pts`, see `diffraction.py:139`).
