"""Eval Scene 07: Conformal Mapping — TexturedSurface UV Remap & exp(w) Grid (print_gallery motif)."""

from __future__ import annotations

from pathlib import Path

import numpy as np
from PIL import Image
from manim_cube_ext import *

from eval_math_core import (
    CONFORMAL_OUT_ORIGIN,
    CONFORMAL_OUT_SCALE,
    CONFORMAL_W_ORIGIN,
    CONFORMAL_W_UNIT,
    log_polar_uv,
    scene_conformal_exp_point,
)


def _ensure_procedural_tile() -> str:
    """Create a crisp high-contrast procedural geometric tile PNG in /tmp for TexturedSurface."""
    out = Path("/tmp/eval-3b1b-v2/conformal_tile.png")
    out.parent.mkdir(parents=True, exist_ok=True)
    size = 512
    yy, xx = np.mgrid[0:size, 0:size]
    u = xx / float(size)
    v = yy / float(size)
    cx, cy = u - 0.5, v - 0.5
    rad = np.hypot(cx, cy)

    img = np.zeros((size, size, 3), dtype=np.uint8)
    # Deep navy/teal checkerboard + concentric golden rings + crisp orthogonal spokes
    checker = ((np.floor(u * 12).astype(int) + np.floor(v * 12).astype(int)) % 2) == 0
    img[checker] = (24, 58, 92)
    img[~checker] = (14, 24, 38)

    grid_line = (np.abs((u * 12) % 1.0 - 0.5) > 0.45) | (np.abs((v * 12) % 1.0 - 0.5) > 0.45)
    img[grid_line] = (88, 196, 221)  # 3b1b BLUE_C / TEAL_C

    ring = (np.abs(rad - 0.20) < 0.012) | (np.abs(rad - 0.34) < 0.014) | (np.abs(rad - 0.44) < 0.012)
    img[ring] = (255, 255, 0)  # YELLOW

    frame = (u < 0.025) | (u > 0.975) | (v < 0.025) | (v > 0.975)
    img[frame] = (240, 110, 110)  # RED_B border

    Image.fromarray(img, mode="RGB").save(out)
    return str(out)


class ConformalLogUvScene(InteractiveScene):
    def construct(self):
        apply_theme(self, gradient=True)
        header = make_header("Conformal Map & Log-Polar UV Remap")
        self.add(header)

        tile_path = _ensure_procedural_tile()

        # Left zone: original artwork tile + GPU UV-remapped log-polar strip
        src_tile = TexturedSurface(Square3D(resolution=(41, 41)), tile_path)
        src_tile.set_shading(0, 0, 0).deactivate_depth_test()
        src_tile.set_width(2.8).move_to(LEFT * 4.8 + UP * 0.15)
        src_lbl = styled_tex(R"\text{Source } z\text{-plane}", t2c={"z": BLUE_C}, font_size=24)
        src_lbl.next_to(src_tile, DOWN, buff=0.28)

        uv_strip = TexturedSurface(Square3D(resolution=(61, 61)), tile_path)
        uv_strip.set_shading(0, 0, 0).deactivate_depth_test()
        uv_strip.set_image_coords_by_uv_func(log_polar_uv)
        uv_strip.set_width(2.8).move_to(LEFT * 1.15 + UP * 0.15)
        uv_lbl = styled_tex(R"\log(z)\ \text{UV strip}", t2c={"z": BLUE_C}, font_size=24)
        uv_lbl.next_to(uv_strip, DOWN, buff=0.28)

        arrow_uv = Arrow(
            src_tile.get_right() + RIGHT * 0.12,
            uv_strip.get_left() + LEFT * 0.12,
            buff=0,
            fill_color=YELLOW,
            thickness=3.2,
        )

        # Right zone: Strictly isotropic ComplexPlane centered at w = 0 (unit_x == unit_y == 1.50)
        w_plane = ComplexPlane(
            x_range=(-0.6, 0.6, 0.3),
            y_range=(-1.2, 1.2, 0.4),
            width=1.2 * CONFORMAL_W_UNIT,
            height=2.4 * CONFORMAL_W_UNIT,
            background_line_style={"stroke_color": TEAL_C, "stroke_width": 2.0, "stroke_opacity": 0.85},
            axis_config={"stroke_color": WHITE, "stroke_width": 2.2},
            faded_line_ratio=0,
        ).move_to(np.array(CONFORMAL_W_ORIGIN, dtype=float))
        w_plane.prepare_for_nonlinear_transform(40)
        w_lbl = styled_tex(R"w \mapsto e^{w}\ (90^\circ\text{ preserved})", t2c={"w": YELLOW}, font_size=24)
        w_lbl.next_to(w_plane, DOWN, buff=0.28)

        # Beat 1: Source square artwork -> GPU set_image_coords_by_uv_func log-polar strip
        self.play(FadeIn(src_tile), FadeIn(src_lbl), run_time=1.3)
        self.wait(0.7)
        self.play(GrowArrow(arrow_uv), FadeIn(uv_strip), FadeIn(uv_lbl), run_time=1.5)
        self.wait(0.8)

        # Beat 2: Dim left pair to focus on conformal angle-preserving exp(w) warp
        self.play(
            src_tile.animate.set_opacity(0.45),
            uv_strip.animate.set_opacity(0.55),
            ShowCreation(w_plane),
            FadeIn(w_lbl),
            run_time=1.5,
        )
        self.wait(0.6)

        def _exp_map(pt: np.ndarray) -> np.ndarray:
            return np.array(
                scene_conformal_exp_point(
                    pt,
                    origin_w=CONFORMAL_W_ORIGIN,
                    unit_w=CONFORMAL_W_UNIT,
                    origin_out=CONFORMAL_OUT_ORIGIN,
                    scale_out=CONFORMAL_OUT_SCALE,
                ),
                dtype=float,
            )

        eq_cr = styled_tex(
            R"\partial_x u = \partial_y v,\quad \partial_y u = -\partial_x v",
            t2c={"u": BLUE_C, "v": YELLOW},
            font_size=30,
        ).to_edge(DOWN, buff=0.45)

        self.play(ApplyPointwiseFunction(_exp_map, w_plane), run_time=2.6)
        self.wait(0.7)
        self.play(TransformFromCopy(w_lbl, eq_cr), run_time=1.3)
        self.wait(1.2)
