"""Eval Scene 10: Optimal Control — Pontryagin Maximum Principle (Time-Optimal Double Integrator)."""

from __future__ import annotations

import numpy as np
from manim_cube_ext import *

from eval_math_core import (
    PMP_T_STAR,
    PMP_TS,
    pmp_adjoint,
    pmp_state,
)


class PontryaginMaxPrincipleScene(InteractiveScene):
    def construct(self):
        apply_theme(self, gradient=True)
        header = make_header("Pontryagin Maximum Principle: Bang-Bang Control")
        self.add(header)

        # Left Panel: Phase plane (x1 = position, x2 = velocity)
        phase_axes = Axes(
            x_range=(-1.6, 2.4, 1.0),
            y_range=(-1.8, 1.6, 0.5),
            width=6.2,
            height=4.8,
            axis_config={"stroke_color": GREY_B, "stroke_width": 2.0},
        ).shift(LEFT * 3.15 + DOWN * 0.45)
        phase_axes.add_coordinate_labels(font_size=16, num_decimal_places=1)

        px_lbl = styled_tex(R"x_1", font_size=26).set_fill(BLUE_C).next_to(phase_axes.x_axis, RIGHT, buff=0.12)
        py_lbl = styled_tex(R"x_2", font_size=26).set_fill(BLUE_C).next_to(phase_axes.y_axis, UP, buff=0.12)

        # Switching parabola x1 = -0.5 * x2 * |x2|
        sw_plus = ParametricCurve(
            lambda v: phase_axes.c2p(0.5 * v * v, v),
            t_range=(-1.75, 0.0, 0.03),
            stroke_color=YELLOW,
            stroke_width=2.6,
            stroke_opacity=0.80,
        )
        sw_minus = ParametricCurve(
            lambda v: phase_axes.c2p(-0.5 * v * v, v),
            t_range=(0.0, 1.55, 0.03),
            stroke_color=YELLOW,
            stroke_width=2.6,
            stroke_opacity=0.80,
        )
        sw_lbl = styled_tex(R"x_1 = -\tfrac{1}{2}x_2|x_2|", font_size=22).set_fill(YELLOW)
        sw_lbl.next_to(phase_axes.c2p(-0.9, 1.35), RIGHT, buff=0.12)

        # Exact optimal arcs: arc1 (u=-1 on [0, sqrt(2)]), arc2 (u=+1 on [sqrt(2), 2*sqrt(2)])
        arc1 = ParametricCurve(
            lambda t: phase_axes.c2p(pmp_state(t)[0], pmp_state(t)[1]),
            t_range=(0.0, PMP_TS, 0.02),
            stroke_color=RED_B,
            stroke_width=4.0,
        )
        arc2 = ParametricCurve(
            lambda t: phase_axes.c2p(pmp_state(t)[0], pmp_state(t)[1]),
            t_range=(PMP_TS, PMP_T_STAR, 0.02),
            stroke_color=GREEN_C,
            stroke_width=4.0,
        )

        # Right Panel: Adjoint switching function psi_2(t) = (t - sqrt(2)) / sqrt(2) & u*(t)
        ctrl_axes = Axes(
            x_range=(0.0, 3.1, 0.5),
            y_range=(-1.35, 1.35, 0.5),
            width=4.9,
            height=3.2,
            axis_config={"stroke_color": GREY_B, "stroke_width": 1.8},
        ).shift(RIGHT * 3.7 + UP * 0.55)
        ctrl_axes.add_coordinate_labels(font_size=15, num_decimal_places=1)

        ct_lbl = styled_tex(R"t", font_size=24).next_to(ctrl_axes.x_axis, RIGHT, buff=0.12)
        cpsi_lbl = styled_tex(R"\psi_2(t),\ u^*(t)", t2c={R"\psi_2": YELLOW, "u^*": GREEN_C}, font_size=24)
        cpsi_lbl.next_to(ctrl_axes.y_axis, UP, buff=0.12)

        psi2_line = Line(
            ctrl_axes.c2p(0.0, pmp_adjoint(0.0)[1]),
            ctrl_axes.c2p(PMP_T_STAR, pmp_adjoint(PMP_T_STAR)[1]),
            stroke_color=YELLOW,
            stroke_width=3.2,
        )
        u_neg = Line(ctrl_axes.c2p(0.0, -1.0), ctrl_axes.c2p(PMP_TS, -1.0), stroke_color=RED_B, stroke_width=3.6)
        u_jump = DashedLine(ctrl_axes.c2p(PMP_TS, -1.0), ctrl_axes.c2p(PMP_TS, 1.0), stroke_color=YELLOW, stroke_width=2.0)
        u_pos = Line(ctrl_axes.c2p(PMP_TS, 1.0), ctrl_axes.c2p(PMP_T_STAR, 1.0), stroke_color=GREEN_C, stroke_width=3.6)

        t_tracker = ValueTracker(0.0)
        state_dot = always_redraw(
            lambda: glow_dot(
                phase_axes.c2p(*pmp_state(t_tracker.get_value())[:2]),
                color=RED_B if t_tracker.get_value() < PMP_TS else GREEN_C,
                radius=0.06,
            )
        )
        covec_arrow = always_redraw(
            lambda: Arrow(
                phase_axes.c2p(*pmp_state(t_tracker.get_value())[:2]),
                phase_axes.c2p(
                    pmp_state(t_tracker.get_value())[0] + 0.65 * pmp_adjoint(t_tracker.get_value())[0],
                    pmp_state(t_tracker.get_value())[1] + 0.65 * pmp_adjoint(t_tracker.get_value())[1],
                ),
                buff=0,
                fill_color=YELLOW,
                thickness=2.6,
            )
        )
        psi_dot = always_redraw(
            lambda: glow_dot(
                ctrl_axes.c2p(t_tracker.get_value(), pmp_adjoint(t_tracker.get_value())[1]),
                color=YELLOW,
                radius=0.055,
            )
        )
        sw_pt_dot = glow_dot(phase_axes.c2p(1.0, -PMP_TS), color=YELLOW, radius=0.06)
        origin_dot = glow_dot(phase_axes.c2p(0.0, 0.0), color=WHITE, radius=0.05)

        # Bottom-right Pontryagin Hamiltonian summary (arrives AFTER trajectory & switch!)
        ham_eq = styled_tex(
            R"H = \psi_1 x_2 + \psi_2 u - 1 \equiv 0",
            t2c={R"\psi_1": YELLOW, R"\psi_2": YELLOW, "u": GREEN_C, "x_2": BLUE_C},
            font_size=29,
        ).next_to(ctrl_axes, DOWN, buff=0.55)
        max_eq = styled_tex(
            Rf"u^*(t) = \operatorname{{sign}}(\psi_2(t))\ \text{{a.e.}},\quad t_s = \sqrt{{2}},\ T^* = 2\sqrt{{2}}",
            t2c={"u^*": GREEN_C, R"\psi_2": YELLOW},
            font_size=25,
        ).next_to(ham_eq, DOWN, buff=0.30)
        max_eq.set_max_width(5.6)

        # Beat 1: Phase plane + switching curve + right adjoint axes
        self.play(
            ShowCreation(phase_axes),
            FadeIn(px_lbl),
            FadeIn(py_lbl),
            ShowCreation(sw_plus),
            ShowCreation(sw_minus),
            FadeIn(sw_lbl),
            FadeIn(origin_dot),
            ShowCreation(ctrl_axes),
            FadeIn(ct_lbl),
            FadeIn(cpsi_lbl),
            run_time=2.0,
        )
        self.wait(0.8)

        # Beat 2: Phase 1 (u = -1 braking until psi_2 crosses 0 at t_s = sqrt(2))
        self.play(
            ShowCreation(psi2_line),
            FadeIn(state_dot, suspend_mobject_updating=True),
            FadeIn(covec_arrow, suspend_mobject_updating=True),
            FadeIn(psi_dot, suspend_mobject_updating=True),
            run_time=1.0,
        )
        self.play(
            t_tracker.animate.set_value(PMP_TS).set_anim_args(rate_func=linear),
            ShowCreation(arc1, rate_func=linear),
            ShowCreation(u_neg, rate_func=linear),
            run_time=2.2,
        )
        self.play(FadeIn(sw_pt_dot), ShowCreation(u_jump), run_time=0.6)
        self.wait(0.7)

        # Beat 3: Bang-bang switch (u = +1) gliding straight into origin (0, 0) at T* = 2*sqrt(2)
        self.play(
            t_tracker.animate.set_value(PMP_T_STAR).set_anim_args(rate_func=linear),
            ShowCreation(arc2, rate_func=linear),
            ShowCreation(u_pos, rate_func=linear),
            run_time=2.2,
        )
        self.wait(0.7)

        # Beat 4: Dim switching-curve label & crystallize Pontryagin Hamiltonian maximization
        self.play(
            sw_lbl.animate.set_opacity(0.32),
            TransformFromCopy(psi2_line, ham_eq),
            FadeIn(max_eq, shift=0.15 * UP),
            run_time=1.5,
        )
        self.wait(1.3)
