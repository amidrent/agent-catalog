"""Pytest suite for lint_manimgl_scene.py covering all 15 rules + negative/edge regressions."""

from __future__ import annotations

import json
from pathlib import Path
import sys

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lint_manimgl_scene as linter


def _rules(src: str) -> set[str]:
    return {f.rule for f in linter.lint_source(src, "sample.py")}


def _findings(src: str) -> list[linter.Finding]:
    return linter.lint_source(src, "sample.py")


CLEAN_SCENE = """
from manim_cube_ext import *


class CleanDemo(InteractiveScene):
    def construct(self):
        apply_theme(self, gradient=True)
        head = make_header("Clean 3D Surface")
        self.add(head)

        axes = ThreeDAxes((-2, 2, 1), (-2, 2, 1), (-1, 2, 1))
        surf = axes.get_graph(lambda x, y: 0.2 * (x**2 + y**2), resolution=(41, 41))
        surf.set_color(BLUE_C, opacity=0.45)
        mesh = SurfaceMesh(surf, resolution=(13, 13))
        surf.deactivate_depth_test()
        mesh.deactivate_depth_test()

        x_tracker = ValueTracker(0.0)
        dot = always_redraw(lambda: glow_dot(axes.c2p(x_tracker.get_value(), 0, 0), color=YELLOW))
        eq = styled_tex(R"f(x, y) = 0.2(x^2 + y^2)", t2c={"x": BLUE_C, "y": TEAL_C})
        eq.to_corner(DR).fix_in_frame().set_z_index(10)

        self.play(ShowCreation(axes), ShowCreation(surf), Write(mesh), run_time=2)
        self.wait(0.8)
        self.play(
            FadeIn(dot, suspend_mobject_updating=True),
            FadeIn(eq),
            self.frame.animate.reorient(-25, 68, 0, ORIGIN, 7.0),
            run_time=2.5,
        )
        self.wait(1.0)
"""


def test_clean_scene_passes_with_zero_findings():
    assert _findings(CLEAN_SCENE) == []


@pytest.mark.parametrize(
    "snippet,expected_rule",
    [
        ("from manim import *\n", "MGL-01"),
        ("from manim_imports_ext import *\n", "MGL-01"),
        ("from custom.characters.pi_creature import Randolph\n", "MGL-01"),
        (
            "from manim_cube_ext import *\nclass S(InteractiveScene):\n    def construct(self):\n        apply_theme(self)\n        e = MathTex(R'x^2')\n        self.play(Create(e))\n        self.wait()\n",
            "MGL-02",
        ),
        (
            "from manim_cube_ext import *\nclass S(InteractiveScene):\n    def construct(self):\n        apply_theme(self)\n        self.move_camera(phi=1.0)\n",
            "MGL-02",
        ),
        (
            "from manim_cube_ext import *\nclass S(InteractiveScene):\n    def construct(self):\n        self.camera.background_color = '#111111'\n",
            "MGL-03",
        ),
        (
            "from manim_cube_ext import *\nclass S(InteractiveScene):\n    def construct(self):\n        apply_theme(self)\n        d = TrueDot(0.08, color=YELLOW)\n",
            "MGL-04",
        ),
        (
            "from manim_cube_ext import *\nclass S(InteractiveScene):\n    def construct(self):\n        apply_theme(self)\n        c = Circle(color=CYAN)\n",
            "MGL-05",
        ),
        (
            "from manim_cube_ext import *\nclass S(InteractiveScene):\n    def construct(self):\n        apply_theme(self)\n        m = always_redraw(lambda: Dot())\n        self.play(FadeIn(m))\n        self.wait()\n",
            "MGL-06",
        ),
        (
            'from manim_cube_ext import *\nclass S(InteractiveScene):\n    def construct(self):\n        apply_theme(self)\n        e = styled_tex("\\frac{1}{2}")\n',
            "MGL-07",
        ),
        (
            "from manim_cube_ext import *\nclass S(ThreeDScene):\n    def construct(self):\n        apply_theme(self)\n",
            "MGL-08",
        ),
        (
            "from manim_cube_ext import *\nclass S(InteractiveScene):\n    def construct(self):\n        d = Dot()\n        self.add(d)\n",
            "MGL-09",
        ),
        (
            "from manim_cube_ext import *\nclass S(InteractiveScene):\n    def construct(self):\n        apply_theme(self)\n        eq = Tex(R'x^2')\n        self.add(eq)\n",
            "MGL-10",
        ),
        (
            "from manim_cube_ext import *\nclass S(InteractiveScene):\n    def construct(self):\n        apply_theme(self)\n        self.play(self.frame.animate.reorient(30 * DEG, 70 * DEGREES, 0))\n        self.wait()\n",
            "MGL-11",
        ),
        (
            "from manim_cube_ext import *\nclass S(InteractiveScene):\n    def construct(self):\n        apply_theme(self)\n        s = Sphere(radius=2)\n        s.set_color(BLUE_C, 0.4)\n        m = SurfaceMesh(s)\n        self.add(s, m)\n",
            "MGL-12",
        ),
        (
            "from manim_cube_ext import *\nclass S(InteractiveScene):\n    def construct(self):\n        apply_theme(self)\n        t = Text('Title').to_edge(UP)\n        self.add(t)\n        self.play(self.frame.animate.reorient(20, 65, 0))\n        self.wait()\n",
            "MGL-13",
        ),
        (
            "from manim_cube_ext import *\nclass S(InteractiveScene):\n    def construct(self):\n        apply_theme(self)\n        d = Dot()\n        self.play(FadeIn(d))\n        self.play(d.animate.shift(RIGHT))\n",
            "MGL-14",
        ),
        (
            "from manim_cube_ext import *\nclass S(InteractiveScene):\n    def construct(self):\n        apply_theme(self)\n        lines = StreamLines(lambda p: p, NumberPlane())\n        anim = AnimatedStreamLines(lines)\n        self.add(anim)\n",
            "MGL-14",
        ),
        (
            "from manim_cube_ext import *\nclass S(InteractiveScene):\n    def construct(self):\n        apply_theme(self)\n        e1 = styled_tex(R'x')\n        e2 = styled_tex(R'x^2')\n        self.add(e1)\n        self.play(FadeOut(e1))\n        self.play(FadeIn(e2))\n        self.wait()\n",
            "MGL-15",
        ),
        (
            "from manim_cube_ext import *\nclass S(InteractiveScene):\n    def construct(self):\n        apply_theme(self)\n        cols = [BLUE, TEAL, GREEN, YELLOW, ORANGE, RED, PURPLE]\n        self.add(Dot(color=cols[0]))\n",
            "MGL-15",
        ),
    ],
)
def test_rule_triggers(snippet: str, expected_rule: str):
    assert expected_rule in _rules(snippet)


# --- Regression tests for edge cases, scoping, and per-object tracking ---


def test_camera_frame_is_warn_mgl08_not_error_mgl02():
    src = """
from manim_cube_ext import *
class S(InteractiveScene):
    def construct(self):
        apply_theme(self)
        self.camera.frame.scale(1.2)
"""
    res = _findings(src)
    assert any(f.rule == "MGL-08" and f.severity == "WARN" for f in res)
    assert not any(f.rule == "MGL-02" for f in res)


def test_indentation_error_returns_mgl00_without_crash():
    src = "def broken():\n    x = 1\n  y = 2\n"
    res = _findings(src)
    assert len(res) == 1 and res[0].rule == "MGL-00" and res[0].severity == "ERROR"


def test_noqa_inside_string_literal_does_not_suppress_and_mgl00_unsuppressible():
    src1 = "from manim_cube_ext import *\ne = MathTex('# noqa: MGL-02')\n"
    assert "MGL-02" in _rules(src1)

    src2 = "x = (  # noqa: MGL-00\n"
    assert "MGL-00" in _rules(src2)


def test_always_redraw_attr_chained_and_rebinding_negative_cases():
    # Attribute target self.d must be caught
    src_attr = """
from manim_cube_ext import *
class S(InteractiveScene):
    def construct(self):
        apply_theme(self)
        self.d = always_redraw(lambda: Dot())
        self.play(FadeIn(self.d))
        self.wait()
"""
    assert "MGL-06" in _rules(src_attr)

    # Chained call on always_redraw must be caught
    src_chain = """
from manim_cube_ext import *
class S(InteractiveScene):
    def construct(self):
        apply_theme(self)
        d = always_redraw(lambda: Dot()).set_z_index(2)
        self.play(FadeIn(d))
        self.wait()
"""
    assert "MGL-06" in _rules(src_chain)

    # Rebound variable must NOT trigger a false positive
    src_rebind = """
from manim_cube_ext import *
class S(InteractiveScene):
    def construct(self):
        apply_theme(self)
        d = always_redraw(lambda: Dot())
        d = Dot()
        self.play(FadeIn(d))
        self.wait()
"""
    assert "MGL-06" not in _rules(src_rebind)


def test_fstring_latex_non_raw_triggers_mgl07_while_raw_fstring_passes():
    bad = 'from manim_cube_ext import *\ne = styled_tex(f"\\frac{{1}}{{2}}")\n'
    good = 'from manim_cube_ext import *\ne = styled_tex(Rf"\\frac{{1}}{{2}}")\n'
    assert "MGL-07" in _rules(bad)
    assert "MGL-07" not in _rules(good)


def test_inline_tex_triggers_mgl10_while_chained_backstroke_passes():
    bad = """
from manim_cube_ext import *
class S(InteractiveScene):
    def construct(self):
        apply_theme(self)
        self.add(Tex(R"x"))
"""
    good = """
from manim_cube_ext import *
class S(InteractiveScene):
    def construct(self):
        apply_theme(self)
        self.add(Tex(R"x").set_backstroke(BLACK, 4))
"""
    assert "MGL-10" in _rules(bad)
    assert "MGL-10" not in _rules(good)


def test_cyan_defined_in_unrelated_function_still_flags_outer_usage():
    src = """
from manim_cube_ext import *
def unrelated():
    CYAN = "#00FFFF"
    return CYAN

class S(InteractiveScene):
    def construct(self):
        apply_theme(self)
        self.add(Dot(color=CYAN))
"""
    assert "MGL-05" in _rules(src)


def test_mgl12_checks_mesh_and_surface_individually():
    src = """
from manim_cube_ext import *
class S(InteractiveScene):
    def construct(self):
        apply_theme(self)
        s = Sphere(radius=2)
        s.set_color(BLUE_C, 0.4)
        s.deactivate_depth_test()
        m = SurfaceMesh(s)
        self.add(s, m)
"""
    assert "MGL-12" in _rules(src)


def test_mgl13_make_header_does_not_mask_second_unpinned_hud():
    src = """
from manim_cube_ext import *
class S(InteractiveScene):
    def construct(self):
        apply_theme(self)
        head = make_header("Pinned Title")
        eq = styled_tex(R"x^2").to_corner(DR)
        self.add(head, eq)
        self.play(self.frame.animate.reorient(25, 65, 0))
        self.wait()
"""
    assert "MGL-13" in _rules(src)


def test_become_does_not_trigger_false_mgl14_and_safe_streamlines_passes():
    src = """
from manim_cube_ext import *

class SafeAnimatedStreamLines(AnimatedStreamLines):
    def update(self, dt=0, **kwargs):
        super().update(dt)

class S(InteractiveScene):
    def construct(self):
        apply_theme(self)
        d = Dot()
        d.add_updater(lambda m: m.become(Dot()))
        lines = StreamLines(lambda p: p, NumberPlane())
        anim = SafeAnimatedStreamLines(lines)
        self.add(d, anim)
"""
    assert "MGL-14" not in _rules(src)


def test_class_attribute_cyan_does_not_mask_unqualified_method_use():
    src = """
from manim_cube_ext import *
class S(InteractiveScene):
    CYAN = "#00FFFF"
    def construct(self):
        apply_theme(self)
        self.add(Dot(color=CYAN))
"""
    assert "MGL-05" in _rules(src)


def test_always_redraw_chained_anim_target_caught_and_setup_not_duplicated():
    src_chain = """
from manim_cube_ext import *
class S(InteractiveScene):
    def construct(self):
        apply_theme(self)
        d = always_redraw(Dot)
        self.play(FadeIn(d.scale(2)))
        self.wait()
"""
    assert "MGL-06" in _rules(src_chain)

    src_setup = """
from manim_cube_ext import *
class S(InteractiveScene):
    def setup(self):
        self.d = always_redraw(Dot)
        self.play(FadeIn(self.d))
    def construct(self):
        apply_theme(self)
        self.wait()
"""
    mgl06 = [f for f in _findings(src_setup) if f.rule == "MGL-06"]
    assert len(mgl06) == 1


def test_fstring_without_backslashes_does_not_trigger_mgl07_from_later_t2c_arg():
    src = r'''
from manim_cube_ext import *
class S(InteractiveScene):
    def construct(self):
        apply_theme(self)
        x = 1
        eq = styled_tex(f"{x}", t2c={r"\alpha": BLUE})
        self.add(eq)
'''
    assert "MGL-07" not in _rules(src)


def test_chained_to_edge_fix_in_frame_set_z_index_passes_mgl13():
    src = """
from manim_cube_ext import *
class S(InteractiveScene):
    def construct(self):
        apply_theme(self)
        t = Text("Title").to_edge(UP).fix_in_frame().set_z_index(10)
        self.add(t, Text("Inline").to_corner(DR).fix_in_frame().set_z_index(10))
        self.play(self.frame.animate.reorient(25, 65, 0))
        self.wait()
"""
    assert "MGL-13" not in _rules(src)


def test_mgl12_opaque_surface_mesh_next_to_deactivated_translucent_pair_passes():
    src = """
from manim_cube_ext import *
class S(InteractiveScene):
    def construct(self):
        apply_theme(self)
        s_trans = Sphere(radius=2).set_color(BLUE_C, opacity=0.4)
        m_trans = SurfaceMesh(s_trans)
        s_trans.deactivate_depth_test()
        m_trans.deactivate_depth_test()

        s_opaque = Sphere(radius=1).set_color(YELLOW, opacity=1.0)
        m_opaque = SurfaceMesh(s_opaque)
        self.add(s_trans, m_trans, s_opaque, m_opaque)
"""
    assert "MGL-12" not in _rules(src)


def test_mgl12_still_flags_unhandled_translucent_mesh_even_when_opaque_pair_exists():
    src = """
from manim_cube_ext import *
class S(InteractiveScene):
    def construct(self):
        apply_theme(self)
        s_trans = Sphere(radius=2).set_color(BLUE_C, opacity=0.4)
        m_trans = SurfaceMesh(s_trans)
        s_trans.deactivate_depth_test()

        s_opaque = Sphere(radius=1)
        m_opaque = SurfaceMesh(s_opaque)
        self.add(s_trans, m_trans, s_opaque, m_opaque)
"""
    mgl12 = [f for f in _findings(src) if f.rule == "MGL-12"]
    assert len(mgl12) == 1 and "m_trans" in mgl12[0].message


def test_mgl12_inline_opaque_sphere_mesh_passes_while_inner_deactivate_still_flags_mesh():
    src_inline_opaque = """
from manim_cube_ext import *
class S(InteractiveScene):
    def construct(self):
        apply_theme(self)
        s = Sphere(opacity=0.4).deactivate_depth_test()
        m = SurfaceMesh(s).deactivate_depth_test()
        m2 = SurfaceMesh(Sphere(opacity=1.0))
        self.add(s, m, m2, SurfaceMesh(Sphere(opacity=1.0)))
"""
    assert "MGL-12" not in _rules(src_inline_opaque)

    src_arg_deactivate = """
from manim_cube_ext import *
class S(InteractiveScene):
    def construct(self):
        apply_theme(self)
        s = Sphere(opacity=0.4)
        m = SurfaceMesh(s.deactivate_depth_test())
        self.add(s, m)
"""
    mgl12 = [f for f in _findings(src_arg_deactivate) if f.rule == "MGL-12"]
    assert len(mgl12) == 1 and "m" in mgl12[0].message


def test_mgl07_unicode_identifier_before_raw_and_nonraw_fstring():
    good = '''
from manim_cube_ext import *
class S(InteractiveScene):
    def construct(self):
        apply_theme(self)
        x = 2
        формула = styled_tex(rf"\\alpha + {x}")
        self.add(формула)
'''
    assert "MGL-07" not in _rules(good)

    bad = '''
from manim_cube_ext import *
class S(InteractiveScene):
    def construct(self):
        apply_theme(self)
        x = 2
        формула = styled_tex(f"\\alpha + {x}")
        self.add(формула)
'''
    assert "MGL-07" in _rules(bad)


def test_mgl06_preserves_tracking_on_in_place_rebind_and_clears_on_clear_updaters():
    still_ar = """
from manim_cube_ext import *
class S(InteractiveScene):
    def construct(self):
        apply_theme(self)
        d = always_redraw(Dot)
        d = d.scale(2)
        self.play(FadeIn(d))
        self.wait()
"""
    assert "MGL-06" in _rules(still_ar)

    cleared = """
from manim_cube_ext import *
class S(InteractiveScene):
    def construct(self):
        apply_theme(self)
        d = always_redraw(Dot)
        self.play(FadeIn(d.copy().clear_updaters()))
        self.wait()
"""
    assert "MGL-06" not in _rules(cleared)


def test_noqa_suppression_vgroup_backstroke_and_clutter_overload():
    src_noqa = """
from manim_cube_ext import *
class S(InteractiveScene):
    def construct(self):
        apply_theme(self)
        eq = Tex(R"x^2")  # noqa: MGL-10
        self.add(eq)
"""
    assert "MGL-10" not in _rules(src_noqa)

    src_vg = """
from manim_cube_ext import *
class S(InteractiveScene):
    def construct(self):
        apply_theme(self)
        a = Tex(R"a")
        b = Tex(R"b")
        grp = VGroup(a, b).set_backstroke(BLACK, 4)
        self.add(grp)
"""
    assert "MGL-10" not in _rules(src_vg)

    src_clutter = """
from manim_cube_ext import *
class S(InteractiveScene):
    def construct(self):
        apply_theme(self)
        d0, d1, d2, d3, d4, d5, d6, d7, d8, d9 = [Dot() for _ in range(10)]
        self.add(d0, d1, d2, d3, d4, d5, d6, d7, d8, d9)
        self.play(FadeIn(Dot()))
        self.play(FadeIn(Dot()))
        self.play(FadeIn(Dot()))
        self.play(FadeIn(Dot()))
        self.play(FadeIn(Dot()))
        self.wait(0.5)
"""
    found = _rules(src_clutter)
    assert "MGL-14" in found and "MGL-15" in found


def test_cli_json_and_strict_exit_codes(tmp_path: Path, capsys):
    clean_file = tmp_path / "clean.py"
    clean_file.write_text(CLEAN_SCENE, encoding="utf-8")
    assert linter.main([str(clean_file), "--strict", "--json"]) == 0
    payload = json.loads(capsys.readouterr().out)
    assert payload["errors"] == 0 and payload["warnings"] == 0

    warn_file = tmp_path / "warn.py"
    warn_file.write_text(
        "from manim_cube_ext import *\nclass S(InteractiveScene):\n    def construct(self):\n        self.add(Dot())\n",
        encoding="utf-8",
    )
    assert linter.main([str(warn_file)]) == 0
    assert linter.main([str(warn_file), "--strict"]) == 1
