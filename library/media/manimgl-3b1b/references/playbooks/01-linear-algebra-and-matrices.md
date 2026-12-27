# Playbook 01: Linear Algebra & Matrices (`ManimGL 1.7.2 wgpu`)

Distilled from all **16 Essence of Linear Algebra episodes** (`_2016/eola/chapter0..11`, `footnote`, `footnote2`, `_2018/cramer.py`) plus `_2021/matrix_exp.py` and `_2021/quick_eigen.py`, ported cleanly to **`InteractiveScene` + `NumberPlane` + `ApplyMatrix`** (zero retired `LinearTransformationScene` or `VectorScene`).

---

## 1. The EoLA Visual Contract

- **One overarching metaphor:** A matrix $A$ is a continuous linear deformation of space completely determined by where the basis vectors $\hat{\imath}$ and $\hat{\jmath}$ land.
- **Persistent semantic color lock (zero legend box):**
  - $\hat{\imath}$ & column 1 → `GREEN_C`
  - $\hat{\jmath}$ & column 2 → `RED_C`
  - $\hat{k}$ & column 3 (3D) → `BLUE_C`
  - Target vector $\vec{v}$ & unit square → `YELLOW`
  - Stationary ghost reference grid → `GREY_D` at `0.35–0.45` opacity
- **Background Ghost Reference (`_2016/eola/chapter3.py`):** Always keep a stationary faint copy of the original grid behind the deforming grid so before-and-after coordinates read in one glance.
- **Clutter caps:** Collapse dense vector fields to tip dots (`VectorsToDotsScene`), and in 3D turn off the full 3D grid to track only $\hat{\imath}, \hat{\jmath}, \hat{k}$ (`_2016/eola/footnote.py`).

---

## 2. Canonical `ApplyMatrix` + Unit Square Determinant Pattern

In `ManimGL 1.7.2`, `ApplyMatrix(M, group)` transforms `NumberPlane`, polygons, and arrows together in one GPU pass. Remember `Arrow`/`Vector` is a filled polygon (`thickness=`, `stroke_width=0`).

```python
import numpy as np
from manim_cube_ext import *

class BasisAndDeterminant(InteractiveScene):
    def construct(self):
        apply_theme(self, gradient=True)

        # Stationary ghost grid for instant coordinate reading
        bg_grid = NumberPlane(
            x_range=(-6, 6, 1), y_range=(-4, 4, 1),
            background_line_style={"stroke_color": GREY_D, "stroke_width": 1.0, "stroke_opacity": 0.35},
            axis_config={"stroke_color": GREY_C, "stroke_width": 1.5, "stroke_opacity": 0.45},
            faded_line_ratio=0,
        )
        grid = NumberPlane(
            x_range=(-6, 6, 1), y_range=(-4, 4, 1),
            background_line_style={"stroke_color": BLUE_E, "stroke_width": 1.5, "stroke_opacity": 0.65},
            faded_line_ratio=0,
        )
        unit_sq = Polygon(
            grid.c2p(0, 0), grid.c2p(1, 0), grid.c2p(1, 1), grid.c2p(0, 1),
            fill_color=YELLOW, fill_opacity=0.28, stroke_color=YELLOW, stroke_width=2.5,
        )
        i_hat = grid.get_vector([1, 0], color=GREEN_C)
        j_hat = grid.get_vector([0, 1], color=RED_C)
        transformable = VGroup(grid, unit_sq, i_hat, j_hat)

        M = np.array([[2.0, 1.0], [0.5, 1.5]])  # det = 2.5
        mat_eq = styled_tex(
            R"A = \begin{bmatrix} 2.0 & 1.0 \\ 0.5 & 1.5 \end{bmatrix}",
            t2c={"2.0": GREEN_C, "0.5": GREEN_C, "1.0": RED_C, "1.5": RED_C},
            font_size=42,
        ).to_corner(UL, buff=0.45)

        self.add(bg_grid)
        self.play(ShowCreation(grid), FadeIn(unit_sq), GrowArrow(i_hat), GrowArrow(j_hat), run_time=1.8)
        self.wait(0.8)
        self.play(ApplyMatrix(M, transformable), FadeIn(mat_eq, shift=0.2 * DOWN), run_time=2.8)
        self.wait(1.0)
```

### Signed Orientation & Negative Determinant (`det < 0`)
- When $\det(A) < 0$, $\hat{\jmath}$ flips to the right of $\hat{\imath}$ (orientation inversion). Highlight the flip cleanly by tinting the transformed `unit_sq` fill from `YELLOW` to `RED_B` during `ApplyMatrix`, or by showing the 2D cross-product parallelogram `Polygon(O, v, v + w, w)`.
- For **singular matrices ($\det = 0$)**, animate `ApplyMatrix` collapsing the entire plane onto a single bright line (`Column Space`) and reveal the collapsed zero-line (`Null Space`).

---

## 3. Eigenvectors, Span Lines & Matrix Composition

### Eigenvectors (`_2016/eola/chapter10.py` → `wgpu`)
Show **why** eigenvectors are rare by drawing 12–16 radial vectors with faint span lines:
1. Draw faint dashed span lines (`DashedLine`, `opacity = 0.25`) through each sample vector.
2. Apply `ApplyMatrix(M, sample_vectors)` (leaving span lines stationary!).
3. Every non-eigenvector visibly **gets knocked off its span line**; dim knocked vectors to `0.15` while illuminating the surviving eigenvectors (`YELLOW`) and displaying their scalar stretch $\lambda_i$ via `TransformFromCopy`.

### Composition Right-to-Left (`A B v`)
Animate `ApplyMatrix(B, transformable)` first, hold `0.8 s` so the viewer locks the intermediate landing spots of $\hat{\imath}, \hat{\jmath}$, then animate `ApplyMatrix(A, transformable)`. Pair with a color-coded matrix product `A B` where the columns of `B` fly through `A` via `TransformFromCopy`.

### Cramer's Rule & Duality (`_2018/cramer.py`, `_2016/eola/chapter7.py`)
- **Cramer:** Show coordinate $y$ as the signed area of the parallelogram spanned by $\hat{\imath}$ and $\vec{x}$ (`Area = 1 * y`); under $A$, every area scales by $\det(A)$, so $y = \operatorname{Area}(A\hat{\imath}, \vec{v}) / \det(A)$.
- **Dot-product duality:** Animate a `1×2` linear collapse of the 2D grid onto a 1D tilted number line (`u_hat` axis) — the landing spots of $\hat{\imath}$ and $\hat{\jmath}$ read directly as the dual vector coordinates $(u_x, u_y)$.

---

## 4. Matrix Formatting & Pitfalls in `1.7.2`

- Use `Matrix(M)` / `DecimalMatrix(M)` + `.add_background_to_entries()` (replaces legacy `add_background_rectangles_to_entries=True`).
- **`ApplyMatrix` vs shifted planes:** `ApplyMatrix(M, group)` transforms around `ORIGIN` and does **not** accept `about_point=`; for a shifted `NumberPlane`, call `group.animate.apply_matrix(M, about_point=origin)`.
- Always verify `grid.x_axis.get_unit_size() == grid.y_axis.get_unit_size()` (`NumberPlane` itself has no `.get_unit_size()` method) before showing perpendicular projections, rotations, or circles — skewed axes turn orthogonal eigenvectors or $90^\circ$ rotations into misleading ellipses!
- For nonlinear maps $f: \mathbb{R}^2 \to \mathbb{R}^2$, call `grid.prepare_for_nonlinear_transform(50)` before `ApplyPointwiseFunction(f, grid)`.
