# Playbook 06: 3D Camera, Surfaces & Clip Planes (`ManimGL 1.7.2 wgpu`)

Every `InteractiveScene` is natively 3D via `self.frame`. Never use retired `ThreeDScene` camera methods (`move_camera`, `set_camera_orientation`, `add_fixed_in_frame_mobjects`). Glide continuously from 2D (`phi=0°`) into 3D perspective (`phi=65–80°`) inside one unbroken shot.

---

## 1. Camera Cinematography (`self.frame.reorient` & Quaternion `Slerp`)

### Verified Signature & Units Trap (`MGL-11`)
```python
self.frame.reorient(
    theta_degrees=None,  # Azimuth around +z (PLAIN DEGREES) — FIRST argument!
    phi_degrees=None,    # Tilt from +z: 0 = top-down 2D, 90 = horizon (PLAIN DEGREES)
    gamma_degrees=None,  # Roll around view axis (PLAIN DEGREES)
    center=None,         # Look-at point (x, y, z)
    height=None,         # Visible vertical height (default FRAME_HEIGHT=8; smaller = zoomed IN)
)
```
- **Never pass `* DEG`, `* DEGREES`, or `PI` into `reorient(...)`:** multiplying by `DEG` collapses a `65°` tilt into `1.1°`! By contrast, `frame.set_theta/phi/gamma` take radians only (only `set_euler_angles(..., units=DEG)` accepts `units`).
- **Slow, calm 3D camera moves:** Use `run_time=2.5–6.0` for orbits and 2D→3D tilts.
- **Ambient orbit:** `frame.clear_updaters(); frame.add_ambient_rotation(angular_speed=4 * DEG)` (radians/sec); ALWAYS call `frame.clear_updaters()` before the next `reorient`!
- **Perspective control:** `frame.set_field_of_view(35 * DEG)` (telephoto `15–25 * DEG` minimizes distortion on mathematical solids; default `45 * DEG`).
- **Logarithmic zoom over wide scales:** Animate `exp_t = ValueTracker(0.0)` linearly with `frame.add_updater(lambda f: f.set_height(FRAME_HEIGHT * np.exp(exp_t.get_value())))` (and when `height < 0.01`, switch to scaling geometry around the focus point as in `_2025/cosmic_distance/part2.py`).
- **Live coordinate probe:** Decorate `construct` with `@camera_probe` (`manim_cube_ext`) and run with `MANIM_CAMERA_PROBE=1`.

### Standalone `slerp_camera_drift` Recipe (2026 Canon Pattern)
Used across `_2026/2025_P6/p6.py`, `_2026/monthly_mindbenders/sphere_intersection.py`, and `_2026/turbo_the_snail/turbo.py` for smooth gimbal-free camera drift (define inline — not built into `manim_cube_ext.py`):

```python
from scipy.spatial.transform import Rotation, Slerp

def slerp_camera_drift(
    scene: InteractiveScene,
    theta_deg: float,
    phi_deg: float,
    gamma_deg: float = 0.0,
    center=None,
    height: float | None = None,
    run_time: float = 3.5,
):
    """Smooth shortest-arc quaternion Slerp camera transition on InteractiveScene."""
    frame = scene.frame
    r0 = frame.get_orientation()
    # CRITICAL: CameraFrame.set_euler_angles() passes eulers[::-1] = [gamma, phi, theta]
    # into Rotation.from_euler(frame.euler_axes, ...) (camera_frame.py:151)!
    r1 = Rotation.from_euler(frame.euler_axes, [gamma_deg, phi_deg, theta_deg], degrees=True)
    slerp = Slerp([0.0, 1.0], Rotation.concatenate([r0, r1]))
    c0 = frame.get_center().copy()
    c1 = c0 if center is None else np.asarray(center, dtype=float)
    h0 = frame.get_height()
    h1 = h0 if height is None else float(height)

    def _update(f, alpha):
        a = smooth(float(np.clip(alpha, 0.0, 1.0)))
        f.set_orientation(slerp(a))
        f.move_to(interpolate(c0, c1, a))
        f.set_height(interpolate(h0, h1, a))

    return UpdateFromAlphaFunc(frame, _update, run_time=run_time)
```

---

## 2. 3D Surfaces, `SurfaceMesh` & Depth-Test Hygiene (`MGL-12`)

```python
axes = ThreeDAxes(x_range=(-3, 3, 1), y_range=(-3, 3, 1), z_range=(-2, 3, 1))
self.camera.light_source.move_to([0, -10, 10])

surface = axes.get_graph(lambda x, y: 0.25 * (x**2 - y**2), resolution=(81, 81))
surface.set_color(BLUE_D, opacity=0.45)
surface.set_shading(0.25, 0.35, 0.3)

mesh = SurfaceMesh(surface, resolution=(21, 21))
mesh.set_stroke(WHITE, width=1.0, opacity=0.22)

# MANDATORY in ManimGL 1.7.2 wgpu for translucent shells + SurfaceMesh:
surface.deactivate_depth_test()
mesh.deactivate_depth_test()
```

### Depth-Test & `z_index` Laws (`#2508` + `b45a0bd0`)
- **Translucent shells + `SurfaceMesh`:** Call `.deactivate_depth_test()` individually on **both** the translucent `Surface`/`Sphere` and its paired `SurfaceMesh` (`MGL-12`) to eliminate wgpu depth-write holes and wireframe z-fighting.
- **Opaque solids & 3D `VectorField`:** Keep `.apply_depth_test()` so rear arrows occlude cleanly behind the solid (`_2026/hairy_ball/spheres.py`). Remember `apply_depth_test()` sets `anti_alias_width = 0` automatically so translucent edges do not punch dark halos into the Z-buffer.
- **Never apply `depth_test` to a 2D backdrop:** A `FullScreenRectangle` with `depth_test=True` writes `z = 0` and slices away the back half (`z < 0`) of your 3D scene!
- **HUD pinning (`MGL-13`):** Any screen-anchored title, equation, or legend in a 3D scene MUST call `make_header(...)` or `.fix_in_frame().set_z_index(10)` (and stay `depth_test=False` because `depth_test` beats `z_index`).
- **3D billboards & tangent planes:** Use `face_camera(label, self.frame)` (`manim_cube_ext`) for 3D labels, and `z_to_vector(normal)` to orient flat patches onto a sphere surface.
- **Uniform sphere sampling:** Always use `fibonacci_sphere(N)` (`manim_cube_ext`) rather than `(theta, phi)` grids to avoid north/south pole arrow clumping.

---

## 3. Multi-Plane Clipping (`#2437`) & 3D Meshes

- **Up to 4 simultaneous hardware clip planes** (`clip_test.wgsl`, keeps fragments where `dot(p, vect) + threshold >= 0`; remember `OUT = (0, 0, 1)` is `+Z`, `UP = (0, 1, 0)` is `+Y`!):
  ```python
  surface.set_clip_plane(OUT, 0.0)                      # Keep z >= 0
  self.play(surface.animate.set_clip_plane(OUT, -1.2))  # Slice upward to z >= +1.2
  ```
- **X-ray dual cutaway (`_2025/cosmic_distance/planets.py`):** Pair an opaque outer shell clipped by `set_clip_plane(OUT, v)` with a translucent wireframe shell clipped oppositely by `set_clip_plane(IN, -v)`.
- **Box viewport mask (`_2026/print_gallery/exponential.py:210`):** `box = ScreenRectangle().set_height(4.5).set_stroke(RED_B, 3); surface.always.clip_to_box(box)`.
- **3D `.obj` models (`_2026/hairy_ball/model3d.py`):** Load arbitrary triangle meshes via `TexturedGeometry` / `ThreeDModel` (`manimlib/mobject/types/surface.py:504-561`, backed by `trimesh`).
- **Geometric shadows without shadow maps (`_2021/shadows.py`):** Clone the 3D solid, project vertices onto `z = 0` in an updater, flip inverted normals (`if sm.get_unit_normal()[2] < 0: sm.reverse_points()`), and compute exact area via `0.5 * sum(get_norm(sm.get_area_vector()) ...)`.
