"""An original dissection: the sliding roof. Render the three takes in order."""
from manim_cube_ext import *
from geometry import BASE, LEAN, BODY, WEDGE, SLIDE


def tile(points, color=BLUE_C):
    return Polygon(*[(x, y, 0) for x, y in points], color=color,
                   fill_opacity=0.82, stroke_width=3)


def question():
    return styled_tex(R"\text{More room?}", font_size=62).move_to(2.7 * UP)


def guides():
    return VGroup(*(DashedLine(LEFT * 5 + y * UP, RIGHT * 5 + y * UP,
                               color=GREY_B, stroke_width=2) for y in (-1.5, 1.5)))


class Lean(InteractiveScene):
    def construct(self):
        apply_theme(self, gradient=True)
        panel = tile(BASE)
        self.add(guides(), panel, question())
        self.play(Transform(panel, tile(LEAN)), run_time=3)
        self.wait(1)


class Dissect(InteractiveScene):
    def construct(self):
        apply_theme(self, gradient=True)
        chip = tile(WEDGE)
        self.add(guides(), tile(BODY), chip, question())
        self.play(Transform(chip, tile(WEDGE, GOLD_C)), run_time=2)
        self.wait(1)
        target = chip.copy().shift(SLIDE * RIGHT)
        self.play(Transform(chip, target, path_arc=-0.85), run_time=2.5)
        self.wait(1.5)


class Count(InteractiveScene):
    def construct(self):
        apply_theme(self, gradient=True)
        title = question()
        self.add(guides(), tile(BODY), tile(WEDGE, GOLD_C).shift(SLIDE * RIGHT), title)
        lines = VGroup(*(Line([x, -1.5, 0], [x, 1.5, 0]) for x in range(-1, 4)),
                       *(Line([-2, y, 0], [4, y, 0]) for y in (-0.5, 0.5)))
        lines.set_stroke(BLACK, 3)
        count = styled_tex(R"6 \times 3 = 18", font_size=66).move_to(title)
        self.play(ShowCreation(lines, time_span=(0, 1.8)),
                  FadeOut(title, time_span=(1.4, 1.8)),
                  FadeIn(count, time_span=(1.8, 2.5)), run_time=2.5)
        self.wait(1.5)
