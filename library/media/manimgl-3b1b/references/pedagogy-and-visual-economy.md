# Pedagogy & Visual Economy: Beat Grammar and the Law of Zero Excess

Empirical visual-economy contract audited across **12/12 real 2024–2026 3Blue1Brown videos** and synced to YouTube replay heatmaps (`heatmap = 1.00`) and ManimGL source scenes. Great mathematical animation is **subtractive clarity**: every extra gridline, legend box, or competing color steals finite working memory.

---

## 1. Frame Density Budget (Three Hard Laws)

### Law 1 — Single Active Focus (`Active Focus = 1`)
At any second of video, **only ONE semantic focal point** (or one tightly linked formula↔geometry pair) holds `100%` contrast. Everything else is either absent or dimmed to **`15–35%` opacity**:
- `transformers 00:05–00:30`: in the 3-column `Generative | Pre-trained | Transformer` breakdown, only the active column glows yellow while the other two dim to ~25%.
- `attention 06:17–06:25` (`QueryKey.jpg`) & `DeltaE.jpg`: non-active words dim to ~20% on the exact spoken syllable of `"creature"`; in the 8×8 grid, seven non-active columns dim to ~18% while only column 4 is outlined in thin `YELLOW`.
- `hairy_ball 22:46–23:03`: when zooming onto local flux through one surface patch, the entire sphere and other normals fade to a ~15% ghost wireframe, leaving one grey patch with 9 arrows and a single `Flux` readout.
- `hairy_ball 13:20–13:30`: right after `"The proof"`, Grant strips the patterned 3D sphere down to **thin white wireframe + 3 grey axes + 1 blue dot `p` + 1 tiny red vector**.

### Law 2 — Max Two Compositional Zones (and the Spotlight 4-Panel Exception)
- **Standard canvas = 1 or 2 zones:**
  - *Top + Bottom:* formula on top, geometric unpacking below (`attention 10:30`, `arithmetic_coding 12:00` nested interval ribbon + probability histogram).
  - *Left + Right:* geometry/cause on left (`~60%`), algebra/readout on right (`~36%`) (`grover 24:30`, `inscribed_rect 10:49` plain loop ↔ `[0,1]` slider, `print_gallery 25:56`).
- **3–4 panel exception:** Never spawn 4 panels cold. In `laplace_what 14:02–14:45`, the screen begins with 2 planes and births the 3rd only when vector summation begins (`14:43`). In `print_gallery 35:27–36:35` & `38:45`, the 4-panel pipeline stays legible solely via **one bright yellow spotlight border + dimming the other 3 quadrants to ~40%**.

### Law 3 — Representation Upgrade Over Shrinking Text
When an accurate visualization clumps visually, **switch representations instead of shrinking fonts**:
- `hairy_ball 10:43–10:58`: discrete arrows crowd near the North Pole → Grant switches directly to smooth white `StreamLines`.
- `inscribed_rect 06:21–06:28`: translucent 3D self-intersection is hard to parse → switches to an opaque shaded surface sliced by a horizontal cross-section plane.
- `attention 10:15` (`DotProduct.jpg`): dense decimal grid → scaled translucent circles behind high-attention entries so sparsity reads in 200 ms.

---

## 2. Object Lifecycle State Machine (Zero Orphaned Mobjects)

Every mobject added to a scene must have an explicit fate before the next beat enters:

```text
Entry (strictly on mention)
  └──▶ Focal Role (100% contrast / semantic color / yellow spotlight)
         ├──▶ Dim-to-Context (15–35% opacity spatial memory, e.g., path_ghost)
         ├──▶ Demote-to-Corner (shrink to corner thumbnail, freeing ~80% canvas)
         ├──▶ Transform / Compress (TransformFromCopy / TransformMatchingTex / FadeTransform)
         └──▶ Ruthless Prune (FadeOut / remove_all_except the moment its job ends)
```

Verified lifecycle idioms:
- **`Demote-to-Corner`:** `transformers 22:45` shrinks the probability bar chart to bottom-left; `grover 25:08` parks $\theta \approx 1/\sqrt{N}$ in top-right while deleting dot-product algebra; `print_gallery 39:27` shrinks the entire 4-panel Escher pipeline into a top-left corner thumbnail as `e^{c\ln(w)}` appears.
- **`Ephemeral Scaffolding`:** `attention 04:33–04:39` dissolves the DALL-E creature image after 6 s before token frames enter; `colliding_blocks_v2 09:51–10:34` fades out each red half-plane the instant it carves the phase-circle arc; `cross_entropy 05:51` blacks out the lunar rovers right before computing `2.625 bits`.
- **`Ruthless Hard-Reset`:** `colliding_blocks_v2 15:03` wipes grids and zig-zags before proving the inscribed-angle theorem (leaving 1 circle, 3 dots, 2 chords); `grover 25:44` dissolves the left amplitude column so the second reflection sits on a spotless 2D circle.

---

## 3. Semantic Color Discipline (Color-as-Pointer, Zero Legend Boxes)

Lock one `T2C` color map per scene (using distinct or braced keys so substrings inside `\text{}` never mis-color) and keep chromatic hues to **`≤ 4` distinct roles** plus neutral black/white/grey scaffolding:

| Role | ManimGL Palette (`3b1b` theme) | Empirical Cross-Episode Bindings |
|---|---|---|
| **Spotlight / Active Query / Key Parameter** | `YELLOW`, `GOLD_C` | Active column (`transformers`), `Q` (`attention`), `|k>` (`grover`), `s` (`laplace_what`), quadrant frame (`print_gallery`), target precision (`arithmetic_coding 15:07`) |
| **Primary Math Object / Domain** | `BLUE_C`, `TEAL_C` | `K` (`attention`), `|Q>`/`|b>` (`grover`), `t` (`laplace_what`), positive wave crest (`holograms`), outer normals (`hairy_ball`), $z$-plane (`print_gallery`), `Compression` (`arithmetic_coding`) |
| **Counterpoint / Error / Negative / Boundary** | `RED_B`, `RED_C`, `MAROON_B` | `V` & $-\infty$ mask (`attention`), wave trough (`holograms`), diagonal fold (`inscribed_rect`), velocity $v_1, v_2$ (`colliding_blocks_v2`), negative flux (`hairy_ball`), `Loss` (`cross_entropy`), red strike-throughs |
| **Updated State / Target / Positive Gain** | `GREEN_C` | Updated $\vec{E}'_i$ (`attention`), growing answer bar `|1100>` (`grover`), positive flux `+1.000 L/s` (`hairy_ball`), target distribution $P$ (`cross_entropy`) |
| **Dual / Secondary Entity (only when Blue+Yellow taken)** | `PINK`, `PURPLE_C` | `Output matrix` (`attention`), $w$-plane (`print_gallery`), model distribution $Q$ (`cross_entropy`) |

### Two High-Impact Binding Techniques
- **One-Shot 3-Bit Legend Encoding (`holograms 12:48–13:00`):** When a visual color mapping is non-obvious, dedicate 12 seconds once (1 arrow up = blue, 0.5 s pause; down = red-orange, 0.5 s pause; zero = black, 0.5 s pause), then remove the legend permanently.
- **Synchronized Dual Highlighting (`cross_entropy 08:20–08:24`):** Wrap the formula term (`p_i` or `-\log_2 q_i`) and its geometric counterpart (bar width `[p_1..p_n]` or y-axis height) in simultaneous `YELLOW` highlight boxes so the eye links symbol ↔ geometry without reading prose.

---

## 4. The Five-Act Narrative Arc (Algebra Strictly AFTER Geometry)

Every 2024–2026 essay follows five steps (and YouTube replay heatmaps consistently peak at Act 3):

1. **Hook / Tactile Mystery (`00:00–01:25`):** Physical reality (`holograms`, `hairy_ball`, `cross_entropy`), craft behind-the-scenes (`print_gallery`), hypnotic destination teaser (`laplace_what`, `arithmetic_coding`), or spoiler-masked paradox (`hairy_ball ???`, `colliding_blocks_v2 Unsolved`).
2. **Forced 1D/2D Toy Reduction:** Drop immediately to 1 point source (`holograms 12:06`), an 8-word phrase (`attention 04:29`: *"a fluffy blue creature roamed the verdant forest"*), real line $e^x$ (`print_gallery 22:08`), 2D circle slice (`hairy_ball 09:46`), or 1D bar scale (`cross_entropy 16:04`).
3. **Visual Reframe (The Replay Peak):** Peel equal arcs off the phase circle (`colliding_blocks_v2 14:47`, peak `23:14`), fold the $[0,1]^2$ square along $x=y$ twice (`inscribed_rect 14:53`, peak `10:41`), unroll 1-pixel rings of Escher's painting (`print_gallery 26:40`, peak `39:02`), or prove divergence via a `1 L/s` water fountain (`hairy_ball 22:03`, peak `13:03`).
4. **Algebra Grown From Geometry:** Grow terms directly from already-visible geometry (`attention` formula held until minute 11; `holograms` formal math held until minute 39; `cross_entropy 05:56` grows $\frac{1}{8}\cdot 1 + \dots$ directly atop rectangle roofs before morphing to $p_i, q_i$; `transformers 23:11` asks consent before opening the Softmax black box).
5. **Epistemic Honesty & Synthesis:** Explicitly label simplifications (`The Truth` vs `A Convenient Lie` split-screen in `transformers 12:38`; `(Wrong)` stamp in `hairy_ball 09:37`), embed thinker pauses (`print_gallery 36:31 Exercise`), and close with equivalence synthesis (`inscribed_rect 25:42` 5 Möbius models; `colliding_blocks_v2 24:29` 4-node isomorphism graph).

---

## 5. Ten-Point Fail-Closed "Zero Excess" Gate (Before Every Render)

1. **Single focus:** Exactly `1` focal element at `100%` contrast per beat; secondary context dimmed `≤ 0.35`.
2. **Zero orphans:** Every finished mobject is dimmed, demoted to a corner, morphed, or faded out before the next enters.
3. **Dual-background discipline:** Live math on `#000000` (or subtle `apply_theme` gradient); recaps/meta-cards on charcoal `#1A1A1A`.
4. **Legend-free color lock:** One persistent `T2C` map across equations and visuals (`≤ 4` chromatic hues); `YELLOW` = spotlight, `RED` = negation/constraint/error.
5. **Algebra after geometry:** No cold equations dumped before visual intuition is earned.
6. **1D/2D toy first:** Preceding any high-D or 3D structure with a concrete low-D slice.
7. **Breathing pauses & stillness:** `0.6–1.5 s` silence after reveals; zero camera jitter during comparative reading holds.
8. **Motivated camera only:** Move `self.frame` solely to preserve spatial identity (2D↔3D, cause→effect pan, zoom); otherwise hard cut.
9. **Safe margins & backstroke:** All text inside `FRAME_WIDTH - 1.2`, `.set_backstroke(backstroke_color(), 4)` on every `Tex`/`Text`, HUD pinned via `.fix_in_frame().set_z_index(10)`.
10. **Clump test:** If labels or arrows collide on zoom, upgrade the representation (arrows → streamlines, decimals → scaled circles, shell → slice) instead of shrinking font size.
