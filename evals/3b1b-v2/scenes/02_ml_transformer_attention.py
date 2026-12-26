"""Eval Scene 02: Transformer Self-Attention — Exact Column-Wise Causal Softmax."""

from __future__ import annotations

import numpy as np
from manim_cube_ext import *

from eval_math_core import ATTN_RAW_LOGITS, ATTN_TOKENS, causal_column_softmax


class TransformerAttentionScene(InteractiveScene):
    def construct(self):
        apply_theme(self, gradient=True)
        header = make_header("Causal Self-Attention (Column Softmax)")
        self.add(header)

        probs = causal_column_softmax(ATTN_RAW_LOGITS)
        n = len(ATTN_TOKENS)
        cell_w, cell_h = 1.25, 0.78

        # Build 4x4 grid (K-rows x Q-cols, matching 3b1b Attention chapter layout)
        cells = VGroup()
        raw_texts = VGroup()
        prob_texts = VGroup()
        for r in range(n):
            for c in range(n):
                rect = Rectangle(
                    width=cell_w,
                    height=cell_h,
                    stroke_color=GREY_C,
                    stroke_width=1.4,
                    fill_color=BLUE_E,
                    fill_opacity=0.10,
                )
                rect.move_to(np.array([(c - 1.5) * cell_w, (1.5 - r) * cell_h, 0.0]))
                cells.add(rect)

                if r > c:
                    rt = styled_tex(R"-\infty", font_size=26).set_fill(RED_B).move_to(rect)
                    pt = styled_tex(R"0.00", font_size=26).set_fill(RED_B, opacity=0.45).move_to(rect)
                else:
                    val = ATTN_RAW_LOGITS[r][c]
                    p = probs[r][c]
                    rt = styled_tex(Rf"{val:+.2f}", font_size=26).set_fill(WHITE).move_to(rect)
                    op = float(interpolate(0.32, 1.0, rush_from(p)))
                    pt = styled_tex(Rf"{p:.2f}", font_size=26).set_fill(WHITE, opacity=op).move_to(rect)
                raw_texts.add(rt)
                prob_texts.add(pt)

        grid_group = VGroup(cells, raw_texts, prob_texts).shift(LEFT * 2.2 + DOWN * 0.25)

        q_labels = VGroup()
        k_labels = VGroup()
        for idx, tok in enumerate(ATTN_TOKENS):
            ql = Text(tok, font_size=20, color=YELLOW).set_backstroke(backstroke_color(), 3)
            ql.next_to(cells[idx], UP, buff=0.22)
            q_labels.add(ql)

            kl = Text(tok, font_size=20, color=TEAL_C).set_backstroke(backstroke_color(), 3)
            kl.next_to(cells[idx * n], LEFT, buff=0.24)
            k_labels.add(kl)

        q_tag = styled_tex(R"Q \text{ (queries)}", t2c={"Q": YELLOW}, font_size=26).next_to(q_labels, UP, buff=0.18)
        k_tag = styled_tex(R"K", t2c={"K": TEAL_C}, font_size=30).next_to(k_labels, LEFT, buff=0.22)

        # Beat 1: Reveal causal logit matrix (K-rows x Q-cols)
        self.play(
            ShowCreation(cells),
            FadeIn(q_labels),
            FadeIn(k_labels),
            FadeIn(q_tag),
            FadeIn(k_tag),
            LaggedStartMap(FadeIn, raw_texts, lag_ratio=0.04),
            run_time=2.0,
        )
        self.wait(0.9)

        # Beat 2: Column-wise causal softmax morph (generator requires group_type=Group!)
        col_fills = []
        for idx in range(n * n):
            r, c = divmod(idx, n)
            if r > c:
                col_fills.append(cells[idx].animate.set_fill(BLACK, 0.35))
            else:
                p = probs[r][c]
                col_fills.append(cells[idx].animate.set_fill(BLUE_C, float(0.10 + 0.65 * p)))

        self.play(
            LaggedStart(
                (FadeTransform(a, b) for a, b in zip(raw_texts, prob_texts)),
                lag_ratio=0.03,
                group_type=Group,
            ),
            *col_fills,
            run_time=2.0,
        )
        self.wait(0.9)

        # Beat 3: Spotlight ONLY column c=2 ("creature") — Active Focus = 1!
        focus_col = 2
        col_cells = VGroup(*(cells[r * n + focus_col] for r in range(n)))
        spotlight = SurroundingRectangle(col_cells, buff=0.06, stroke_color=YELLOW, stroke_width=3.5)

        dim_anims = []
        for idx in range(n * n):
            _, c = divmod(idx, n)
            if c != focus_col:
                dim_anims.append(cells[idx].animate.set_opacity(0.18))
                dim_anims.append(prob_texts[idx].animate.set_opacity(0.18))
        for c in range(n):
            if c != focus_col:
                dim_anims.append(q_labels[c].animate.set_opacity(0.22))

        p0, p1, p2 = probs[0][focus_col], probs[1][focus_col], probs[2][focus_col]
        update_eq = styled_tex(
            Rf"\Delta \vec{{E}}_3 = {p0:.2f}\vec{{V}}_1 + {p1:.2f}\vec{{V}}_2 + {p2:.2f}\vec{{V}}_3",
            t2c={"V": RED_B, "E": GREEN_C},
            font_size=30,
        ).to_corner(UR, buff=0.5).shift(DOWN * 1.3)
        update_eq.set_max_width(5.6)

        sum_note = styled_tex(
            Rf"\sum_r \alpha_{{r,3}} = {p0 + p1 + p2:.2f}",
            font_size=28,
        ).set_fill(YELLOW).next_to(update_eq, DOWN, buff=0.35, aligned_edge=LEFT)

        # Standard Vaswani formula grown AFTER column geometry (omit \! before \left( to avoid silent stale SVG reuse)
        vaswani_eq = styled_tex(
            R"\text{Attention}(Q, K, V) = \text{softmax}\left(\frac{Q K^T}{\sqrt{d_k}}\right) V",
            t2c={"Q": YELLOW, "K": TEAL_C, "V": RED_B},
            font_size=32,
        ).to_edge(DOWN, buff=0.45)
        vaswani_eq.set_max_width(FRAME_WIDTH - 1.2)

        self.play(*dim_anims, ShowCreation(spotlight), run_time=1.3)
        self.wait(0.6)
        self.play(TransformFromCopy(col_cells, update_eq), FadeIn(sum_note), run_time=1.5)
        self.wait(0.8)
        self.play(TransformFromCopy(update_eq, vaswani_eq), run_time=1.5)
        self.wait(1.3)
