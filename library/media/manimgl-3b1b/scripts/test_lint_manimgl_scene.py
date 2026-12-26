"""Pytest suite for lint_manimgl_scene.py covering all 15 rules (MGL-01..MGL-15)."""

from __future__ import annotations

import json
from pathlib import Path
import sys

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lint_manimgl_scene as linter


def _rules(src: str) -> set[str]:
    return {f.rule for f in linter.lint_source(src, "sample.py")}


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
    findings = linter.lint_source(CLEAN_SCENE, "clean.py")
    assert findings == [], f"Unexpected findings: {findings}"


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
            "from manim_cube_ext import *\nclass S(InteractiveScene):\n    def construct(self):\n        apply_theme(self)\n        self.move_camera(phi=1.0)\n        self.camera.frame.scale(2)\n",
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
            "from manim_cube_ext import *\nclass S(InteractiveScene):\n    def construct(self):\n        apply_theme(self)\n        d = Dot()\n        d.add_updater(lambda m: m.become(Dot()))\n",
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


def test_noqa_suppression_works():
    src = """
from manim_cube_ext import *
class S(InteractiveScene):
    def construct(self):
        apply_theme(self)
        eq = Tex(R"x^2")  # noqa: MGL-10
        self.add(eq)
"""
    assert "MGL-10" not in _rules(src)


def test_vgroup_backstroke_clears_mgl10():
    src = """
from manim_cube_ext import *
class S(InteractiveScene):
    def construct(self):
        apply_theme(self)
        a = Tex(R"a")
        b = Tex(R"b")
        grp = VGroup(a, b).set_backstroke(BLACK, 4)
        self.add(grp)
"""
    assert "MGL-10" not in _rules(src)


def test_five_consecutive_plays_and_clutter_overload():
    src = """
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
    found = _rules(src)
    assert "MGL-14" in found
    assert "MGL-15" in found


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
