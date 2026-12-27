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

        # Left Panel: Phase plane (x1 = position, x2 = velocity) framed with exact-multiple ticks & external labels
        phase_axes = Axes(
            x_range=(-2.0, 3.0, 1.0),
            y_range=(-2.0, 1.5, 0.5),
            width=6.0,
            height=4.7,
            axis_config={"stroke_color": GREY_B, "stroke_width": 2.0},
        ).shift(LEFT * 3.05 + DOWN * 0.30)
        phase_box = Rectangle(
            width=phase_axes.x_axis.get_length(),
            height=phase_axes.y_axis.get_length(),
            stroke_color=GREY_D,
            stroke_width=1.2,
            fill_opacity=0.0,
        ).move_to(phase_axes.get_center())

        phase_ticks = VGroup()
        for xv in (-2.0, -1.0, 0.0, 1.0, 2.0, 3.0):
            tl = styled_tex(Rf"{xv:.0f}", font_size=17).set_fill(GREY_B)
            tl.move_to(np.array([phase_axes.c2p(xv, 0.0)[0], phase_box.get_bottom()[1] - 0.22, 0.0]))
            phase_ticks.add(tl)
        for yv in (-1.5, -1.0, -0.5, 0.5, 1.0, 1.5):
            tl = styled_tex(Rf"{yv:.1f}", font_size=17).set_fill(GREY_B)
            tl.move_to(np.array([phase_box.get_left()[0] - 0.34, phase_axes.c2p(0.0, yv)[1], 0.0]))
            phase_ticks.add(tl)

        px_lbl = styled_tex(R"x_1", font_size=26).set_fill(BLUE_C)
        px_lbl.move_to(np.array([phase_box.get_right()[0] + 0.24, phase_axes.c2p(0.0, 0.0)[1], 0.0]))
        py_lbl = styled_tex(R"x_2", font_size=26).set_fill(BLUE_C)
        py_lbl.move_to(np.array([phase_axes.c2p(0.0, 0.0)[0], phase_box.get_top()[1] + 0.22, 0.0]))

        # Switching parabola x1 = -0.5 * x2 * |x2|, clipped strictly inside phase_box
        sw_plus = ParametricCurve(
            lambda v: phase_axes.c2p(0.5 * v * v, v),
            t_range=(-1.95, 0.0, 0.03),
            stroke_color=YELLOW,
            stroke_width=2.6,
            stroke_opacity=0.80,
        )
        sw_minus = ParametricCurve(
            lambda v: phase_axes.c2p(-0.5 * v * v, v),
            t_range=(0.0, 1.48, 0.03),
            stroke_color=YELLOW,
            stroke_width=2.6,
            stroke_opacity=0.80,
        )
        VGroup(sw_plus, sw_minus).clip_to_box(phase_box)
        sw_lbl = styled_tex(R"x_1 = -\tfrac{1}{2}x_2|x_2|", font_size=22).set_fill(YELLOW)
        sw_lbl.move_to(phase_axes.c2p(1.55, 1.05))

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

        # Right Panel: Adjoint switching function psi_2(t) & u*(t) with exact-multiple ticks & external labels
        ctrl_axes = Axes(
            x_range=(0.0, 3.0, 0.5),
            y_range=(-1.5, 1.5, 0.5),
            width=4.8,
            height=3.1,
            axis_config={"stroke_color": GREY_B, "stroke_width": 1.8},
        ).shift(RIGHT * 3.75 + UP * 0.65)
        ctrl_box = Rectangle(
            width=ctrl_axes.x_axis.get_length(),
            height=ctrl_axes.y_axis.get_length(),
            stroke_color=GREY_D,
            stroke_width=1.2,
            fill_opacity=0.0,
        ).move_to(ctrl_axes.get_center())

        ctrl_ticks = VGroup()
        for tv in (0.5, 1.0, 1.5, 2.0, 2.5, 3.0):
            tl = styled_tex(Rf"{tv:.1f}", font_size=16).set_fill(GREY_B)
            tl.move_to(np.array([ctrl_axes.c2p(tv, 0.0)[0], ctrl_box.get_bottom()[1] - 0.20, 0.0]))
            ctrl_ticks.add(tl)
        for yv in (-1.0, 0.0, 1.0):
            tl = styled_tex(Rf"{yv:.0f}", font_size=16).set_fill(GREY_B)
            tl.move_to(np.array([ctrl_box.get_left()[0] - 0.26, ctrl_axes.c2p(0.0, yv)[1], 0.0]))
            ctrl_ticks.add(tl)

        ct_lbl = styled_tex(R"t", font_size=24)
        ct_lbl.move_to(np.array([ctrl_box.get_right()[0] + 0.20, ctrl_axes.c2p(0.0, 0.0)[1], 0.0]))
        cpsi_lbl = styled_tex(R"\psi_2(t),\ u^*(t)", t2c={R"\psi_2": YELLOW, "u^*": GREEN_C}, font_size=24)
        cpsi_lbl.next_to(ctrl_box, UP, buff=0.14)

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

        # Bottom-right Pontryagin Hamiltonian summary (placed cleanly below ctrl_ticks)
        ham_eq = styled_tex(
            R"H = \psi_1 x_2 + \psi_2 u - 1 \equiv 0",
            t2c={R"\psi_1": YELLOW, R"\psi_2": YELLOW, "u": GREEN_C, "x_2": BLUE_C},
            font_size=29,
        ).next_to(ctrl_ticks, DOWN, buff=0.45)
        max_eq = styled_tex(
            Rf"u^*(t) = \operatorname{{sign}}(\psi_2(t))\ \text{{a.e.}},\quad t_s = \sqrt{{2}},\ T^* = 2\sqrt{{2}}",
            t2c={"u^*": GREEN_C, R"\psi_2": YELLOW},
            font_size=25,
        ).next_to(ham_eq, DOWN, buff=0.30)
        max_eq.set_max_width(5.6)

        # Beat 1: Phase plane + switching curve + right adjoint axes
        self.play(
            ShowCreation(phase_box),
            ShowCreation(phase_axes),
            FadeIn(phase_ticks),
            FadeIn(px_lbl),
            FadeIn(py_lbl),
            ShowCreation(sw_plus),
            ShowCreation(sw_minus),
            FadeIn(sw_lbl),
            FadeIn(origin_dot),
            ShowCreation(ctrl_box),
            ShowCreation(ctrl_axes),
            FadeIn(ctrl_ticks),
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

        # Beat 4: Dim switching-curve label & crystallize Pontryagin Hamiltonian maximization (0 tick crossings!)
        self.play(
            sw_lbl.animate.set_opacity(0.32),
            Indicate(psi2_line, color=YELLOW, scale_factor=1.03),
            FadeIn(ham_eq, shift=0.15 * UP),
            FadeIn(max_eq, shift=0.15 * UP),
            run_time=1.5,
        )
        self.wait(1.3)
