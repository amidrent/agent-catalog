# Playbook 03: Probability, Information Theory & Machine Learning (`ManimGL 1.7.2 wgpu`)

Distilled from **Bayes & Beta (`2019–2020`)**, **Wordle (`2022`)**, **Convolutions & CLT (`2022–2023`)**, **Neural Networks (`2017`)**, **Transformers & Attention (`2024`)**, **Entropy / Cross-Entropy / Arithmetic Coding (`2026`)**, and **RL Rollouts (`_2026/RL/rollouts.py`)**.

---

## 1. Probability as Area Before Formulas (Bayes, Odds & CLT)

### Bayes' Theorem via Unit Square (`SampleSpace` IS in `manimlib 1.7.2`!)
Never open with $P(H|E) = \frac{P(E|H)P(H)}{P(E)}$. Slice a unit square (`SampleSpace` in `manimlib/mobject/probability.py`, or explicit `Rectangle` geometry for full control):
1. Horizontal split by prior $P(H)$ (`BLUE_C`) vs $P(\neg H)$ (`TEAL_E`).
2. Vertical split inside each column by likelihoods $P(E|H)$ and $P(E|\neg H)$.
3. **Restrict to evidence $E$:** Dim the rejected bottom sub-rectangles to `opacity = 0.14` (`Dim-to-Context`) so the viewer sees *why* the denominator is the surviving bright area!
4. Morph surviving sub-areas via `TransformFromCopy` into $P(H|E) = \frac{\text{blue}}{\text{blue} + \text{teal}}$ (or Odds Form: $\text{Prior Odds} \times \text{Bayes Factor}$).

```python
# Exact verified SampleSpace usage (SampleSpaceScene was retired, SampleSpace stays!):
# divide_vertically cuts by vertical lines -> side-by-side columns (vertical_parts);
# divide_horizontally cuts by horizontal lines -> stacked rows (horizontal_parts).
space = SampleSpace(width=4.2, height=4.2)
space.divide_vertically([0.2, 0.8], colors=[BLUE_D, TEAL_E])
left_col, right_col = space.vertical_parts
left_col.divide_horizontally([0.85, 0.15], colors=[BLUE_C, GREY_E])
right_col.divide_horizontally([0.15, 0.85], colors=[TEAL_C, GREY_E])
# Dim non-evidence regions to reveal posterior visually:
self.play(
    left_col.horizontal_parts[1].animate.set_opacity(0.14),
    right_col.horizontal_parts[1].animate.set_opacity(0.14),
    run_time=1.4,
)
```

### Discrete Convolutions & CLT (`_2022/convolutions/`, `_2023/clt/`)
- **1D discrete convolution:** Flip the second row of outcomes (`DieFace` is built into `manimlib`!) and slide it across the first row; highlight aligned pairs summing to $s$ with one `YELLOW` `SurroundingRectangle`.
- **2D continuous convolution:** Switch to the joint density surface $f(x)g(y)$ sliced diagonally by $x + y = s$ (`_2023/convolutions2/diagonal_slices.py`).
- **Central Limit Theorem:** Center and normalize running sums as $(S_N - N\mu)/(\sigma\sqrt{N})$ and update histogram heights smoothly with `MoveToTarget` over fixed x-coordinates so convergence to the standard Gaussian bell is unmistakable.

---

## 2. Information Theory: Entropy Area, Wordle & Arithmetic Coding

### Expected Code Length & Entropy Area ($L = \sum p_i \ell_i \ge H(P)$, `_2026/cross_entropy/entropy.py`)
From `RobotEncodings` (`06:15–07:00`) and `cross_entropy` (`08:20–08:24`):
- Draw one contiguous bar chart of total width `1.0`: symbol $i$ owns **width $= p_i$** and **height $= \ell_i$** (its prefix-code length in bits; for dyadic probabilities $p_i = 2^{-\ell_i}$, integer code length $\ell_i$ equals ideal information content $-\log_2 p_i$ exactly).
- The total shaded area is literally the **expected code length** $L = \sum_i p_i \ell_i \ge H(P) = -\sum_i p_i \log_2 p_i$, with exact equality $L = H(P)$ **if and only if** $p_i = 2^{-\ell_i}$ for every symbol (and approached arbitrarily closely across symbol blocks via arithmetic coding)!
- **Synchronized Dual Highlighting:** Wrap `p_i` in the formula and the bar's horizontal width bracket in simultaneous `YELLOW` highlights, then swap to `\ell_i` / `-\log_2 q_i` and the vertical height bracket.
- **Wordle 243-Bar Scrubber (`_2022/wordle/scenes.py`):** Sort distribution bars descending; dim all `N - 1` inactive bars to `0.30` while 1 spotlight bar sits at `1.0` with an `ArrowTip` indicator and `edge_to_fix=UR` `DecimalNumber` readout.
- **Arithmetic Coding (`_2026/arithmetic_coding/`):** Partition `[0, 1]` by cumulative probabilities, then zoom seamlessly into the active sub-interval using `MoveToTarget` (guard live updaters with a boolean `is_renormalizing` flag during the zoom).

---

## 3. Neural Networks, Transformers & RL Rollouts

### Defeating 13,002-Parameter Visual Chaos (`_2017/nn/part1..3.py`)
1. **Cap-at-16 (`\vdots`):** Never draw >16 circles in a layer; place `\vdots` between top and bottom halves with an external brace showing the true dimension (`784`).
2. **Color = Sign, Opacity = Magnitude:** `GREEN_C` positive weights, `RED_B` negative weights; dim all non-target edges to `0.08` so only one neuron's fan-in glows (`Active Focus = 1`).
3. **Collapse-to-1 for Backprop Calculus (`SimplestNetworkExample`):** Drop to 4 neurons (1 per layer) to build the chain-rule dependency tree before introducing indices $j, k$.

### Transformer Self-Attention (`_2024/transformers/attention.py`)
- **Persistent `T2C` lock:** `Q = YELLOW`, `K = TEAL_C`, `V = RED_B`, updated embedding `\Delta\vec{E} = GREEN_C`.
- **Exact Python-computed Softmax (zero fake numbers!):** Compute `raw_scores`, apply causal mask ($-\infty$ for future keys $r > c$ in 3b1b's column-oriented $K$-row × $Q$-col layout), compute column-wise softmax in `float64`, and drive opacity directly from `interpolate(0.24, 1.0, rush_from(prob))`.
- **Generator expression gotcha:** Always pass `group_type=Group` (or materialize a list) when passing a generator of `FadeTransform(...)` into `LaggedStart`:
  ```python
  self.play(
      LaggedStart(
          (FadeTransform(a, b) for a, b in zip(raw_cells, prob_cells)),
          lag_ratio=0.03,
          group_type=Group,
      ),
      run_time=1.8,
  )
  ```
- **Avoid `\!\left(` `t2c` `\special` silent stale-SVG bug (verified on 1.7.2!):** Writing `\!\left(` before `\frac` with `t2c={"Q": YELLOW, "K": TEAL_C, "V": RED_B}` silently fails `pdflatex` and reuses the previous `.dvi`/`.svg`! Omit `\!` and write `\text{Attention}(Q, K, V) = \text{softmax}\left(\frac{Q K^T}{\sqrt{d_k}}\right) V` cleanly.

### RL / Outcome-Supervised Rollouts (`_2026/RL/rollouts.py`)
Spawn 15–25 random trajectory paths via `LaggedStartMap(ShowCreation, paths)` with `glow_dot` tips attached to `path.get_end()`; at termination, flash reward-hitting paths `GREEN_C` (`stroke_width=2.5`) while crashing failed paths to `WHITE` (`opacity=0.10`).
