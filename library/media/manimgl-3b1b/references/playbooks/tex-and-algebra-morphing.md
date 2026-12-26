# Playbook: TeX & Algebra Morphing (`ManimGL 1.7.2 wgpu`)

Algebra in 3Blue1Brown scenes never just "appears and vanishes." Every symbol carries a persistent color identity bound to geometry, morphs continuously from its predecessor, and keeps legible contrast over any curve or grid.

---

## 1. Authoring Clean `Tex` with Semantic Color (`t2c`) & Backstroke

Always use raw strings (`R"..."` / `r"..."`) and `styled_tex(...)` (from `manim_cube_ext`) or explicit `.set_backstroke(backstroke_color(), 4)`:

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

### Key 1.7.2 `Tex` / `TexText` Conventions
- **`Tex` vs `TexText`:** `Tex(R"...")` is math mode (replaces ManimCE's `MathTex`). `TexText(R"...")` is text mode supporting inline `$...$` math.
- **Compact unary minus:** ManimGL's default preamble defines `\minus` (`e^{\minus st}`), giving tighter kerning than binary `-`.
- **Norms:** Prefer `\lVert x \rVert` over `\| x \|` for consistent rendering in the worker TeX template.
- **Extra LaTeX packages:** Pass `additional_preamble=R"\usepackage{mathtools}"` when using `\xmapsto`, `\coloneqq`, etc. (`_2025/laplace/main_equations.py:709`).
- **Backstroke & whole-formula color hygiene:** Every `Tex` or `Text` that sits over axes, shaded areas, or curves MUST have `.set_backstroke(backstroke_color(), 4)` (done automatically by `styled_tex(...)`). Remember two verified 1.7.2 quirks:
  1. `set_backstroke` lives on `VMobject`/`VGroup`, not `Group`.
  2. Passing `color=TEAL_C` into `Tex(...)` / `styled_tex(...)` does **not** tint glyph fills when `t2c` is empty — always call `.set_fill(TEAL_C)` (or `.set_color(TEAL_C).set_backstroke(backstroke_color(), 4)`) or use `t2c={...}`!
- **Avoiding `dvisvgm` `\special` collisions with `t2c`:** When `use_labelled_svg=True` (default), `t2c` injects `\special` tags around matched keys. Never put double-braced `t2c` keys directly inside `\frac{{Q}{K}^T}` adjacent to `\!\left(` — use plain distinct single-letter keys (`"Q"`, `"K"`, `"V"`) with spaces inside `\frac{Q K^T}{\sqrt{d_k}}` and verify the decoded frame visually (a failed TeX compile can otherwise silently reuse a stale SVG!).
- **Part selection by substring or regex:**
  ```python
  eq["{s}"]                              # VGroup of matching spans
  eq.get_parts_by_tex("x")               # Substring selector
  eq.get_parts_by_tex(re.compile(r"k_\{\d\}"))
  ```
- **Isolating substrings for clean morphing:** Pass `isolate=[R"\alpha", R"x_k", R"\nabla f"]` to `Tex(...)` when LaTeX grouping would otherwise merge adjacent tokens into one SVG span.

---

## 2. Choosing the Right Algebraic Morph

Across `_2024.._2026`, Grant rarely replaces an equation with `FadeOut` + `FadeIn`. Pick the morph matching how symbols relate:

| Situation | Animation | When to Use |
|---|---|---|
| **Spawning a formula from geometry or another equation while keeping the source intact** | `TransformFromCopy(src, dst, path_arc=...)` | **Grant's #1 morph (`745` uses in 2024–2026).** Fly labels `(x, y)` and `d` directly into `(x, y, d)` (`_2024/inscribed_rect/loops.py:482-486`), or fly `f(t)` along `path_arc=-60 * DEG` into `F(s)` (`_2025/laplace/main_equations.py:786`). |
| **Algebraic rewrite / substitution / factoring of an existing equation** | `TransformMatchingTex(eq1, eq2, key_map=..., matched_keys=..., path_arc=...)` | Same equation evolving in place (`111` uses in 2024–2026). Explicitly remap renamed symbols via `key_map={R"\alpha_k": R"1 + \sqrt{2}"}` and anchor shared terms via `matched_keys=[R"x_k", R"\nabla f"]`. |
| **Prose / mixed text string edits** | `TransformMatchingStrings(txt1, txt2, key_map=...)` | Clean glyph-preserving edits on `Text` or `TexText` (`_2024/transformers/attention.py`). |
| **Structurally different forms (matrix ↔ symbol, word ↔ letter)** | `FadeTransform(src, dst)` | Cross-fades smoothly without ugly Bezier spaghetti when glyph topologies do not align (`244` uses in 2024–2026). |
| **Selective focus / dimming inside one equation** | `MoveToTarget(eq)` | Dim untouched terms to `0.25–0.35` opacity while keeping active terms at `1.0` and optionally calling `eq.target.space_out_submobjects(1.15)`. |

### `TransformMatchingTex` Verified Signature & Pattern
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
Note: `TransformMatchingTex` removes `eq1` and adds `eq2` at the end of the animation. Pass `mismatch_animation=FadeTransform` if unmatched symbols morph awkwardly.

### Flying Parts From Geometry Into Algebra (`TransformFromCopy`)
```python
# Exact pattern from _2024/inscribed_rect/loops.py:482-487
self.play(
    TransformFromCopy(coords[:4], coords_3d[:4], path_arc=20 * DEG),
    TransformFromCopy(d_label, coords_3d[4:6], path_arc=-20 * DEG),
    TransformFromCopy(coords[4:], coords_3d[6:], path_arc=20 * DEG),
    run_time=1.8,
)
```

---

## 3. Live Changing Numbers Inside `Tex`

Never rebuild an entire `Tex` object inside `always_redraw` just to animate a changing scalar (that spawns `pdflatex` + `dvisvgm` every frame!). Instead, embed a live `DecimalNumber` with `make_number_changeable`:

```python
t_tracker = ValueTracker(0.0)
readout = styled_tex(
    R"\int_0^{0.00} e^{\minus {t}}\,dt = 0.00",
    isolate=["0.00"],
    t2c=T2C,
    font_size=46,
)

# Pass isolate=["0.00"] so make_number_changeable replaces the exact placeholder spans
nums = readout.make_number_changeable("0.00", replace_all=True, num_decimal_places=2)
nums[0].f_always.set_value(t_tracker.get_value)
nums[1].f_always.set_value(lambda: 1.0 - math.exp(-t_tracker.get_value()))
```

### Live-Number Hygiene
- **Prevent horizontal jitter:** Pass `edge_to_fix=LEFT` (or `RIGHT` for right-aligned columns) to `DecimalNumber(...)` or `make_number_changeable(...)` so changing digit widths or minus signs do not bounce adjacent symbols.
- **Sign-aware styling:** Pass `include_sign=True` for signed weights/velocities (e.g. `2024/gpt/SoftMax.jpg`, `2024/attention/Masking.jpg`).
- **One-off value animation without a tracker:** `self.play(ChangeDecimalToValue(num, 3.14, run_time=1.5))` or `CountInFrom(Integer(12288), 0)` (`_2024/transformers/attention.py:106`).
- **Live brace readouts above terms** (`2025/colliding-blocks-v2/momentum-remains-constant.mp4`): attach `Brace(eq["v_1"], UP, buff=SMALL_BUFF)` and bind a `DecimalNumber` via `label.f_always.set_value(get_v1)` + `label.always.next_to(brace, UP, SMALL_BUFF)`.

---

## 4. TeX Cache Safety on `cloud-worker`

- **Stale DVI / SVG bug:** If a TeX compile fails mid-run or races with another render process, a cached SVG can become corrupted. Run renders sequentially (or via the serialized `manim-render` lock) and never manually delete another job's cache.
- **Keep LaTeX deterministic:** Avoid fragile custom macros; stick to standard `amsmath`/`amssymb` plus `additional_preamble` when a package like `mathtools` is genuinely needed.
