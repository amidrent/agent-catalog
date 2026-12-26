# Pedagogy & Visual Economy: Beat Grammar and the Law of Zero Excess

Great mathematical animation is an exercise in **subtractive clarity**. Every pixel, gridline, label, and color channel competes for finite human working memory. Across 2024–2026 3Blue1Brown videos, the highest viewer replay peaks on YouTube (`heatmap = 1.00`) occur at the exact moments where a visual reframe makes an opaque algebraic formula suddenly obvious.

---

## 1. The Five-Act Beat Grammar (`captions` ↔ `video` ↔ `code`)

Every 3Blue1Brown scene or multi-scene arc follows a disciplined 5-beat pedagogical progression:

```text
1. HOOK          Pose a concrete, surprising question or visual paradox (5–25s)
                 └─ followed by a 1.5–4.5s silent breath / title settle
2. TOY CASE      Strip to the simplest 1D/2D instance (1 kg vs 1 kg, 2 words, 1 point source)
                 └─ build intuition before introducing symbols
3. VISUAL REFRAME Rotate/lift/remap the geometry so the answer becomes visually inevitable
                 └─ (this is consistently the YouTube replay peak!)
4. ALGEBRA AFTER Attach symbolic notation ONLY after the geometry is understood,
   GEOMETRY      color-locking each symbol to the exact geometric object it names
5. ZOOM-OUT      Scale up (100 kg, 10^6 kg, 12 multi-head planes, arbitrary smooth loop)
                 └─ let the pattern carry the generalization without extra prose
```

### Empirical Validation Against 2024–2026 Replay Peaks

| Episode | Toy Case | Visual Reframe (YouTube Replay Peak) | Algebra After Geometry |
|---|---|---|---|
| `attention` (`eMlx5fFNoYc`) | *"a fluffy blue creature roamed the verdant forest"* (`01:39`) | Query × Key dot-product attention grid with soft highlight discs (`06:32`, peak `1.00`; Value update `13:52`, `0.81`) | $\text{Attention}(Q,K,V)$ formula appears *after* the visual grid and masking demo |
| `holograms` (`EmKQsSDlaa4`) | Single point source + reference plane wave (`11:45`) | Reconstructing the simplest hologram via diffraction fringes (`25:03`, peak `1.00`) | Formal math section held until the final chapter (`38:27`) |
| `inscribed_rect` (`IQqtsm-bBRU`) | One planar loop + midpoint/distance pair $(x,y,d)$ (`03:04`) | Continuous 3D surface lift + Möbius strip map (`10:41`, peak `0.70`) | Topological non-orientability proof *after* watching the strip warp onto the mountain |
| `laplace_what` (`j0wJBEZdwLs`) | Driven oscillator & real exponential $e^{-st}$ (`01:16`) | Complex exponential spiral integration in the $s$-plane (`13:52`, peak `1.00`) | Formal $\int_0^\infty f(t)e^{-st}dt$ expanded term-by-term from vector averages |
| `grover` (`RQWpF2Gb-gU`) | Classical bits vs 2D state vector (`06:03`) | Two geometric reflections rotating state vector by $2\theta$ (`18:27`, peak `1.00`) | $\frac{\pi}{4}\sqrt{N}$ runtime derived from the angle geometry (`31:27`) |
| `hairy_ball` (`BHdbsHFs2P0`) | Combing hair swirl on a sphere (`00:00`) | Stereographic projection + single null point index (`13:03`, peak `1.00`) | Orientation & inside-out contradiction (`16:41–21:44`) |
| `print_gallery` (`ldxFjLJ3rVY`) | Recursive 256× straight Droste grid (`00:00`) | Complex logarithm unwrapping spiral into a tilted lattice (`39:02`, peak `1.00`) | $z \mapsto \exp(\alpha \log z)$ built step-by-step visually |

---

## 2. The Law of Zero Excess

### Active Focus Budget: `≤ 1–2` Semantic Foci per Beat
At any frame in a 3b1b scene, a viewer must be able to point to **one** primary focus (or one linked pair: e.g., geometry on left ↔ live equation on right). Everything else on screen must either be muted context (`opacity ≤ 0.35`) or absent.

Observed directly in official 2024–2025 frames:
- **`2024/attention/QueryKey.jpg`:** Out of 5 tokens on the left (`a`, `fluffy`, `blue`, `creature`, `roamed`), the 3 non-active tokens are dimmed to `~0.20` opacity; only `fluffy` and `blue` remain at `1.0` opacity with crisp `BLUE_B` boxes.
- **`2024/attention/DotProduct.jpg`:** In a dense 8×8 table of $\vec{K}_i \cdot \vec{Q}_j$ entries, only 3 cells (`K_2·Q_4`, `K_3·Q_4`, `K_7·Q_8`) carry large translucent grey highlight discs so the sparse dependency pops out in under 200 ms.
- **`2024/attention/DeltaE.jpg`:** Seven of eight columns are dimmed to `~0.20` opacity and cleared; only column 4 (`creature`) is outlined in thin `YELLOW`, and inside that column `0.00` weights are dimmed while `0.42 V_2 + 0.58 V_3` glow pure white.
- **`2025/colliding-blocks-v2/velocities-in-phase-space.mp4`:** The inactive momentum equation sits at `~0.20` opacity underneath the active bright-white energy equation — preserving spatial context without competing for attention.
- **`2024/inscribed-rect-v2/sudanese-band.mp4`:** Zero text, zero axes, zero title bar — just translucent grey-teal mesh + single coral-red boundary loop on pure black.

### The Object-Fate Contract (Zero Orphaned Mobjects)
Every mobject added to a scene must have an explicit **fate** when the beat advances:
1. **Dim into spatial memory:** `.animate.set_opacity(0.2)` or `path_ghost = path.copy().set_stroke(opacity=0.35)` (seen in `_2025/laplace/integration.py:645` and `avg_vects[-1].animate.set_fill(opacity=0.5)` at L756).
2. **Morph into the next concept:** `TransformFromCopy`, `TransformMatchingTex`, `MoveToTarget`, or `FadeTransform`.
3. **Park cleanly out of the focal zone:** shrink + move to a corner (`name_group.target.scale(0.5).to_edge(UP)` in `_2025/laplace/main_equations.py:706`).
4. **Exit cleanly:** `FadeOut(..., shift=...)` or `self.remove_all_except(...)`.

Never leave a stale annotation, highlight box, or intermediate helper lingering at 100% opacity once the scene moves on.

---

## 3. Semantic Color Discipline (Color = Mathematical Variable)

Treat color as a **global variable binding**, never as decoration:

| Role | Palette (`3b1b` theme) | Palette (`ink` / `paper`) | Rule |
|---|---|---|---|
| **Canvas / Backdrop** | `#000000` (or subtle `#0B0D12 → #1C212E` gradient) | `apply_theme(self)` tokens | Never high-saturation backgrounds; black maximizes luminous curve/text contrast |
| **Scaffolding (Axes, Grids, Dividers)** | `GREY_B`, `GREY_C`, `GREY_D` (`opacity 0.25–0.65`, `stroke_width 1–2`) | `pal["rule"]` / `pal["dim"]` | Scaffolding must recede behind math data |
| **Primary Variable / Object** | `BLUE_C` / `TEAL_C` | `pal["primary"]` / `pal["secondary"]` | Main curve, key vector, mass $m$, input $t$ |
| **Highlight / Active Query / Result** | `YELLOW` / `GOLD_C` | `pal["accent"]` / `pal["highlight"]` | Focal dot, active column frame, query $Q$, target $s$, $\Delta\vec{E}$ |
| **Contrast Role 1 (Negative / Constraint / Velocity)** | `RED_B` / `RED_C` / `MAROON_B` | `pal["negative"]` | Velocity $v$, mask $-\infty$, value $V$, boundary loop, warning/violation |
| **Contrast Role 2 (Optional 4th Variable)** | `GREEN_C` / `PURPLE_C` | `pal["positive"]` / `pal["purple"]` | Escape angle wedge, optimal point, output matrix $W_O$ |

### Color Binding Rules
- **Lock `t2c` once at scene top.** Share one `T2C` dictionary across every `Tex` / `styled_tex` in the scene, using **braced keys** (`{"{t}": BLUE, "{s}": YELLOW}`) so substrings inside `\text{...}` or `dt` never mis-color (`_2025/laplace/main_equations.py:702`).
- **Match formula color to geometry color pixel-for-pixel.** In `colliding-blocks-v2`, `v_1` and `v_2` are `RED` in the equations, `RED` on the velocity arrows, `RED` on the block readouts, and `RED` on the phase-space dot. In `attention`, $W_Q$/$\vec{Q}$ stay `YELLOW`, $W_K$/$\vec{K}$ stay `TEAL`, $W_V$/$\vec{V}$ stay `RED_B`, and $W_O$ stays `PURPLE_B` across the entire 26-minute video.
- **Encode magnitude via opacity or sign-split, not rainbows.** In `2024/gpt/SoftMax.jpg`, matrix weights use only two hues (coral-red for negative, teal-blue for positive); in `2024/attention/Masking.jpg`, normalized attention probabilities encode weight purely via white opacity (`interpolate(0.5, 1, rush_from(val))`) while masked entries are coral-red.
- **Cap chromatic hues at `≤ 4` distinct roles** (excluding white/grey/black). Five or more unrelated bright colors immediately signal AI slop.

---

## 4. Spatial Composition & Data-Ink Checklist

Before writing animation code, verify the static layout of every beat:
- **Safe margins:** Keep all text and geometry inside `FRAME_WIDTH - 1.2` (`~13.0` units wide) and `FRAME_HEIGHT - 0.8` (`~7.2` units tall) using `SMALL_BUFF`, `MED_SMALL_BUFF`, `MED_LARGE_BUFF`, and `.set_max_width(FRAME_WIDTH - 1.2)`.
- **No decorative chrome:** Omit heavy rounded cards, drop shadows, slide footers, or thick borders around titles. Titles float cleanly on black with `.set_backstroke(backstroke_color(), 4)` and `.fix_in_frame().set_z_index(10)` (or `make_header(...)`).
- **Two-zone split for Formula ↔ Geometry:** Place geometry on left/center (`~60–65%` width) and evolving algebra/readouts cleanly aligned on right or top-left with dedicated whitespace so labels never collide with moving curves.
- **Readability backstroke everywhere:** Every `Tex` or `Text` that can cross an axis, gridline, curve, or shaded fill MUST carry `.set_backstroke(backstroke_color(), 4)` (or be created with `styled_tex(...)`).
