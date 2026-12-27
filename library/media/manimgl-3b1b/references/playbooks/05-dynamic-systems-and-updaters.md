# Playbook 05: Dynamic Systems, Updaters & Vector Fields (`ManimGL 1.7.2 wgpu`)

Across `_2026/`, Grant uses `552` updater bindings (`455` `add_updater`, `67` `always_redraw`, `30` `f_always`). Updaters turn static diagrams into live mathematical instruments where moving one parameter updates curves, tangents, phase trails, and readouts in lockstep.

---

## 1. Choosing the Right State Tracker

| Tracker | Use Case | Pattern |
|---|---|---|
| `ValueTracker(x0)` | 1D real parameter (time, step size, angle, log-zoom exponent) | `get_x = x_tracker.get_value`; animate via `x_tracker.animate.set_value(x1)` |
| `ValueTracker([u0, v0])` | Vector/tuple state (`uv_tracker` in `inscribed_rect/loops.py`, 4D `StateTracker` in `colliding_blocks_v2`) | Supports NumPy arrays cleanly |
| `ComplexValueTracker(s0)` | Complex parameter $s = \sigma + i\omega$ (`laplace/integration.py`, `zeta/play.py`) | Directly drives `plane.n2p(s_tracker.get_value())` |
| `Point(pos)` | Spatial 3D anchor (`v_tracker` in `hairy_ball/spheres.py`, `frame_center` in `mandelbrot.py`) | Animates via `.animate.move_to(...)` or `MoveAlongPath` |

### Analytical State Beats Fragile Stepping
Whenever a system has a closed-form or unfolded solution (billiards, harmonic oscillators, optimal control switching), compute the exact state from `t = time_tracker.get_value()` rather than accumulating `dt` drift:
- Identical results at `30 fps` and `60 fps`.
- Rewinds cleanly (`time_tracker.animate.set_value(t0)`).
- Enables sub-frame event timing (`time_from_last_collision()`).

---

## 2. Four Updater Patterns (Fastest → Most Flexible)

1. **In-place transform (`add_updater(lambda m: ...)`):** Fastest, zero GPU reallocation.
   ```python
   dot.add_updater(lambda m: m.move_to(axes.c2p(get_x(), f(get_x()))))
   ```
2. **Method shorthand (`always` / `f_always`):** Concise, zero-allocation.
   ```python
   label.always.next_to(dot, UR, SMALL_BUFF)
   h_line.f_always.put_start_and_end_on(dot.get_center, lambda: axes.c2p(0, f(get_x())))
   dec.f_always.set_value(t_tracker.get_value)
   ```
3. **Time-stepped updater (`add_updater(lambda m, dt: ...)`):** Continuous clocks (`t_tracker.add_updater(lambda m, dt: m.increment_value(speed * dt))`).
4. **Full reconstruction (`always_redraw(lambda: ...)`):** Only when point topology changes every frame (shaded areas, dynamic polylines, secant triangles).

### Five Critical 1.7.2 Updater Rules
1. **ALWAYS pass `suspend_mobject_updating=True` when animating entry/exit of `always_redraw` mobjects (`MGL-06`):**
   ```python
   self.play(FadeIn(area, suspend_mobject_updating=True), run_time=1.0)
   self.play(FadeOut(area, suspend_mobject_updating=True), run_time=0.8)
   ```
2. **Never rebuild `Tex`/`Text` every frame inside an updater:** Use `make_number_changeable` + `f_always.set_value(...)`.
3. **Watch the `axes.get_parametric_curve(fn)` double-`c2p` trap:** `axes.get_parametric_curve(fn)` already calls `axes.c2p(*fn(t))` internally! Never call `axes.c2p` inside `fn` (it shifts twice off-axis); use bare `ParametricCurve(lambda t: axes.c2p(...))` when returning scene-space coordinates.
4. **Freeze & Ghost pattern (`_2025/laplace/integration.py:642-650`):** `path.suspend_updating(); ghost = path.copy().set_stroke(opacity=0.35); self.remove(path); self.add(ghost)`.
5. **Safe alpha clipping (`_2026/monthly_mindbenders/linearity_of_expectations.py`):** Guard custom `UpdateFromAlphaFunc` callbacks with `alpha = float(np.clip(alpha, 0.0, 1.0))` so overshooting rate functions never raise domain errors.

---

## 3. Trails, Comet Tails & Phase Portraits

```python
path = TracedPath(dot.get_center, stroke_color=BLUE_C, stroke_width=2.0)
tail = TracingTail(dot, time_traced=3.0, stroke_color=YELLOW, stroke_width=(0, 5))
self.add(path, tail)
```
Note: the shared `traced_points` reference bug in `TracingTail` was fixed in ManimGL 1.7.2 (`#2426`).

---

## 4. `VectorField`, `StreamLines` & `SafeAnimatedStreamLines` (Critical 1.7.2 Contracts!)

Inspecting `manimlib/mobject/vector_field.py` in `1.7.2 wgpu` reveals **two mandatory contracts**:

1. **Callback shape asymmetry:**
   - `VectorField(func, cs, ...)` passes a **batch `(N, d)` `ndarray`** (`d = 2` on `Axes`/`NumberPlane`, `d = 3` on `ThreeDAxes`) and expects `(N, d)`.
   - `StreamLines(func, cs, ...)` calls `scipy.integrate.solve_ivp` per seed and `self.func(cs.p2c(point))` per vertex with a **single 1D `(d,)` point**!
   - Write one shape-agnostic callback that handles both `(d,)` and `(N, d)`:
2. **Bare `AnimatedStreamLines` crashes in `1.7.2 wgpu` (`MGL-14`):** `Scene.update_mobjects()` passes `frame_rate=self.camera.fps` into `.update()`, which `AnimatedStreamLines.update(self, dt=0)` rejects with `TypeError`. **Always define and use `SafeAnimatedStreamLines`:**

```python
import numpy as np
from manim_cube_ext import *

class SafeAnimatedStreamLines(AnimatedStreamLines):
    """Compatibility wrapper for ManimGL 1.7.2 wgpu Scene.update_mobjects(frame_rate=...)."""
    def update(self, dt: float = 0, **kwargs) -> None:
        super().update(dt)

def damped_pendulum_field(pts):
    pts = np.asarray(pts, dtype=float)
    single = pts.ndim == 1
    arr = pts[None, :] if single else pts
    theta, omega = arr[:, 0], arr[:, 1]
    out = np.column_stack((omega, -np.sin(theta) - 0.25 * omega))
    return out[0] if single else out

# Usage inside construct():
# plane = NumberPlane(x_range=(-4, 4, 1), y_range=(-3, 3, 1))
# vf = VectorField(damped_pendulum_field, plane, density=1.6, color_map_name="3b1b_colormap")
# lines = StreamLines(damped_pendulum_field, plane, density=1.0, solution_time=2.5)
# anim = SafeAnimatedStreamLines(lines, lag_range=3.0, rate_multiple=1.0)
# self.add(plane, vf, anim)
```

### Direct GPU Buffer Edits (`StructuredArray`)
When mutating `mob.data` slices in place (custom vector fields / particle clouds), wrap edits in `with mob.data.being_written():` (or call `mob.data.note_change()`) so `wgpu`'s `Renderer` flushes the dirty vertex arena.
