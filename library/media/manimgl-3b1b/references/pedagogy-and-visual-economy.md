# Pedagogy & Visual Economy: The 12-Year 3Blue1Brown Contract (2015–2026)

Empirical visual-economy standard distilled from **100% of the 2015–2026 3Blue1Brown codebase** (`443` `.py` files, `7,381` `Scene` classes), `153` English `sentence_timings.json` files (`2015–2024`), and native video+audio inspection across **19 real episodes/clips (`2024–2026`)** synced to YouTube replay heatmaps (`heatmap = 1.00`).

Great mathematical animation is **subtractive clarity**: every extra gridline, legend box, or competing hue steals finite working memory from the single insight that matters right now.

---

## 1. Six Foundational Laws Forged in the Classic Era (`2015–2020`)

1. **Geometrization Before Symbolism:** Formulas never appear cold on a blank screen. The viewer first spends minutes *watching* a geometric action (a shearing grid, unrolled circle rings, a wrapped cosine wire, a sliced probability square); the equation crystallizes *out of* visible lengths and areas (`_2016/eola/chapter3.py`, `_2017/eoc/chapter1.py`, `_2018/fourier.py`, `_2019/bayes/part1.py`).
2. **Background Ghost Reference:** Whenever space deforms, keep a faint grey copy (`opacity = 0.25–0.40`) of the original grid behind the moving grid (`_2016/eola/chapter3.py`, `[04:41]`: *"keeping a copy of the original grid in the background"*). Before-and-after comparison happens instantly in one glance without taxing memory.
3. **Nudge-Before-Limit (`dx` as Tangible Sliver):** Introduce differentials as finite physical nudges (`2x dx + (dx)^2`, rectangle strips, 3 adjacent heat-rod nodes) before shrinking `dx → 0` (`_2017/eoc/chapter2..4.py`, `_2019/diffyq/part2`).
4. **Hard Complexity Cap (`Cap-at-16` / `Collapse-to-1`):** When facing 784 inputs and 13,002 weights (`_2017/nn/part1.py`), cap visible neurons at `16` with `\vdots`; for backprop intuition (`part3.py`), trace **1** example digit (`2`); for calculus formulas (`SimplestNetworkExample`), collapse the entire network to **4 neurons (1 per layer)** before restoring indices `j, k`.
5. **Duality as Plot Twist:** Reframe ugly algebraic computations as a clean geometric projection in a dual space (dot product as `1×2` projection in EoLA Ch.7, dual spanning trees for $V-E+F=2$, reflected mirrors vs straight ray in Colliding Blocks v1/v2, Möbius surface for inscribed rectangles).
6. **Breath Discipline (`self.wait()`):** Across `251` classic `.py` files, Grant calls `self.wait()` **`11,419` times** (median `1.0 s`, mean `1.55 s`, p90 `2.0 s`); across `_2024.._2026`, `4,848` calls (`66.2%` bare `1.0 s` NLE freeze handles). Ideas need silent landings.

---

## 2. Frame Density Budget (Three Hard Visual Economy Laws)

### Law 1 — Single Active Focus (`Active Focus ≤ 1`)
At any second, **only ONE semantic focal point** (or one tightly linked equation↔geometry pair) holds `100%` contrast. Everything else is absent or dimmed to **`15–35%` opacity**:
- `transformers 00:05–00:30`: in the 3-column `Generative | Pre-trained | Transformer` split, only the active column glows yellow; the other two dim to ~25%.
- `attention 06:17–06:25`: non-active words dim to ~20% on the exact spoken syllable of `"creature"`; in the 8×8 grid, seven non-active columns dim to ~18% while column 4 gets a crisp `YELLOW` border.
- `wordle` (`_2022/wordle/scenes.py`): across 243 probability bars, 242 dim to `0.35` while exactly 1 bar sits at `1.0` driving the active Wordle row.
- `hairy_ball 13:20–13:30`: right after the silent `"The proof"` card, Grant strips the 3D sphere down to **thin white wireframe + 3 grey axes + 1 blue dot `p` + 1 tiny red vector**.
- `entropy` (`RobotEncodings`, `06:15–07:00`): as incoming bits narrow candidate symbols, incompatible columns in the `p_i × l_i` area chart dim to ~20% in lockstep.

### Law 2 — Max Two Compositional Zones (and the Spotlight Multi-Panel Exception)
- **Default canvas = 1 or 2 zones:**
  - *Top + Bottom:* formula or probability ribbon above, geometric unpacking below (`attention 10:30`, `arithmetic_coding 12:00`).
  - *Left + Right:* geometry/cause on left (`~60%`), algebra/readout on right (`~36%`) (`grover 24:30`, `inscribed_rect 10:49`, `wordle`, `zeta`).
- **3–4 panel exception:** Never spawn 4 panels cold. In `laplace_what 14:02–14:45` and `DampedSpringSolutionsOnSPlane` (`08:00–08:45`), panels arrive sequentially as causal links; in `print_gallery 35:27–38:45`, 4 quadrants remain legible solely via **one bright yellow spotlight border + dimming the other 3 quadrants to ~40%**.

### Law 3 — Representation Upgrade Over Shrinking Text
When an accurate graphic clumps visually, **upgrade the representation instead of shrinking fonts**:
- Clumped 3D vectors near poles (`hairy_ball 10:43`) → `fibonacci_sphere` sampling + smooth white `StreamLines`.
- Dense grid of 16+ vectors (`eola/chapter2.py`) → collapse arrows to tip dots (`VectorsToDotsScene`), or drop 3D grids for basis vectors alone (`eola/footnote.py`).
- Cluttered decimal attention matrix (`attention 10:15`) → scaled translucent circles behind high entries so sparsity reads in `200 ms`.
- Translucent 3D self-intersection (`inscribed_rect 06:21`) → opaque shaded surface sliced by a clean clip plane.
- Percentage pies / cluttered charts (`AI_in_math :: CoreDiagrm`, `08:50`) → physical card scale (`Teaching` `2.0×` vs `0.7×` others) conveys proportion with zero numbers!

---

## 3. Object Lifecycle State Machine (Zero Orphaned Mobjects)

Every mobject placed on stage must have an explicit fate before the next beat arrives:

```text
Entry (strictly on mention)
  └──▶ Focal Role (100% contrast / semantic color / yellow spotlight)
         ├──▶ Dim-to-Context (15–35% opacity spatial memory, e.g., bg_grid, path_ghost)
         ├──▶ Demote-to-Corner (shrink to ~25–35% corner thumbnail, freeing ~80% canvas)
         ├──▶ Transform / Compress (TransformFromCopy / TransformMatchingTex / FadeTransform)
         └──▶ Ruthless Prune (FadeOut / remove_all_except the moment its job ends)
```

Verified lifecycle idioms:
- **`Demote-to-Corner`:** `transformers 22:45` (probability bar chart → bottom-left), `grover 25:08` ($\theta \approx 1/\sqrt{N}$ → top-right while dot-product algebra dies), `print_gallery 39:27` (entire 4-panel Escher pipeline → top-left thumbnail as `e^{c\ln(w)}` enters).
- **`Ephemeral Scaffolding`:** `colliding_blocks_v2 09:51–10:34` fades each red half-plane the instant it carves the phase arc; `linearity_of_expectations 03:20` crops all neighboring hexagons down to **1 circle inside 1 hexagon** before showing the pictographic ratio $p = \text{Area}(\bigcirc)/\text{Area}(\text{hex})$.
- **`Ruthless Hard-Reset`:** `colliding_blocks_v2 15:03` wipes grids and zig-zags before the inscribed-angle proof (leaving 1 circle, 3 dots, 2 chords); `2025_P6 09:04` deletes the 2D circles completely once the 3D `3×3×3` cube takes over.

---

## 4. Semantic Color Discipline (Color-as-Pointer, Zero Legend Boxes)

Lock **one `T2C` color map per scene** and cap chromatic hues to **`≤ 4` distinct semantic roles** plus neutral black/white/grey scaffolding:

| Role | ManimGL Palette (`3b1b` theme) | Cross-Era Empirical Bindings (`2015–2026`) |
|---|---|---|
| **Spotlight / Active Query / Parameter** | `YELLOW`, `GOLD_C` | Active vector $\vec{v}$ & unit square (EoLA), `Q` (`attention`), `s` (`laplace`), `|k>` (`grover`), active frame (`print_gallery`), signal $g(t)$ (`fourier`) |
| **Primary Math Object / Domain** | `BLUE_C`, `TEAL_C` | `K` (`attention`), `t` (`laplace`), positive wave crest (`holograms`), outer normals (`hairy_ball`), $z$-plane (`print_gallery`), `Compression` (`arithmetic_coding`) |
| **Counterpoint / Error / Negative / Constraint** | `RED_B`, `RED_C`, `MAROON_B` | $\hat{\jmath}$ (EoLA), `V` & $-\infty$ mask (`attention`), wave trough (`holograms`), velocity $v_1, v_2$ (`colliding_blocks`), negative flux (`hairy_ball`), `Loss` (`cross_entropy`), red strike-throughs |
| **Updated State / Target / Positive Gain** | `GREEN_C` | $\hat{\imath}$ (EoLA), updated $\vec{E}'_i$ (`attention`), growing answer bar `|1100>` (`grover`), `+1.000 L/s` flux (`hairy_ball`), winning RL paths (`RL/rollouts.py`), conflict-free holes (`WindmillTilings`) |
| **Secondary Dual (only when Blue+Yellow taken)** | `PINK`, `PURPLE_C` | Output matrix (`attention`), $w$-plane (`print_gallery`), model distribution $Q$ (`cross_entropy`) |

- **One-Shot 3-Bit Legend Encoding (`holograms 12:48–13:00`):** If a non-obvious visual encoding needs explanation, spend 12 seconds once (`up = blue`, `0.5 s` pause; `down = red-orange`, `0.5 s` pause; `zero = black`, `0.5 s` pause), then **delete the legend permanently**.
- **Synchronized Dual Highlighting (`cross_entropy 08:20–08:24`):** Wrap the formula symbol (`p_i` or `-\log_2 q_i`) and its geometric dimension (bar width or height) in simultaneous `YELLOW` highlight boxes so the eye links algebra ↔ geometry without prose.

---

## 5. The Five-Act Narrative Arc

1. **Hook / Tactile Mystery (`00:00–01:25`):** Physical reality (`holograms`, `hairy_ball`, `cross_entropy`), craft behind-the-scenes (`print_gallery`), destination teaser (`laplace_what`, `arithmetic_coding`), or spoiler-masked paradox (`colliding_blocks_v2`, `hairy_ball`).
2. **Forced 1D/2D Toy Reduction:** Drop immediately to 1 point source, 1 square, 4 neurons, an 8-word phrase, or a 2D slice.
3. **Visual Reframe (The Replay Peak):** Peel equal arcs off the phase circle, fold $[0,1]^2$ twice into a Möbius strip, unroll 1-pixel rings of Escher's painting, reflect the mirror world around a straight light ray, or prove divergence via a `1 L/s` water fountain.
4. **Algebra Grown From Geometry:** Morph terms directly out of visible geometric pieces (`attention` waits until min 11; `holograms` formal math waits until min 39; `print_gallery` `e^{c\ln(w)}` waits until min 39:29!).
5. **Epistemic Honesty & Equivalence Synthesis:** Explicitly stamp simplifications (`The Truth` vs `A Convenient Lie` in `transformers 12:38`; `(Wrong)` stamp in `hairy_ball 09:37`), embed *Pause & Ponder* beats (`print_gallery 36:31`), and close with equivalence synthesis (`inscribed_rect 25:42`, `colliding_blocks_v2 24:29`).
