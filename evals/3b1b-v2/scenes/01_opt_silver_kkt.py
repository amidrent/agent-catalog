"""Eval Scene 01: Optimization — Silver-7 Stepsizes vs 1/L GD & KKT Geometry."""

from __future__ import annotations

import numpy as np
from manim_cube_ext import *

from eval_math_core import (
    GD_7_STEPS,
    KKT_A,
    KKT_B,
    OPT_Q,
    OPT_X0,
    SILVER_7_STEPS,
    opt_f,
    opt_grad,
    opt_kkt_solution,
    opt_rollout,
)


class OptSilverKktScene(InteractiveScene):
    def construct(self):
        apply_theme(self, gradient=True)
        header = make_header("Silver Stepsizes & KKT Geometry")
        self.add(header)

        # Strictly isotropic axes (2.4 units per coordinate) framed inside a clean clip box
        axes = Axes(
            x_range=(-0.5, 2.5, 0.5),
            y_range=(-0.5, 1.5, 0.5),
            width=7.20,
            height=4.80,
            axis_config={"stroke_color": GREY_B, "stroke_width": 2.0},
        ).shift(LEFT * 2.55 + DOWN * 0.35)
        axes.add_coordinate_labels(
            x_values=[],
            y_values=[-0.5, 0.5, 1.0, 1.5],
            font_size=18,
            num_decimal_places=1,
        )
        # Place X tick labels cleanly below the exact axes plot frame (ignore Y-label overhang)
        plot_box = Rectangle(
            width=axes.x_axis.get_length(),
            height=axes.y_axis.get_length(),
            stroke_color=GREY_D,
            stroke_width=1.2,
            fill_opacity=0.0,
        ).move_to(axes.c2p(1.0, 0.5))
        x_tick_labels = VGroup()
        for xv in (0.5, 1.0, 1.5, 2.0, 2.5):
            lbl = styled_tex(Rf"{xv:.1f}", font_size=18).set_fill(GREY_B)
            lbl.move_to(np.array([axes.c2p(xv, 0.0)[0], plot_box.get_bottom()[1] - 0.22, 0.0]))
            x_tick_labels.add(lbl)

        # Elliptical level sets of f(x, y) = 0.5 * (x^2 + 8 y^2), hardware-clipped to plot_box
        contours = VGroup()
        for level in (0.25, 0.75, 1.8, 3.5, 6.0):
            rx = np.sqrt(2.0 * level / OPT_Q[0])
            ry = np.sqrt(2.0 * level / OPT_Q[1])
            ell = ParametricCurve(
                lambda t, a=rx, b=ry: axes.c2p(a * np.cos(t), b * np.sin(t)),
                t_range=(0, TAU, 0.04),
                stroke_color=BLUE_D,
                stroke_width=1.6,
                stroke_opacity=0.45,
            )
            contours.add(ell)
        contours.clip_to_box(plot_box)

        gd_pts = opt_rollout(GD_7_STEPS)
        sil_pts = opt_rollout(SILVER_7_STEPS)
        gd_loss = opt_f(gd_pts[-1])
        sil_loss = opt_f(sil_pts[-1])
        ratio = gd_loss / sil_loss

        gd_path = VMobject(stroke_color=TEAL_C, stroke_width=3.2)
        gd_path.set_points_as_corners([axes.c2p(p[0], p[1]) for p in gd_pts])
        sil_path = VMobject(stroke_color=YELLOW, stroke_width=3.6)
        sil_path.set_points_as_corners([axes.c2p(p[0], p[1]) for p in sil_pts])

        start_dot = glow_dot(axes.c2p(OPT_X0[0], OPT_X0[1]), color=WHITE, radius=0.05)
        opt_dot = glow_dot(axes.c2p(0.0, 0.0), color=GREEN_C, radius=0.05)
        opt_lbl = styled_tex(R"x^*_0", font_size=26).set_fill(GREEN_C).next_to(opt_dot[0], UL, buff=0.16)

        # Right-hand clean algebraic panel (strictly inside safe right margin)
        panel_x = 4.25
        eq_obj = styled_tex(
            R"f(x, y) = \tfrac{1}{2}(x^2 + 8y^2)",
            t2c={"x": BLUE_C, "y": TEAL_C},
            font_size=32,
        ).move_to(np.array([panel_x, 1.85, 0.0]))
        eq_gd = styled_tex(
            Rf"\text{{GD }}(1/L):\ f(x_7) = {gd_loss:.3f}",
            font_size=28,
        ).set_fill(TEAL_C).next_to(eq_obj, DOWN, buff=0.36, aligned_edge=LEFT)
        eq_sil = styled_tex(
            Rf"\text{{Silver-7}}:\ f(x_7) = {sil_loss:.3f}",
            font_size=28,
        ).set_fill(YELLOW).next_to(eq_gd, DOWN, buff=0.26, aligned_edge=LEFT)
        eq_gain = styled_tex(
            Rf"\text{{Gain: }}{ratio:.1f}\times \text{{ lower loss}}",
            font_size=26,
        ).set_fill(GREEN_C).next_to(eq_sil, DOWN, buff=0.24, aligned_edge=LEFT)

        # Beat 1: Toy quadratic + start point
        self.play(
            ShowCreation(plot_box),
            ShowCreation(axes),
            FadeIn(x_tick_labels),
            ShowCreation(contours),
            FadeIn(start_dot),
            FadeIn(opt_dot),
            FadeIn(opt_lbl),
            run_time=1.8,
        )
        self.wait(0.8)

        # Beat 2: 7-step 1/L GD vs Altschuler-Parrilo Silver-7
        self.play(FadeIn(eq_obj, shift=0.2 * UP), ShowCreation(gd_path), FadeIn(eq_gd), run_time=1.8)
        self.wait(0.7)
        self.play(ShowCreation(sil_path), FadeIn(eq_sil), FadeIn(eq_gain, shift=0.15 * UP), run_time=2.0)
        self.wait(1.0)

        # Beat 3: Dim trajectories -> Peak "Aha!" KKT geometry on 2x + 3y >= 2
        # Boundary 2x + 3y = 2 meets plot_box left edge x=-0.5 at y=1.0 and bottom edge y=-0.5 at x=1.75
        x_kkt, mu_star = opt_kkt_solution()
        grad_kkt = opt_grad(x_kkt)
        y_at_left = (KKT_B - KKT_A[0] * (-0.5)) / KKT_A[1]    # 1.0
        x_at_bottom = (KKT_B - KKT_A[1] * (-0.5)) / KKT_A[0]  # 1.75
        p_line_a = axes.c2p(-0.5, y_at_left)
        p_line_b = axes.c2p(x_at_bottom, -0.5)
        boundary = Line(p_line_a, p_line_b, stroke_color=RED_B, stroke_width=3.5)
        infeasible = Polygon(
            axes.c2p(-0.5, -0.5),
            p_line_b,
            p_line_a,
            fill_color=RED_B,
            fill_opacity=0.16,
            stroke_width=0,
        )

        kkt_pt = axes.c2p(x_kkt[0], x_kkt[1])
        kkt_dot = glow_dot(kkt_pt, color=YELLOW, radius=0.055)
        # Scale gradient and constraint normal clearly along the exact collinear ray
        scale_v = 0.55
        vec_grad = Arrow(
            kkt_pt,
            axes.c2p(x_kkt[0] + scale_v * grad_kkt[0], x_kkt[1] + scale_v * grad_kkt[1]),
            buff=0,
            fill_color=YELLOW,
            thickness=3.2,
        )
        vec_norm = Arrow(
            kkt_pt,
            axes.c2p(x_kkt[0] + 0.38 * KKT_A[0], x_kkt[1] + 0.38 * KKT_A[1]),
            buff=0,
            fill_color=RED_B,
            thickness=2.2,
        )
        kkt_lbl = styled_tex(R"x^*_{\text{KKT}}", font_size=26).set_fill(YELLOW).next_to(kkt_dot[0], UR, buff=0.14).shift(RIGHT * 0.25)
        kkt_eq = styled_tex(
            Rf"\nabla f(x^*) = \mu^* \nabla g,\ \mu^* = {mu_star:.3f}",
            t2c={R"\nabla f": YELLOW, R"\nabla g": RED_B},
            font_size=27,
        )
        kkt_eq.set_max_width(4.7)
        kkt_eq.next_to(eq_gain, DOWN, buff=0.42, aligned_edge=LEFT)
        if kkt_eq.get_right()[0] > FRAME_WIDTH / 2 - 0.35:
            kkt_eq.to_edge(RIGHT, buff=0.35)

        self.play(
            gd_path.animate.set_stroke(opacity=0.18),
            sil_path.animate.set_stroke(opacity=0.22),
            eq_gd.animate.set_opacity(0.30),
            eq_sil.animate.set_opacity(0.30),
            eq_gain.animate.set_opacity(0.30),
            FadeIn(infeasible),
            ShowCreation(boundary),
            run_time=1.5,
        )
        self.wait(0.6)
        self.play(
            FadeIn(kkt_dot),
            FadeIn(kkt_lbl),
            GrowArrow(vec_grad),
            GrowArrow(vec_norm),
            TransformFromCopy(eq_obj, kkt_eq),
            run_time=1.8,
        )
        self.wait(1.4)
