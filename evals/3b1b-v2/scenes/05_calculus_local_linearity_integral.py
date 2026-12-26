"""Eval Scene 05: Calculus — Derivative as Local Linearity + Integral Area Strip."""

from __future__ import annotations

import numpy as np
from manim_cube_ext import *

from eval_math_core import calc_df, calc_f, calc_integral_0_to


class CalculusLocalLinearityScene(InteractiveScene):
    def construct(self):
        apply_theme(self, gradient=True)
        header = make_header("Local Linearity & Area Accumulation")
        self.add(header)

        axes = Axes(
            x_range=(0, 3.6, 1),
            y_range=(0, 4.0, 1),
            width=7.4,
            height=4.8,
            axis_config={"stroke_color": GREY_B, "stroke_width": 2.0},
        ).shift(LEFT * 1.9 + DOWN * 0.45)
        axes.add_coordinate_labels(font_size=18)

        graph = axes.get_graph(calc_f, x_range=(0, 3.4), color=BLUE_C, stroke_width=3.2)
        x0 = 2.0
        slope_exact = calc_df(x0)

        dx_t = ValueTracker(1.1)
        secant = always_redraw(
            lambda: Line(
                axes.i2gp(x0, graph),
                axes.i2gp(x0 + dx_t.get_value(), graph),
                stroke_color=YELLOW,
                stroke_width=3.2,
            ).scale(2.4)
        )
        run_line = always_redraw(
            lambda: Line(
                axes.i2gp(x0, graph),
                axes.c2p(x0 + dx_t.get_value(), calc_f(x0)),
                stroke_color=TEAL_C,
                stroke_width=3.0,
            )
        )
        rise_line = always_redraw(
            lambda: Line(
                axes.c2p(x0 + dx_t.get_value(), calc_f(x0)),
                axes.i2gp(x0 + dx_t.get_value(), graph),
                stroke_color=RED_B,
                stroke_width=3.0,
            )
        )
        p0_dot = glow_dot(axes.i2gp(x0, graph), color=YELLOW, radius=0.05)

        # Right panel: live slope readout anchored comfortably inside right margin
        slope_eq = styled_tex(
            R"\frac{\Delta f}{\Delta x} = 0.00",
            isolate=["0.00"],
            t2c={R"\Delta f": RED_B, R"\Delta x": TEAL_C},
            font_size=36,
        ).move_to(np.array([3.65, 1.75, 0.0]))
        slope_num = slope_eq.make_number_changeable("0.00", num_decimal_places=2, edge_to_fix=LEFT)
        slope_num.f_always.set_value(
            lambda: (calc_f(x0 + dx_t.get_value()) - calc_f(x0)) / dx_t.get_value()
        )

        # Beat 1: Curve & finite nudge triangle
        self.play(ShowCreation(axes), ShowCreation(graph), FadeIn(p0_dot), run_time=1.8)
        self.wait(0.7)
        self.play(
            FadeIn(secant, suspend_mobject_updating=True),
            FadeIn(run_line, suspend_mobject_updating=True),
            FadeIn(rise_line, suspend_mobject_updating=True),
            FadeIn(slope_eq),
            run_time=1.3,
        )
        self.wait(0.6)

        # Beat 2: Shrink dx -> tangent slope converges to exact f'(2) = 1.00
        self.play(dx_t.animate.set_value(0.04), run_time=2.8)
        self.wait(0.8)

        # Beat 3: Transition cleanly to integral area & glowing dA strip (FTC)
        secant.suspend_updating()
        run_line.suspend_updating()
        rise_line.suspend_updating()
        slope_num.clear_updaters()

        b_t = ValueTracker(0.6)
        area = always_redraw(
            lambda: axes.get_area_under_graph(
                graph,
                x_range=(0.0, b_t.get_value()),
                fill_color=TEAL_C,
                fill_opacity=0.35,
            )
        )
        strip = always_redraw(
            lambda: Polygon(
                axes.c2p(b_t.get_value(), 0),
                axes.c2p(b_t.get_value() + 0.14, 0),
                axes.c2p(b_t.get_value() + 0.14, calc_f(b_t.get_value())),
                axes.c2p(b_t.get_value(), calc_f(b_t.get_value())),
                fill_color=YELLOW,
                fill_opacity=0.62,
                stroke_color=YELLOW,
                stroke_width=1.5,
            )
        )

        deriv_exact = styled_tex(
            Rf"f'(2) = {slope_exact:.2f}",
            font_size=32,
        ).set_fill(YELLOW).move_to(np.array([3.55, 1.85, 0.0]))
        area_eq = styled_tex(
            Rf"\int_0^3 f(x)\,dx = {calc_integral_0_to(3.0):.2f}",
            t2c={"f(x)": BLUE_C, "3.75": TEAL_C},
            font_size=32,
        ).next_to(deriv_exact, DOWN, buff=0.45, aligned_edge=LEFT)
        if area_eq.get_right()[0] > FRAME_WIDTH / 2 - 0.35:
            area_eq.to_edge(RIGHT, buff=0.35)
        ftc_eq = styled_tex(
            R"\frac{dA}{dx} = f(x)",
            t2c={"dA": YELLOW, "f(x)": BLUE_C},
            font_size=36,
        ).next_to(area_eq, DOWN, buff=0.45, aligned_edge=LEFT)

        self.play(
            FadeOut(secant),
            FadeOut(run_line),
            FadeOut(rise_line),
            FadeOut(p0_dot),
            FadeTransform(slope_eq, deriv_exact),
            FadeIn(area, suspend_mobject_updating=True),
            FadeIn(strip, suspend_mobject_updating=True),
            run_time=1.4,
        )
        self.play(b_t.animate.set_value(3.0), run_time=2.6, rate_func=linear)
        self.wait(0.7)
        self.play(
            TransformFromCopy(area, area_eq, suspend_mobject_updating=True),
            TransformFromCopy(strip, ftc_eq, suspend_mobject_updating=True),
            run_time=1.5,
        )
        self.wait(1.3)
