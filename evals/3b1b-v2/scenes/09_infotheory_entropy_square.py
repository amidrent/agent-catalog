"""Eval Scene 09: Information Theory — Optimal Prefix Codes & Entropy Area H = sum p_i l_i."""

from __future__ import annotations

import numpy as np
from manim_cube_ext import *

from eval_math_core import (
    ENTROPY_CODES,
    ENTROPY_LENGTHS,
    ENTROPY_PROBS,
    ENTROPY_SYMBOLS,
    expected_code_length,
    shannon_entropy,
)


class EntropyAreaCodingScene(InteractiveScene):
    def construct(self):
        apply_theme(self, gradient=True)
        header = make_header("Entropy as Expected Code-Word Area")
        self.add(header)

        total_w = 6.0
        unit_h = 1.22
        x0 = -5.6
        y0 = -2.35
        colors = [BLUE_C, TEAL_C, GREEN_C, YELLOW]

        prob_fracs = (R"\tfrac{1}{2}", R"\tfrac{1}{4}", R"\tfrac{1}{8}", R"\tfrac{1}{8}")
        bars = VGroup()
        code_labels = VGroup()
        prob_labels = VGroup()
        cur_x = x0
        for sym, p, p_tex, code, ell, col in zip(
            ENTROPY_SYMBOLS, ENTROPY_PROBS, prob_fracs, ENTROPY_CODES, ENTROPY_LENGTHS, colors
        ):
            w = total_w * float(p)
            h = unit_h * float(ell)
            rect = Rectangle(
                width=w,
                height=h,
                fill_color=col,
                fill_opacity=0.62,
                stroke_color=WHITE,
                stroke_width=2.0,
            )
            rect.move_to(np.array([cur_x + 0.5 * w, y0 + 0.5 * h, 0.0]))
            bars.add(rect)

            cl = styled_tex(Rf"\text{{{sym}: }}\texttt{{{code}}}", font_size=22).next_to(rect, UP, buff=0.14)
            pl = styled_tex(p_tex, font_size=24).set_fill(col).next_to(rect, DOWN, buff=0.14)
            code_labels.add(cl)
            prob_labels.add(pl)
            cur_x += w

        # Axis guides: total width = 1.0, height = code length l_i in bits
        base_line = Line(np.array([x0, y0, 0.0]), np.array([x0 + total_w, y0, 0.0]), stroke_color=GREY_B, stroke_width=2.2)
        y_axis = Line(np.array([x0, y0, 0.0]), np.array([x0, y0 + 3.45 * unit_h, 0.0]), stroke_color=GREY_B, stroke_width=2.2)
        y_ticks = VGroup()
        for k in (1, 2, 3):
            ty = y0 + k * unit_h
            tick = Line(np.array([x0 - 0.12, ty, 0.0]), np.array([x0 + 0.08, ty, 0.0]), stroke_color=GREY_B, stroke_width=2.0)
            tl = styled_tex(Rf"{k}\text{{ b}}", font_size=20).next_to(tick, LEFT, buff=0.12)
            y_ticks.add(VGroup(tick, tl))

        # Naive 2-bit fixed-length baseline line
        fixed_y = y0 + 2.0 * unit_h
        fixed_line = DashedLine(
            np.array([x0, fixed_y, 0.0]),
            np.array([x0 + total_w, fixed_y, 0.0]),
            stroke_color=RED_B,
            stroke_width=2.6,
        )
        fixed_lbl = styled_tex(R"\text{Fixed 2-bit: } 2.00\text{ bits}", font_size=24).set_fill(RED_B)
        fixed_lbl.next_to(bars[0], UP, buff=0.65).align_to(bars[0], LEFT).shift(UP * 0.72)

        h_val = shannon_entropy()
        avg_len = expected_code_length()

        eq_sum = styled_tex(
            Rf"H = \sum_i p_i \ell_i = {avg_len:.2f}\text{{ bits}}",
            t2c={"p_i": BLUE_C, R"\ell_i": YELLOW, f"{avg_len:.2f}": GREEN_C},
            font_size=34,
        ).to_corner(UR, buff=0.55).shift(DOWN * 0.95)
        eq_opt = styled_tex(
            Rf"\ell_i = -\log_2 p_i \implies H(P) = {h_val:.2f}",
            t2c={R"\ell_i": YELLOW, "p_i": BLUE_C},
            font_size=30,
        ).next_to(eq_sum, DOWN, buff=0.4, aligned_edge=LEFT)
        eq_save = styled_tex(
            Rf"\text{{Saves }} {2.0 - avg_len:.2f}\text{{ bits/symbol}}",
            font_size=28,
        ).set_fill(GREEN_C).next_to(eq_opt, DOWN, buff=0.35, aligned_edge=LEFT)

        # Beat 1: Build area rectangles (width = p_i, height = l_i)
        self.play(ShowCreation(base_line), ShowCreation(y_axis), FadeIn(y_ticks), run_time=1.3)
        self.play(
            LaggedStartMap(FadeIn, bars, shift=0.2 * UP, lag_ratio=0.18),
            LaggedStartMap(FadeIn, code_labels, lag_ratio=0.18),
            LaggedStartMap(FadeIn, prob_labels, lag_ratio=0.18),
            run_time=2.0,
        )
        self.wait(0.8)

        # Beat 2: Synchronized dual highlight linking geometry (width x height) <-> formula terms
        w_brace = Brace(bars[0], DOWN, buff=0.45, color=BLUE_C)
        h_brace = Brace(bars[3], RIGHT, buff=0.14, color=YELLOW)
        hl_bar = SurroundingRectangle(bars[0], buff=0.04, stroke_color=YELLOW, stroke_width=3.2)

        self.play(
            bars[1:].animate.set_fill(opacity=0.22),
            ShowCreation(hl_bar),
            FadeIn(w_brace),
            TransformFromCopy(bars, eq_sum),
            run_time=1.6,
        )
        self.wait(0.7)

        # Beat 3: Restore full area vs naive 2-bit fixed code (Peak "Aha!")
        self.play(
            bars[1:].animate.set_fill(opacity=0.62),
            FadeOut(hl_bar),
            FadeOut(w_brace),
            FadeIn(h_brace),
            ShowCreation(fixed_line),
            FadeIn(fixed_lbl),
            TransformFromCopy(eq_sum, eq_opt),
            FadeIn(eq_save, shift=0.15 * UP),
            run_time=1.8,
        )
        self.wait(1.3)
