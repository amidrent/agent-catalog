"""Eval Scene 03: 3D Spherical Tangent Vector Field on S^2 + Custom WGSL WaveFieldQuad."""

from __future__ import annotations

from pathlib import Path

import numpy as np
from manim_cube_ext import *
from manimlib.renderer.uniform_block import COMMON_UNIFORMS, uniform_block_dtype

from eval_math_core import sphere_tangent_field


class WaveFieldQuad(Mobject):
    """Verified ManimGL 1.7.2 wgpu custom WGSL shader floor plane."""

    shader_file: str = str(Path(__file__).with_suffix(".wgsl"))
    data_dtype: np.dtype = np.dtype([("point", np.float32, (3,))])
    verts_per_record: int = 6
    uniform_dtype: np.dtype = uniform_block_dtype(
        *COMMON_UNIFORMS,
        ("color", 3),
        ("opacity", 1),
        ("time", 1),
        ("wave_number", 1),
        ("sources", 4, 4),  # Strictly 4-float std140 stride
    )

    def __init__(self, width: float = 7.0, z_level: float = -2.05, **kwargs):
        self.quad_width = width
        self.z_level = z_level
        super().__init__(**kwargs)
        sources = np.zeros((4, 4), dtype=np.float32)
        self.set_uniform(wave_number=3.2, time=0.0, sources=sources)

    def init_data(self) -> None:
        super().init_data(length=4)
        hw = 0.5 * self.quad_width
        z = self.z_level
        self.data["point"] = np.array(
            [[-hw, hw, z], [-hw, -hw, z], [hw, hw, z], [hw, -hw, z]],
            dtype=np.float32,
        )

    def set_color(self, color=None, opacity=None, recurse=False):
        if color is not None:
            self.set_uniform(color=color_to_rgb(color))
        if opacity is not None:
            self.set_uniform(opacity=opacity)
        return self

    def set_opacity(self, opacity: float, recurse=False):
        self.set_uniform(opacity=opacity)
        return self

    def interpolate(self, m1, m2, alpha, path_func=straight_path):
        # Preserve updater-driven shader time during .animate transitions
        t = self.uniforms["time"]
        super().interpolate(m1, m2, alpha, path_func)
        self.set_uniform(time=t)
        return self


class SphereWgslFieldScene(InteractiveScene):
    def construct(self):
        apply_theme(self, gradient=True)
        header = make_header("Spherical Tangent Field & WGSL Wave Plane").set_z_index(10)
        self.add(header)

        self.frame.reorient(-35, 68, 0, ORIGIN, 7.6)
        self.camera.light_source.move_to([3, -8, 10])

        axes = ThreeDAxes(x_range=(-2.5, 2.5, 1), y_range=(-2.5, 2.5, 1), z_range=(-2.2, 2.5, 1))
        radius = 1.65
        sphere = Sphere(radius=radius, resolution=(51, 51))
        sphere.set_color(BLUE_D, opacity=0.42)
        sphere.set_shading(0.25, 0.35, 0.25)
        mesh = SurfaceMesh(sphere, resolution=(17, 9))
        mesh.set_stroke(WHITE, width=0.9, opacity=0.22)
        # Mandatory wgpu depth-test deactivation on translucent shell + mesh
        sphere.deactivate_depth_test()
        mesh.deactivate_depth_test()

        wave_floor = WaveFieldQuad(width=7.4, z_level=-1.95)
        wave_floor.set_color(TEAL_C, opacity=0.48)
        wave_floor.deactivate_depth_test()
        wave_floor.add_updater(lambda m, dt: m.set_uniform(time=float(m.uniforms["time"]) + dt))

        sample_pts = fibonacci_sphere(260) * (1.02 * radius)
        field = VectorField(
            sphere_tangent_field,
            axes,
            sample_coords=sample_pts,
            max_vect_len_to_step_size=0.80,
            stroke_width=2.1,
            color_map_name="3b1b_colormap",
        )
        field.apply_depth_test()
        field.set_scale_stroke_with_zoom(True)

        # Gliding tangent patch oriented cleanly by z_to_vector
        angle_t = ValueTracker(0.25)
        patch = always_redraw(
            lambda: Square(side_length=0.52, stroke_color=YELLOW, stroke_width=3.0, fill_color=YELLOW, fill_opacity=0.28)
            .apply_matrix(
                z_to_vector(
                    np.array(
                        [
                            np.cos(angle_t.get_value()) * np.sin(1.05),
                            np.sin(angle_t.get_value()) * np.sin(1.05),
                            np.cos(1.05),
                        ]
                    )
                )
            )
            .move_to(
                1.04
                * radius
                * np.array(
                    [
                        np.cos(angle_t.get_value()) * np.sin(1.05),
                        np.sin(angle_t.get_value()) * np.sin(1.05),
                        np.cos(1.05),
                    ]
                )
            )
        )
        north_pole = glow_dot(axes.c2p(0, 0, radius), color=RED_B, radius=0.065)

        hud_eq = styled_tex(
            R"v(p) = p \times \hat{z},\quad p \cdot v(p) = 0,\quad \chi(S^2) = 2",
            t2c={"v": YELLOW, "p": BLUE_C, "2": RED_B},
            font_size=32,
        ).to_edge(DOWN, buff=0.4).fix_in_frame().set_z_index(10)

        # Beat 1: Sphere + WGSL wave plane
        self.add(wave_floor)
        self.play(ShowCreation(axes), ShowCreation(sphere), Write(mesh, lag_ratio=0.02), run_time=2.0)
        self.wait(0.7)

        # Beat 2: Fibonacci-sampled tangent field + polar zero highlight
        self.play(
            ShowCreation(field),
            FadeIn(north_pole),
            FadeIn(patch, suspend_mobject_updating=True),
            run_time=2.0,
        )
        self.wait(0.7)

        # Beat 3: Smooth orbit + gliding tangent square + pinned HUD formula
        self.play(
            angle_t.animate.set_value(0.25 + PI * 1.15).set_anim_args(rate_func=linear),
            self.frame.animate.reorient(38, 62, 0, ORIGIN, 7.2),
            FadeIn(hud_eq, shift=0.2 * UP, time_span=(0.8, 1.8)),
            run_time=3.8,
        )
        self.wait(1.2)
