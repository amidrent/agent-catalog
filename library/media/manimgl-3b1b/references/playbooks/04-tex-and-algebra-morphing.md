# Playbook 04: TeX & Algebra Morphing (`ManimGL 1.7.2 wgpu`)

Algebra in 3Blue1Brown scenes never just "appears and vanishes." Every symbol carries a persistent color identity bound to geometry, morphs continuously from its predecessor, and keeps legible contrast over any curve or grid.

---

## 1. Authoring Clean `Tex` with Semantic Color (`t2c`) & Backstroke

Always use raw strings (`R"..."` / `r"..."` / `Rf"..."`) and `styled_tex(...)` (from `manim_cube_ext`) or explicit `.set_backstroke(backstroke_color(), 4)`:

```python
from manim_cube_ext import *

# Lock ONE semantic color map per scene using braced keys so substrings
# inside \text{} or dt never get mis-colored (_2025/laplace/main_equations.py:702).
T2C = {
    "{t}": BLUE_C,
    "{s}": YELLOW,
    "{Q}": YELLOW,
    "{K}": TEAL_C,
    "{V}": RED_B,
}

eq = styled_tex(
    R"F({s}) = \int_0^\infty f({t}) e^{\minus {s}{t}} \, dt",
    t2c=T2C,
    font_size=50,
)
eq.set_max_width(FRAME_WIDTH - 1.2)
```

### Verified 1.7.2 `Tex` / `TexText` Conventions & Quirks
- **`Tex` vs `TexText` vs `Text`:** `Tex(R"...")` is math mode (replaces ManimCE's `MathTex`, which does NOT exist!). `TexText(R"...")` is text mode supporting inline `$...$` math. `Text("...")` uses Pango (instant render, zero `pdflatex` invocation).
- **Compact unary minus & norms:** Default ManimGL preamble defines `\minus` (`e^{\minus st}`) for tighter kerning; prefer `\lVert x \rVert` over `\| x \|`.
- **Extra LaTeX packages:** Pass `additional_preamble=R"\usepackage{mathtools}"` for `\xmapsto`, `\coloneqq`, etc. (`_2025/laplace/main_equations.py:709`).
- **Whole-formula tint quirk (verified in 1.7.2!):** Passing `color=TEAL_C` directly to `Tex(...)` / `styled_tex(...)` leaves glyph fills white when `t2c` is empty! Always call `.set_fill(TEAL_C)` (preserving the backstroke) or pass `t2c={...}`.
- **`set_backstroke` lives on `VMobject`/`VGroup`, NOT `Group`:** Never call `.set_backstroke(...)` on a mixed `Group` containing `TrueDot`/`GlowDot`/`ImageMobject`; apply it to each `Tex`/`Text`/`VGroup` individually.
- **`dvisvgm` `\special` collision trap (verified in 1.7.2!):** When `use_labelled_svg=True` (default), `t2c` injects `\special` tags around matched keys. Putting `\!` directly before `\left(` (e.g., `\text{softmax}\!\left(\frac{Q K^T}{\sqrt{d_k}}\right)`) or double-braced keys (`\frac{{Q}{K}^T}`) can silently fail `pdflatex` and **reuse the previous cached SVG without raising an exception**! Omit `\!` before `\left(`, use clean spaced single-letter keys (`"Q"`, `"K"`, `"V"`), and ALWAYS inspect rendered frames visually.
- **Part selection & isolation:** Use `eq["{s}"]`, `eq.get_parts_by_tex("x")`, or `isolate=[R"\alpha", R"x_k", R"\nabla f"]` whenever LaTeX grouping would otherwise fuse adjacent tokens into one SVG span.

---

## 2. Choosing the Right Algebraic Morph

Across `_2024.._2026`, Grant avoids blunt `FadeOut(eq1)` + `FadeIn(eq2)` (`MGL-15` violation). Pick the morph matching how symbols relate:

| Situation | Animation | Canon Usage (`2024–2026`) |
|---|---|---|
| **Spawning algebra from geometry while keeping the source intact** | `TransformFromCopy(src, dst, path_arc=...)` | **#1 morph (`745` uses):** fly `(x, y)` and `d` directly into `(x, y, d)` (`inscribed_rect/loops.py:482`), or `f(t)` along `path_arc=-60*DEG` into `F(s)` (`laplace/main_equations.py:786`). |
| **Algebraic rewrite / substitution / factoring in place** | `TransformMatchingTex(eq1, eq2, key_map=..., matched_keys=..., path_arc=...)` | **111 uses:** explicitly remap renamed tokens via `key_map` and anchor shared terms via `matched_keys`. |
| **Prose / mixed text string edits** | `TransformMatchingStrings(txt1, txt2, key_map=...)` | Clean glyph-preserving acronym/phrase expansion (`GPT` → `Generative Pre-trained Transformer`). |
| **Structurally different forms (matrix ↔ symbol, word ↔ glyph)** | `FadeTransform(src, dst)` | **244 uses:** clean cross-fade without Bezier spaghetti when topologies diverge. |
| **Selective focus / dimming inside one equation** | `MoveToTarget(eq)` | Dim untouched terms to `0.25–0.35` while keeping active terms at `1.0`. |

### `TransformMatchingTex` Pattern
```python
eq1 = styled_tex(R"x_{k+1} = x_k - \alpha_k \nabla f(x_k)", t2c=T2C, font_size=48)
eq2 = styled_tex(R"x_{k+1} = x_k - \frac{1 + \sqrt{2}}{L} \nabla f(x_k)", t2c=T2C, font_size=48)
eq2.move_to(eq1)

self.play(
    TransformMatchingTex(
        eq1, eq2,
        matched_keys=[R"x_{k+1}", R"x_k", R"\nabla f(x_k)"],
        key_map={R"\alpha_k": R"\frac{1 + \sqrt{2}}{L}"},
        path_arc=25 * DEG,
        run_time=1.6,
    )
)
self.wait(0.8)
```
Note: `TransformMatchingTex` removes `eq1` and adds `eq2` at completion; pass `mismatch_animation=FadeTransform` if unmatched symbols morph awkwardly.

---

## 3. Live Changing Numbers Inside `Tex` (Zero Per-Frame `pdflatex`)

Never rebuild a `Tex` inside `always_redraw` just to animate a changing scalar. Embed live `DecimalNumber` instances via `make_number_changeable`:

```python
t_tracker = ValueTracker(0.0)
readout = styled_tex(
    R"\int_0^{0.00} e^{\minus {t}}\,dt = 0.00",
    isolate=["0.00"],
    t2c=T2C,
    font_size=46,
)
nums = readout.make_number_changeable("0.00", replace_all=True, num_decimal_places=2)
nums[0].f_always.set_value(t_tracker.get_value)
nums[1].f_always.set_value(lambda: 1.0 - math.exp(-t_tracker.get_value()))
```

- **Zero horizontal jitter:** Pass `edge_to_fix=LEFT` (or `UR` for right-aligned columns, `_2022/wordle/scenes.py`) so changing digit widths or minus signs do not bounce neighbors.
- **Signed weights / velocities:** Pass `include_sign=True`.
- **One-off counters:** `ChangeDecimalToValue(num, 3.14, run_time=1.5)` or `CountInFrom(Integer(12288), 0)`.
- **Live brace readouts:** Attach `Brace(eq["v_1"], UP, buff=SMALL_BUFF)` and bind `label.f_always.set_value(get_v1)` + `label.always.next_to(brace, UP, SMALL_BUFF)`.
- **Never `TransformFromCopy` an entire `Tex` mutated by `make_number_changeable`:** `DecimalNumber` replaces submobjects with a mismatched `StructuredArray` point layout (`ValueError: operands could not be broadcast together`). Clear updaters and use `FadeTransform(src.copy().clear_updaters(), dst)` or `TransformFromCopy` from a static `Tex` instead.
- **TeX cache safety:** Run `manim-cube` renders sequentially so parallel `pdflatex`/`dvisvgm` writes never corrupt cached SVGs.
