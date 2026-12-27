# Playbook 02: Calculus, Differential Equations, Fourier & Laplace (`ManimGL 1.7.2 wgpu`)

Synthesizes **Essence of Calculus (12 videos)** (`_2017/eoc/*`, `_2018/alt_calc.py`), **Fourier & Uncertainty** (`_2018/fourier.py`, `uncertainty.py`), **Differential Equations (5 videos)** (`_2019/diffyq/*`), and the **Laplace Transform Trilogy (3 videos)** (`_2025/laplace/*`, including `DampedSpringSolutionsOnSPlane`) onto **`InteractiveScene` + `Axes`/`ComplexPlane` + `ValueTracker`/`ComplexValueTracker`** (zero retired `GraphScene`).

---

## 1. Derivatives as Local Linearity & Nudge-Before-Limit

Every `GraphScene` method moved directly onto `Axes` in `ManimGL 1.7.2`:
- `axes.get_graph(fn, x_range=(a, b), color=BLUE_C)`
- `axes.i2gp(x, graph)` (input $x$ → point on graph)
- `axes.get_v_line_to_graph(x, graph, line_func=DashedLine)`
- `axes.get_tangent_line(x, graph, length=4)`
- `axes.get_riemann_rectangles(graph, x_range=(a, b), dx=0.25)`
- `axes.get_area_under_graph(graph, x_range=(a, b), fill_color=TEAL_C, fill_opacity=0.35)`

### Secant → Tangent + Local Linearity Zoom Pattern
Never start with $\lim_{h \to 0}$. Animate a tangible finite nudge `dx` shrinking smoothly while showing the rise/run triangle (`dx`, `df`), then zoom `self.frame` into `(x0, f(x0))` so the curve visually flattens into its tangent line:

```python
import numpy as np
from manim_cube_ext import *

class DerivativeLocalLinearity(InteractiveScene):
    def construct(self):
        apply_theme(self, gradient=True)
        axes = Axes(x_range=(0, 4, 1), y_range=(0, 6, 1), width=8.0, height=5.0)
        axes.add_coordinate_labels(font_size=22)
        f = lambda x: 0.35 * x**2 + 0.4
        graph = axes.get_graph(f, x_range=(0, 3.8), color=BLUE_C)

        x0 = 2.0
        dx = ValueTracker(1.2)
        secant = always_redraw(lambda: Line(
            axes.i2gp(x0, graph), axes.i2gp(x0 + dx.get_value(), graph),
            color=YELLOW, stroke_width=3.5,
        ).scale(2.2))
        run_seg = always_redraw(lambda: Line(
            axes.i2gp(x0, graph), axes.c2p(x0 + dx.get_value(), f(x0)),
            color=TEAL_C, stroke_width=3.0,
        ))
        rise_seg = always_redraw(lambda: Line(
            axes.c2p(x0 + dx.get_value(), f(x0)), axes.i2gp(x0 + dx.get_value(), graph),
            color=RED_B, stroke_width=3.0,
        ))

        self.play(ShowCreation(axes), ShowCreation(graph), run_time=1.8)
        self.wait(0.7)
        self.play(
            FadeIn(secant, suspend_mobject_updating=True),
            FadeIn(run_seg, suspend_mobject_updating=True),
            FadeIn(rise_seg, suspend_mobject_updating=True),
            run_time=1.0,
        )
        self.play(dx.animate.set_value(0.05), run_time=3.0)
        self.wait(1.0)
```

### Fundamental Theorem of Calculus: Area Nudge `dA = f(x) dx`
Pair a shaded integral `axes.get_area_under_graph(graph, x_range=(0, x))` with a glowing right-edge strip of width `dx` (`YELLOW`), proving `dA ≈ f(x) · dx` visually before morphing into $\frac{dA}{dx} = f(x)$ via `TransformFromCopy`.

---

## 2. Fourier Winding Machine (`_2018/fourier.py` → `wgpu`)

Three synchronized zones with zero visual bloat:
- **Top:** Time-domain signal $g(t)$ on `Axes` (`YELLOW`).
- **Bottom-left:** Complex winding curve $g(t)e^{-2\pi i f t}$ on `ComplexPlane` + glowing red center-of-mass dot $\bar{z}(f) = \frac{1}{N}\sum g(t_k)e^{-2\pi i f t_k}$ (`RED_C`).
- **Bottom-right:** Frequency plot $\operatorname{Re}(\bar{z}(f))$ vs winding frequency $f$ (`TEAL_C`).

```python
f_tracker = ValueTracker(0.5)
sig = lambda t: 0.5 * (np.cos(TAU * 2.0 * t) + 1.0) + 0.5
ts_sample = np.linspace(0.0, 4.0, 400)

# Use bare ParametricCurve with cplane.n2p (do NOT wrap n2p inside axes.get_parametric_curve!)
wound = always_redraw(lambda: ParametricCurve(
    lambda t: cplane.n2p(sig(t) * np.exp(-1j * TAU * f_tracker.get_value() * t)),
    t_range=(0.0, 4.0, 0.015), color=YELLOW, stroke_width=2.4,
))
com_dot = always_redraw(lambda: glow_dot(
    cplane.n2p(np.mean(sig(ts_sample) * np.exp(-1j * TAU * f_tracker.get_value() * ts_sample))),
    color=RED_C,
))
```
At non-resonant $f$, the wire wraps symmetrically and `com_dot` hovers near `0`; at $f = 2.0\text{ Hz}$, every crest aligns on the right and `com_dot` jumps sharply right — the iconic Peak "Aha!" frame.

---

## 3. Laplace $s$-Plane & 3-Panel Synchronized Dynamics (`_2025/laplace/*`)

From `DampedSpringSolutionsOnSPlane` (`-j8PzkZ70Lg`, `08:00–08:45`) and `IntegrateComplexExponential`:
- **Panel 1 (Left):** `ComplexPlane` ($s = \sigma + i\omega$) with a yellow `glow_dot` driven by `s_tracker = ComplexValueTracker(-0.5 + 1.5j)`.
- **Panel 2 (Top-Right):** Live 1D damped oscillation $t \mapsto \operatorname{Re}[e^{st}]$ (`BLUE_C`).
- **Panel 3 (Bottom-Right):** Complex spiral $t \mapsto e^{st}$ with blue position arrow $e^{st}$ and yellow velocity tangent arrow $s\cdot e^{st}$ (explicitly showing decay $\sigma < 0$ vs rotation $\omega$).
- **Freeze & Ghost Handoff (`integration.py:642-650`):** When dissecting a wound spiral, call `path.suspend_updating()`, clone `path_ghost = path.copy().set_stroke(opacity=0.35)`, remove `path`, and keep `path_ghost` as low-contrast memory.
- **Cause → Effect Camera Pan (`laplace_what 13:59–14:03`):** Place the real exponential integral on the left and the $s$-plane spiral to its right; glide `self.frame.animate.reorient(center=right_center)` horizontally without a hard cut so the viewer feels continuity from real $\sigma$ to complex $s$.

---

## 4. ODE Phase Portraits & Heat PDE (`_2019/diffyq/*`)

- **2nd-order ODE → 2D vector field:** Plot state $(\theta, \dot{\theta})$ directly on `NumberPlane` with `VectorField` (`3b1b_colormap`) + `SafeAnimatedStreamLines` (see [Playbook 05](05-dynamic-systems-and-updaters.md)).
- **1D Heat Equation intuition (`part2`):** Color a horizontal rod from `BLUE_C` (cold) to `RED_C` (hot) below $T(x, t)$; isolate **3 adjacent points** $(T_{i-1}, T_i, T_{i+1})$ and show the middle point pulling toward the average of its two neighbors $\Rightarrow \partial T/\partial t = \alpha\,\partial^2 T/\partial x^2$.
- **Fourier eigenmodes (`part3`):** Show a pure cosine mode $\cos(\omega x)$ decaying uniformly by $e^{-\alpha\omega^2 t}$ without changing shape — high frequencies die quadratically faster.
