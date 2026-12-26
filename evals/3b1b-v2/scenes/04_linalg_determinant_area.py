"""Eval Scene 04: Linear Algebra — Basis Vectors & Signed Determinant as Area."""

from __future__ import annotations

import numpy as np
from manim_cube_ext import *

from eval_math_core import LINALG_M_NEG, LINALG_M_POS


class DeterminantAreaScene(InteractiveScene):
    def construct(self):
        apply_theme(self, gradient=True)
        header = make_header("Determinant as Signed Area")
        self.add(header)

        # Stationary ghost reference grid (Background Ghost Reference)
        bg_grid = NumberPlane(
            x_range=(-6, 6, 1),
            y_range=(-4, 4, 1),
            background_line_style={"stroke_color": GREY_D, "stroke_width": 1.0, "stroke_opacity": 0.35},
            axis_config={"stroke_color": GREY_C, "stroke_width": 1.5, "stroke_opacity": 0.45},
            faded_line_ratio=0,
        ).shift(DOWN * 0.25)

        grid = NumberPlane(
            x_range=(-6, 6, 1),
            y_range=(-4, 4, 1),
            background_line_style={"stroke_color": BLUE_E, "stroke_width": 1.5, "stroke_opacity": 0.65},
            axis_config={"stroke_color": BLUE_C, "stroke_width": 2.0},
            faded_line_ratio=0,
        ).shift(DOWN * 0.25)

        origin = grid.c2p(0, 0)
        unit_sq = Polygon(
            grid.c2p(0, 0),
            grid.c2p(1, 0),
            grid.c2p(1, 1),
            grid.c2p(0, 1),
            fill_color=YELLOW,
            fill_opacity=0.32,
            stroke_color=YELLOW,
            stroke_width=2.6,
        )
        i_hat = Arrow(origin, grid.c2p(1, 0), buff=0, fill_color=GREEN_C, thickness=3.5)
        j_hat = Arrow(origin, grid.c2p(0, 1), buff=0, fill_color=RED_C, thickness=3.5)
        transformable = VGroup(grid, unit_sq, i_hat, j_hat)
        transformable.save_state()

        det_pos = float(np.linalg.det(np.array(LINALG_M_POS, dtype=float)))
        det_neg = float(np.linalg.det(np.array(LINALG_M_NEG, dtype=float)))

        mat_pos = styled_tex(
            R"A = \begin{bmatrix} 2.0 & 1.0 \\ 0.5 & 1.5 \end{bmatrix}",
            t2c={"2.0": GREEN_C, "0.5": GREEN_C, "1.0": RED_C, "1.5": RED_C},
            font_size=36,
        ).to_corner(UL, buff=0.55).shift(DOWN * 0.8)
        det_eq1 = styled_tex(
            Rf"\det(A) = +{det_pos:.1f}\ \text{{(area }}\times 2.5\text{{)}}",
            t2c={"+2.5": YELLOW},
            font_size=30,
        ).to_corner(UR, buff=0.55).shift(DOWN * 0.9)
        det_eq1.set_max_width(4.8)

        # Beat 1: Unit square & basis vectors
        self.add(bg_grid)
        self.play(ShowCreation(grid), FadeIn(unit_sq), GrowArrow(i_hat), GrowArrow(j_hat), run_time=1.8)
        self.wait(0.8)

        # Beat 2: Positive determinant area scaling (2.5x)
        self.play(
            transformable.animate.apply_matrix(np.array(LINALG_M_POS, dtype=float), about_point=origin),
            FadeIn(mat_pos, shift=0.2 * DOWN),
            run_time=2.5,
        )
        self.play(TransformFromCopy(unit_sq, det_eq1), run_time=1.2)
        self.wait(1.0)

        # Beat 3: Reset & orientation-inverting transform (det = -2.5)
        mat_neg = styled_tex(
            R"B = \begin{bmatrix} 1.0 & 2.0 \\ 1.5 & 0.5 \end{bmatrix}",
            t2c={"1.0": GREEN_C, "1.5": GREEN_C, "2.0": RED_C, "0.5": RED_C},
            font_size=36,
        ).move_to(mat_pos)
        det_eq2 = styled_tex(
            Rf"\det(B) = {det_neg:.1f}\ \text{{(flipped)}}",
            t2c={"-2.5": RED_B},
            font_size=30,
        ).move_to(det_eq1)
        if det_eq2.get_right()[0] > FRAME_WIDTH / 2 - 0.35:
            det_eq2.to_edge(RIGHT, buff=0.35)

        self.play(Restore(transformable), FadeTransform(mat_pos, mat_neg), run_time=1.6)
        self.wait(0.6)
        self.play(
            transformable.animate.apply_matrix(np.array(LINALG_M_NEG, dtype=float), about_point=origin),
            TransformMatchingTex(det_eq1, det_eq2, mismatch_animation=FadeTransform),
            run_time=2.2,
        )
        self.play(unit_sq.animate.set_fill(RED_B, 0.34).set_stroke(RED_B, 2.6), run_time=0.6)
        self.wait(1.2)
