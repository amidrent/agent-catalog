# Playbook: Dynamic Systems, Updaters & Vector Fields (`ManimGL 1.7.2 wgpu`)

Across `_2026/`, Grant uses `552` updater bindings (`455` `add_updater`, `67` `always_redraw`, `30` `f_always`). Mastering updaters turns static diagrams into responsive mathematical instruments where changing one parameter updates curves, tangents, vectors, and algebraic readouts in lockstep.

---

## 1. Choosing the Right State Tracker

| Tracker | Use Case | Pattern |
|---|---|---|
| `ValueTracker(x0)` | 1D real parameter (time, step size, angle, log-zoom exponent) | `get_x = x_tracker.get_value`; animate with `x_tracker.animate.set_value(x1)` |
| `ValueTracker([u0, v0])` | Vector/tuple state (`uv_tracker` in `_2024/inscribed_rect/loops.py:437`, 4D `StateTracker` in `_2025/colliding_blocks_v2/blocks.py:7`) | Supports `set_value(arr)` and `increment_value(delta)` on NumPy arrays |
| `ComplexValueTracker(s0)` | Complex parameter $s = \sigma + i\omega$ (`_2025/laplace/integration.py:591`, `_2025/zeta/play.py:66`) | Directly drives `plane.n2p(s_tracker.get_value())` and `np.exp(-get_s() * t)` |
| `Point(pos)` | Spatial anchor in 3D space (`v_tracker = Point(radius * OUT)` in `_2026/hairy_ball/spheres.py:235`, `frame_center = Point()` in `_2026/pi_in_the_mandelbrot/mandelbrot.py:21`) | Animates cleanly with `.animate.move_to(...)`, `.animate.shift(...)`, or `MoveAlongPath` |

### Analytical State Beats Fragile Stepping
Whenever a physical or mathematical system has a closed-form or unfolded solution (like billiard reflections in `_2025/colliding_blocks_v2/blocks.py:7-78`), compute the state analytically from `t = time_tracker.get_value()` inside a `StateTracker(ValueTracker)` subclass. Benefits:
- Zero numerical drift regardless of FPS (`30` vs `60`).
- Rewinds cleanly (`time_tracker.animate.set_value(t_earlier)`).
- Enables sub-frame event timing (`time_from_last_collision()`) for audio and sparks.

---

## 2. The Four Updater Patterns (Ordered by GPU Efficiency)

Prefer in-place mutation over full geometry reconstruction whenever possible:

1. **In-place transform (`add_updater(lambda m: ...)`):** Fastest. Moves/scales an existing mobject without allocating GPU buffers.
   ```python
   dot.add_updater(lambda m: m.move_to(axes.c2p(get_x(), f(get_x()))))
   ```
2. **Method shorthand (`always` / `f_always`):** Concise and zero-allocation.
   ```python
   # always: captures fixed arguments
   label.always.next_to(dot, UR, SMALL_BUFF)
   # f_always: evaluates callables every frame
   h_line.f_always.put_start_and_end_on(dot.get_center, lambda: axes.c2p(0, f(get_x())))
   dec.f_always.set_value(t_tracker.get_value)
   ```
3. **Time-stepped updater (`add_updater(lambda m, dt: ...)`):** Advances continuous physics/clocks using frame delta `dt`.
   ```python
   t_tracker.add_updater(lambda m, dt: m.increment_value(speed_tracker.get_value() * dt))
   ```
   In ManimGL 1.7.2, `dt` updaters step per simulated frame even during skipped animations (`-n` / `-s`).
4. **Full reconstruction (`always_redraw(lambda: ...)`):** Use only when point topology truly changes every frame (shaded areas, secant/tangent segments, dynamic polylines).
   ```python
   area = always_redraw(lambda: axes.get_area_under_graph(graph, x_range=(0, get_x()), fill_color=BLUE_D, fill_opacity=0.4))
   ```

### Five Critical Updater Rules (Verified in 1.7.2 `wgpu`)
1. **ALWAYS pass `suspend_mobject_updating=True` when animating entry/exit of `always_redraw` mobjects:**
   ```python
   self.play(ShowCreation(path, suspend_mobject_updating=True), run_time=2)
   self.play(FadeOut(area, suspend_mobject_updating=True))
   ```
   Without it, the updater overwrites every intermediate frame of `FadeIn`/`ShowCreation`, causing the object to pop in abruptly at 100% opacity! (`169` explicit uses in `_2024.._2026`.)
2. **Keep `z_index` consistent when recreating mobjects:** Both `Mobject.become(new_mob)` and `always_redraw(...).set_z_index(z)` preserve `self.z_index` in 1.7.2 (because `always_redraw` updates via `become()`). However, manually removing and replacing a mobject in a scene with a fresh instance resets `z_index` to `0` unless `.set_z_index(z)` is applied to the replacement.
3. **Never recreate `Text`/`Tex` every frame inside an updater:** Texture creation stalls Lavapipe CPU rendering. Guard `.become()` with a value-changed check or use `DecimalNumber` + `f_always.set_value(...)`.
4. **Dynamic graphs without `always_redraw`:** Prefer `axes.get_graph(fn, bind=True)` / `axes.bind_graph_to_func(graph, lambda t: np.exp(-get_s() * t))` or partial tracing via `shown.add_updater(lambda m: m.pointwise_become_partial(full_graph, 0, frac()))`. Note: `axes.get_parametric_curve(fn)` **already applies `axes.c2p(...)` internally** to the `(x, y)` tuple returned by `fn` — do not call `axes.c2p(...)` inside `fn` or the curve shifts twice off-axis (use bare `ParametricCurve(lambda t: axes.c2p(...))` if you want scene-space control).
5. **Freeze & ghost pattern (`_2025/laplace/integration.py:642-650`):** When transitioning from a live path to dissection, call `path.suspend_updating()`, clone `path_ghost = path.copy().set_stroke(opacity=0.35)`, remove `path`, and keep `path_ghost` as low-contrast spatial memory.

---

## 3. Trails, Traces, and Sub-Frame Event Updaters

- **Persistent curve trail:**
  ```python
  path = TracedPath(dot.get_center, stroke_color=BLUE_C, stroke_width=2.0)
  ```
- **Fading comet tail (paired with `TracedPath` in `_2024/inscribed_rect/loops.py:591-593`):**
  ```python
  tail = TracingTail(dot, time_traced=3.0, stroke_color=YELLOW, stroke_width=(0, 5))
  self.add(path, tail)
  ```
- **Fire-and-forget impact effects (`turn_animation_into_updater`):** Spawn a transient animation (like `ClackAnimation` shockwave rings) dynamically from inside `update_frame(self, dt, force_draw)` without blocking `self.play(...)` (`_2025/colliding_blocks_v2/blocks.py:1103-1116`).

---

## 4. `VectorField`, `TimeVaryingVectorField`, and `StreamLines`

### Verified Callback Shape Contract (CRITICAL 1.7.2 Detail!)

Look closely at `manimlib/mobject/vector_field.py` in 1.7.2 `wgpu`:
- **`VectorField(func, cs, ...)`** calls `self.func(self.sample_coords)` where `sample_coords` has shape **`(N, d)`** (`(N, 2)` on 2D `Axes`/`NumberPlane`, `(N, 3)` on `ThreeDAxes`). Your function **MUST** be vectorized and match `d`!
- **`StreamLines(func, cs, ...)`** calls `scipy.integrate.solve_ivp` per seed (`vector_field.py:394`) and `self.func(cs.p2c(point))` per vertex (`vector_field.py:427`), passing a **single 1D point `p` of shape `(d,)`**!
- **Unified safe helper:** Write callbacks that inspect `p.ndim` (or use `np.cross(p, OUT)` which handles both `(3,)` and `(N, 3)` seamlessly):

```python
def swirl_field_3d(pts):
    pts = np.asarray(pts, dtype=float)
    single = pts.ndim == 1
    arr = pts[None, :] if single else pts
    x, y, z = arr.T
    out = np.column_stack((-y, x, np.zeros_like(z)))
    return out[0] if single else out

field = VectorField(
    swirl_field_3d,
    axes,
    sample_coords=1.01 * fibonacci_sphere(350),
    max_vect_len_to_step_size=0.85,
    stroke_width=2.2,
    color_map_name="3b1b_colormap",
)
field.apply_depth_test()
field.set_scale_stroke_with_zoom(True)
```

### Spherical `StreamLines` Pattern (`_2026/hairy_ball/spheres.py:142-158`)
```python
class SphereStreamLines(StreamLines):
    def __init__(self, func, coordinate_system, sample_coords=None, density=50, **kwargs):
        self.sample_coords = sample_coords
        super().__init__(func, coordinate_system, density=density, **kwargs)

    def get_sample_coords(self):
        if self.sample_coords is None:
            return fibonacci_sphere(int(4 * PI * self.density))
        return self.sample_coords

    def draw_lines(self):
        super().draw_lines()
        for submob in self.submobjects:
            submob.set_points(normalize_along_axis(submob.get_points(), 1))
        return self
```
### `AnimatedStreamLines` Compatibility Wrapper (Verified 1.7.2 `wgpu` Bug!)
In ManimGL 1.7.2 (`wgpu`), `Scene.update_mobjects()` passes `frame_rate=self.camera.fps` into every mobject's `.update()`, whereas `AnimatedStreamLines.update(self, dt=0)` (`vector_field.py:472`) does not accept `**kwargs`, raising `TypeError: AnimatedStreamLines.update() got an unexpected keyword argument 'frame_rate'`. Use this 3-line verified wrapper:
```python
class SafeAnimatedStreamLines(AnimatedStreamLines):
    def update(self, dt: float = 0, **kwargs) -> None:
        super().update(dt)

animated = SafeAnimatedStreamLines(lines, lag_range=3, rate_multiple=1.0)
self.add(animated)
self.wait(4)
```

### Direct GPU Array Writes (`StructuredArray`)
In 1.7.2 `wgpu`, `mob.data` and `mob.uniforms` track writes via `StructuredArray` counters. When mutating slices in place (like `VectorField.update_vectors()`), wrap mutations in `with mob.data.being_written():` (or call `mob.data.note_change()`) so the `wgpu` renderer re-uploads the vertex buffer.
