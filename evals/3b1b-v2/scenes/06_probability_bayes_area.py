"""Eval Scene 06: Probability — Bayes' Theorem via Unit-Square Area Geometry."""

from __future__ import annotations

import numpy as np
from manim_cube_ext import *

from eval_math_core import (
    BAYES_LIK_E_GIVEN_H,
    BAYES_LIK_E_GIVEN_NOT_H,
    BAYES_PRIOR_H,
    bayes_areas,
)


class BayesAreaGeometryScene(InteractiveScene):
    def construct(self):
        apply_theme(self, gradient=True)
        header = make_header("Bayes' Theorem as Restricted Area")
        self.add(header)

        side = 4.4
        left_x = -5.4
        bot_y = -2.45

        w_h = side * BAYES_PRIOR_H
        w_nh = side * (1.0 - BAYES_PRIOR_H)
        h_e_h = side * BAYES_LIK_E_GIVEN_H
        h_ne_h = side * (1.0 - BAYES_LIK_E_GIVEN_H)
        h_e_nh = side * BAYES_LIK_E_GIVEN_NOT_H
        h_ne_nh = side * (1.0 - BAYES_LIK_E_GIVEN_NOT_H)

        def _box(x0: float, y0: float, w: float, h: float, color, op: float) -> Rectangle:
            r = Rectangle(
                width=w,
                height=h,
                fill_color=color,
                fill_opacity=op,
                stroke_color=WHITE,
                stroke_width=1.8,
            )
            r.move_to(np.array([x0 + 0.5 * w, y0 + 0.5 * h, 0.0]))
            return r

        # Build unit square purely from geometry (ZERO formula at start!)
        outer = _box(left_x, bot_y, side, side, GREY_E, 0.15)
        r_h_e = _box(left_x, bot_y + h_ne_h, w_h, h_e_h, BLUE_C, 0.72)
        r_h_ne = _box(left_x, bot_y, w_h, h_ne_h, BLUE_E, 0.55)
        r_nh_e = _box(left_x + w_h, bot_y + h_ne_nh, w_nh, h_e_nh, TEAL_C, 0.72)
        r_nh_ne = _box(left_x + w_h, bot_y, w_nh, h_ne_nh, TEAL_E, 0.55)

        lbl_h = styled_tex(R"H\ (20\%)", font_size=26).set_fill(BLUE_C).next_to(r_h_e, UP, buff=0.18)
        lbl_nh = styled_tex(R"\neg H\ (80\%)", font_size=26).set_fill(TEAL_C).next_to(r_nh_e, UP, buff=0.18)
        lbl_eh = styled_tex(R"85\%", font_size=22).set_fill(WHITE).move_to(r_h_e)
        lbl_enh = styled_tex(R"15\%", font_size=22).set_fill(WHITE).move_to(r_nh_e)

        # Beat 1: Prior horizontal split (no formula yet)
        self.play(ShowCreation(outer), run_time=1.0)
        self.play(
            FadeIn(r_h_e),
            FadeIn(r_h_ne),
            FadeIn(r_nh_e),
            FadeIn(r_nh_ne),
            FadeIn(lbl_h),
            FadeIn(lbl_nh),
            run_time=1.6,
        )
        self.wait(0.8)

        # Beat 2: Mark evidence E proportions inside each column
        self.play(FadeIn(lbl_eh), FadeIn(lbl_enh), run_time=1.0)
        self.wait(0.7)

        # Beat 3: Observe evidence E -> dim non-E regions to 0.12 (Peak "Aha!")
        stats = bayes_areas()
        ev_border = VGroup(
            SurroundingRectangle(r_h_e, buff=0.0, stroke_color=YELLOW, stroke_width=3.2),
            SurroundingRectangle(r_nh_e, buff=0.0, stroke_color=YELLOW, stroke_width=2.2),
        )
        tag_e = styled_tex(R"\text{Observed evidence } E", t2c={"E": YELLOW}, font_size=30)
        tag_e.move_to(np.array([2.55, 1.85, 0.0]))

        self.play(
            r_h_ne.animate.set_opacity(0.14),
            r_nh_ne.animate.set_opacity(0.14),
            ShowCreation(ev_border),
            FadeIn(tag_e, shift=0.2 * UP),
            run_time=1.6,
        )
        self.wait(0.9)

        # Beat 4: Crystallize Bayes formula strictly FROM the surviving areas
        num_eq = styled_tex(
            Rf"P(H \mid E) = \frac{{{stats['p_h_and_e']:.2f}}}{{{stats['p_h_and_e']:.2f} + {stats['p_not_h_and_e']:.2f}}}",
            t2c={f"{stats['p_h_and_e']:.2f}": BLUE_C, f"{stats['p_not_h_and_e']:.2f}": TEAL_C},
            font_size=34,
        ).next_to(tag_e, DOWN, buff=0.45, aligned_edge=LEFT)
        res_eq = styled_tex(
            Rf"= \frac{{17}}{{29}} \approx {100.0 * stats['posterior']:.1f}\%",
            font_size=34,
        ).set_fill(YELLOW).next_to(num_eq, DOWN, buff=0.35, aligned_edge=LEFT)
        gen_eq = styled_tex(
            R"P(H \mid E) = \frac{P(H)\,P(E \mid H)}{P(E)}",
            t2c={"H": BLUE_C, "E": YELLOW},
            font_size=32,
        ).next_to(res_eq, DOWN, buff=0.45, aligned_edge=LEFT)
        for eq_item in (num_eq, res_eq, gen_eq):
            if eq_item.get_right()[0] > FRAME_WIDTH / 2 - 0.35:
                eq_item.to_edge(RIGHT, buff=0.35)

        self.play(TransformFromCopy(VGroup(r_h_e, r_nh_e), num_eq), run_time=1.6)
        self.wait(0.7)
        self.play(FadeIn(res_eq, shift=0.15 * UP), TransformFromCopy(num_eq, gen_eq), run_time=1.5)
        self.wait(1.3)
