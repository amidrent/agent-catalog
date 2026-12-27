"""Eval Scene 08: Dynamic System — Damped Pendulum Phase Portrait with SafeAnimatedStreamLines & TracingTail."""

from __future__ import annotations

import numpy as np
from manim_cube_ext import *

from eval_math_core import PENDULUM_MU, integrate_rk4, pendulum_energy, pendulum_ode


class SafeAnimatedStreamLines(AnimatedStreamLines):
    """Verified ManimGL 1.7.2 wgpu fix accepting frame_rate kwarg from Scene.update_mobjects."""

    def update(self, dt: float = 0, **kwargs) -> None:
        super().update(dt)


class PhasePortraitStreamlinesScene(InteractiveScene):
    def construct(self):
        apply_theme(self, gradient=True)
        header = make_header("Damped Pendulum Phase Portrait")
        self.add(header)

        plane = NumberPlane(
            x_range=(-4.0, 4.0, 1.0),
            y_range=(-3.0, 3.0, 1.0),
            width=7.8,
            height=5.2,
            background_line_style={"stroke_color": GREY_D, "stroke_width": 1.0, "stroke_opacity": 0.4},
            axis_config={"stroke_color": GREY_B, "stroke_width": 2.0},
            faded_line_ratio=0,
        ).shift(LEFT * 1.9 + DOWN * 0.35)
        clip_box = Rectangle(
            width=plane.x_axis.get_length(),
            height=plane.y_axis.get_length(),
            stroke_color=GREY_C,
            stroke_width=1.4,
            fill_opacity=0.0,
        ).move_to(plane.c2p(0.0, 0.0))
        plane.clip_to_box(clip_box)

        # Place axis symbols strictly OUTSIDE clip_box so no arrow or streamline touches them
        x_lbl = styled_tex(R"\theta", font_size=28).set_fill(BLUE_C)
        x_lbl.move_to(np.array([clip_box.get_right()[0] + 0.24, plane.c2p(0.0, 0.0)[1], 0.0]))
        y_lbl = styled_tex(R"\omega", font_size=28).set_fill(TEAL_C)
        y_lbl.move_to(np.array([plane.c2p(0.0, 0.0)[0], clip_box.get_top()[1] + 0.24, 0.0]))

        vf = VectorField(
            pendulum_ode,
            plane,
            density=1.1,
            magnitude_range=(0.0, 2.8),
            stroke_width=1.8,
            color_map_name="3b1b_colormap",
        )
        lines = StreamLines(
            pendulum_ode,
            plane,
            density=0.85,
            solution_time=1.8,
            stroke_width=1.8,
            color_by_magnitude=True,
        )
        # Hardware-clip both vector field and streamlines strictly inside clip_box (zero text overlap!)
        vf.clip_to_box(clip_box)
        lines.clip_to_box(clip_box)
        anim_lines = SafeAnimatedStreamLines(lines, lag_range=2.8, rate_multiple=0.9)
        anim_lines.clip_to_box(clip_box)

        # Exact RK4 trajectory spiraling into stable equilibrium (0, 0)
        ts, ys_list = integrate_rk4(pendulum_ode, (2.2, 0.45), t_end=11.0, dt=0.02)
        ys = np.array(ys_list, dtype=float)
        idx_t = ValueTracker(0.0)

        def _state_at(u: float) -> tuple[float, float]:
            fidx = float(np.clip(u, 0.0, 1.0)) * (len(ys) - 1)
            i0 = int(fidx)
            i1 = min(i0 + 1, len(ys) - 1)
            frac = fidx - i0
            pt = (1.0 - frac) * ys[i0] + frac * ys[i1]
            return float(pt[0]), float(pt[1])

        particle = glow_dot(plane.c2p(ys[0, 0], ys[0, 1]), color=YELLOW, radius=0.06)
        particle.add_updater(lambda m: m.move_to(plane.c2p(*_state_at(idx_t.get_value()))))
        tail = TracingTail(particle[0], time_traced=2.6, stroke_color=YELLOW, stroke_width=(0, 4.5))
        eq_dot = glow_dot(plane.c2p(0.0, 0.0), color=GREEN_C, radius=0.05)

        ode_eq = styled_tex(
            Rf"\ddot{{\theta}} + {PENDULUM_MU:.2f}\dot{{\theta}} + \sin\theta = 0",
            t2c={R"\theta": BLUE_C},
            font_size=30,
        ).to_corner(UR, buff=0.5).shift(DOWN * 0.95)
        ode_eq.set_max_width(4.8)

        energy_eq = styled_tex(
            R"E(t) = 0.00",
            isolate=["0.00"],
            t2c={"E": YELLOW},
            font_size=34,
        ).next_to(ode_eq, DOWN, buff=0.45, aligned_edge=LEFT)
        e_num = energy_eq.make_number_changeable("0.00", num_decimal_places=2, edge_to_fix=LEFT)
        e_num.f_always.set_value(lambda: pendulum_energy(*_state_at(idx_t.get_value())))

        diss_eq = styled_tex(
            R"\dot{E} = -\mu \omega^2 \le 0",
            t2c={"E": YELLOW, R"\omega": TEAL_C},
            font_size=30,
        ).next_to(energy_eq, DOWN, buff=0.42, aligned_edge=LEFT)

        # Beat 1: Phase plane + clipped vector field
        self.play(
            ShowCreation(clip_box),
            ShowCreation(plane),
            FadeIn(x_lbl),
            FadeIn(y_lbl),
            ShowCreation(vf),
            FadeIn(eq_dot),
            run_time=1.8,
        )
        self.wait(0.7)

        # Beat 2: Dim vector arrows -> SafeAnimatedStreamLines + live particle with TracingTail
        self.play(vf.animate.set_stroke(opacity=0.22), FadeIn(ode_eq), FadeIn(energy_eq), run_time=1.1)
        self.add(anim_lines, tail, particle)
        self.play(idx_t.animate.set_value(1.0), run_time=4.8, rate_func=linear)
        self.wait(0.6)

        # Beat 3: Crystallize energy dissipation law (do not TransformFromCopy a make_number_changeable Tex)
        e_num.clear_updaters()
        self.play(TransformFromCopy(ode_eq, diss_eq), run_time=1.3)
        self.wait(1.2)
