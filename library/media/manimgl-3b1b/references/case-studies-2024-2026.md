# Case Studies 2024–2026: Ten 3Blue1Brown Masterpieces Synced Across Video, Audio, Script & Code

Every case study below synchronizes three primary artifacts:
1. **Real 2024–2026 video + audio craft** (YouTube ID, exact timestamps `MM:SS`, replay peak, observed narration/silence/music/editing mechanics from the 12 full downloaded episodes + 23 official website MP4 clips).
2. **Original `3b1b/videos` engineering** (exact file path, class name, and line range from `_2024.._2026`).
3. **Clean `manim-cube` (`ManimGL 1.7.2 wgpu`) idiom** stripped of all private `custom/` dependencies and local paths.

---

## 1. Attention in Transformers (`_2024/transformers/attention.py`)
- **Video & Audio (`eMlx5fFNoYc`, 26:09):** Delayed silent aperture logo at `00:21.5–00:25` (`3.5 s` silence). At `06:17–06:25` (replay peak `06:32`, `1.00`), non-active tokens dim to ~20% on the exact spoken syllable of `"creature"`, then `"fluffy"` and `"blue"` light up on cue; a `~1.0 s` pause at `06:28` lets the speech bubble morph into the 128D `Query` vector before zooming tight onto $\vec{E}_4 \downarrow W_Q \to \vec{Q}_4$ (`06:55`). At `09:58–10:00`, `2.0 s` of pure silence accompanies the 35°-tilted Softmax column sweep; formal $\text{Attention}(Q,K,V)$ waits until minute 11 (`10:18`).
- **Source:** `_2024/transformers/attention.py` (`AttentionPatterns` L10–L230, `ShowMasking` L2169–L2256).
- **Clean `manim-cube` idiom (Causal Masking + Opacity-Encoded Softmax + `group_type=Group`):**
  ```python
  for idx, dec in enumerate(norm_values):
      r, c = divmod(idx, n)
      if r > c:
          dec.set_fill(RED_B, opacity=0.60)
      else:
          dec.set_fill(WHITE, opacity=interpolate(0.26, 1.0, rush_from(dec.get_value())))
  self.play(LaggedStart((FadeTransform(a, b) for a, b in zip(raw, norm_values)), lag_ratio=0.03, group_type=Group))
  ```

---

## 2. Holograms & Wave Diffraction (`_2024/holograms/diffraction.py` + `diffraction.wgsl`)
- **Video & Audio (`EmKQsSDlaa4`, 46:23):** Opens with live optical-table match-cut into 3D Manim (`00:15–00:19`). Uses a **one-shot 3-bit color legend** (`12:48–13:00`: blue up, red-orange down, black zero with `0.5–0.7 s` micro-pauses). At `24:47–25:25` (replay peak `25:03`, `1.00`), color-locked $d\sin(\theta) = n\lambda$ floats above live glass-grating and CD footage before zooming out into a 4-card dependency roadmap (`25:15`, non-active cards dimmed ~15%) and cutting into a green Fresnel zone plate with rising synth swell. Formal complex phasor math waits until `38:27` over calm solo piano.
- **Source:** `_2024/holograms/diffraction.py` (`LightWaveSlice` L41–L198) + `_2024/holograms/diffraction.wgsl` (L1–L87).
- **Clean `manim-cube` idiom (Custom WGSL Shader + Clock Preservation):**
  - Uses `shader_file = str(Path(__file__).with_suffix(".wgsl"))`, `uniform_block_dtype(*COMMON_UNIFORMS, ..., ("point_sources", 4, 32))`, and `#INSERT mobject_uniforms.wgsl` / `frame_uniforms.wgsl` / `clip_test.wgsl`.
  - Overrides `interpolate()` to save/restore `self.uniforms["time"]` so fading or moving the slice never freezes wave propagation.

---

## 3. Inscribed Rectangle & Möbius Strip Topology (`_2024/inscribed_rect/loops.py`)
- **Video & Audio (`IQqtsm-bBRU`, 27:25):** Red strike-through reframes `~~square~~ rectangle` at `00:39`. Continuous 2D→3D camera tilt (`05:35–05:38`, `phi=0° → 79°`, zero hard cut) lifts `(x, y)` and `d` via `TransformFromCopy` into `(x, y, d)`; `1.0 s` silent breath on the self-intersection zoom (`06:44`). At `10:27–10:59` (replay peak `10:41`, `0.70`), a live 3-node commutative storyboard strips straight down to a minimal loop ↔ `[0.0, 1.0]` slider; at `14:53`, the square folds diagonally *twice* so orientation is verified by eye. Official `sudanese-band.mp4` runs 36 s with zero text — pure teal mesh + coral-red boundary on black.
- **Source:** `_2024/inscribed_rect/loops.py` (`ShowTheSurface` L423–L620, `MapTheStripOntoTheSurface` L1838–L2050, `SudaneseBand` L2110–L2154).
- **Clean `manim-cube` idiom (Continuous 2D→3D Lift + Comet Trace):**
  ```python
  tail = TracingTail(top_dot, time_traced=4.0, stroke_color=BLUE_C, stroke_width=(0, 5))
  path = TracedPath(top_dot.get_center, stroke_color=BLUE_C, stroke_width=1.2)
  self.add(path, tail)
  self.play(
      self.frame.animate.reorient(-25, 76, 0, (0, 0, 1.2), 5.5),
      TransformFromCopy(mid_dot, top_dot, suspend_mobject_updating=True),
      run_time=3.5,
  )
  ```

---

## 4. Laplace Transform & Complex Integration (`_2025/laplace/main_equations.py` & `integration.py`)
- **Video & Audio (`j0wJBEZdwLs`, 34:40):** Opens with 14 s cold pole-landscape teaser → `2.5 s` silent aperture logo (`00:15–00:17.5`). Lowest narration cadence (`181.4 WPM`) with `F(s) = \int_0^\infty f(t)e^{-st}dt` held until `07:26` in pre-taught colors (`s=YELLOW`, `t=BLUE`). At `13:25–14:10` (replay peak `13:52`, `1.00`), glowing curve samples flatten horizontally to prove area = average height, then **the camera pans smoothly right (`13:59–14:03`)** on a crisp two-note piano turnaround — sliding the real integral off left while bringing the complex $s$-plane and $e^{-st}$ spiral in from right without a hard cut!
- **Source:** `_2025/laplace/main_equations.py` (`IntroduceTransform` L672–L820) and `_2025/laplace/integration.py` (`IntegrateComplexExponential` L579–L780).
- **Clean `manim-cube` idiom (Braced `t2c` + `ComplexValueTracker` + Ghost Trace):**
  ```python
  T2C = {"{t}": BLUE_C, "{s}": YELLOW}
  s_tracker = ComplexValueTracker(0.2 + 1j)
  path = always_redraw(lambda: plane.get_parametric_curve(
      lambda t: (np.exp(-s_tracker.get_value() * t).real, np.exp(-s_tracker.get_value() * t).imag),
      t_range=(0, 12, 0.05),
  ).set_stroke(MAROON_B, 3))
  self.play(ShowCreation(path, suspend_mobject_updating=True), run_time=3, rate_func=linear)
  path.suspend_updating()
  ghost = path.copy().set_stroke(opacity=0.35)
  self.remove(path); self.add(ghost)
  ```

---

## 5. Grover's Algorithm & Quantum State Vectors (`_2025/grover/state_vectors.py`)
- **Video & Audio (`RQWpF2Gb-gU`, 36:54):** At `18:10–18:55` (replay peak `18:27`, `1.00`), zooms out from 7 rows of a 32-amplitude vector until all entries turn grey (*"effectively invisible"*), slides right for the 3D ghost-trailed state rotation, then drops into a **`~3.6 s` silent chapter reveal (`18:36–18:40`)** where the inset circle expands full-screen under `Grover's Algorithm` as Vincent Rubinetti's rhythmic piano theme swells into the foreground! At `25:08`, $\theta \approx 1/\sqrt{N}$ demotes to top-right while algebra vanishes; at `34:06–34:26`, diegetic wooden clacks sync to $2\theta$ rotations to make the colliding-blocks isomorphism audible, followed by a `19 s` static comparison table (`34:49–35:08`).
- **Source:** `_2025/grover/state_vectors.py` (`ContrstClassicalAndQuantum` L53–L230, `DisectAQuantumComputer` L527–L1468).
- **Clean `manim-cube` idiom (Split-Screen Stretch + Tapered Laser Beam):**
  ```python
  layers.generate_target()
  layers.target.set_width(FRAME_WIDTH, stretch=True).set_x(0)
  self.play(self.frame.animate.set_x(0), MoveToTarget(layers, lag_ratio=0.02), run_time=1.8)
  beam = Line(src, dst).insert_n_curves(20).set_stroke(RED_B, [1, 3, 3, 3, 1])
  ```

---

## 6. Colliding Blocks v2: Phase-Space Circle & Acoustic Clacks (`_2025/colliding_blocks_v2/blocks.py`)
- **Video & Audio (`6dTyOl1fmDo`, 26:07):** Uses a `1 s` VHS rewind glitch + tape SFX at `00:49` to reset simulations; escalates `1 kg → 10 kg → 100 kg → 10^6 kg` at **identical pixel coordinates** (`complete-process.mp4`, `3141.mp4`) with Vincent Rubinetti piano + sample-accurate wooden clacks and `2.5–5.0 s` quiet tension drifts before final clacks (`31` and `3,141`). At `15:03`, a ruthless hard-reset strips away grid and zig-zags for the inscribed-angle proof; at `23:18` (replay peak `23:14`, `1.00`), the `64 kg` inset expands full-screen to sync base-2 collision `25` (`11001`) with binary $\pi$ right on the final clack.
- **Source:** `_2025/colliding_blocks_v2/blocks.py` (`StateTracker` L7–L78, `ClackAnimation` L81–L90, `Blocks` L93–L220, `check_for_clacks` L1089–L1121).
- **Clean `manim-cube` idiom (Analytical `StateTracker` + `tanh`-Capped Arrows + Shockwave Ring):**
  ```python
  width = max_width * math.tanh(scale_factor * vel)
  vector.put_start_and_end_on(start, start + width * RIGHT)
  rings = Circle(radius=0.25).replicate(3).move_to(pt).set_stroke(YELLOW, 0, 0)
  rings.save_state()
  rings.scale(0.1).set_stroke(YELLOW, 2.5, 1.0)
  flash = turn_animation_into_updater(Restore(rings, lag_ratio=0.1, run_time=0.25))
  ```

---

## 7. Riemann Zeta Partial Sums (`_2025/zeta/play.py`) — *Code-Only Study*
- **Scope note:** Code-only case study (no standalone full episode in the 12-video 2024–2026 audio/video corpus; included for its clean dual-plane `ComplexValueTracker` architecture).
- **Visual craft:** Dual side-by-side `ComplexPlane` layout — compact input $s$-plane on the left (`width=4`), spacious output sum-plane on the right (`width=6`, `buff=2.0`), one `glow_dot` driving an entire spiral partial sum $\sum_{n=1}^N n^{-s} e^{-cn}$ live as $s$ travels to nontrivial zeros $\frac{1}{2} + i\gamma_k$.
- **Source:** `_2025/zeta/play.py` (`ZetaSum` L21–L145).
- **Clean `manim-cube` idiom:**
  ```python
  s_tracker = ComplexValueTracker(1.0 + 0j)
  s_dot = glow_dot(s_plane.n2p(1.0), color=YELLOW)
  s_dot.add_updater(lambda m: m.move_to(s_plane.n2p(s_tracker.get_value())))
  s_lbl = styled_tex(R"s").set_fill(YELLOW).always.next_to(s_dot[0], UR, SMALL_BUFF)
  ```

---

## 8. Hairy Ball Theorem on $S^2$ (`_2026/hairy_ball/spheres.py`)
- **Video & Audio (`BHdbsHFs2P0`, 29:39):** Opens with real baby-hair footage overlaid with white streamlines (`00:05–00:10`) cross-fading into a 3D furry sphere; `10:43–10:58` explicitly upgrades clumped North Pole arrows into clean `StreamLines`. At `12:45–13:30` (replay peak `13:03`, `1.00`), shows charcoal dual-card premise → full-screen 3D blue/amber sphere eversion over an infinite floor grid → **`2.0 s` pure-black silent intertitle `"The proof"` (`13:13–13:15`)** → radical stripping down to thin white wireframe sphere + 3 grey axes + 1 blue dot `p` + 1 tiny red vector!
- **Source:** `_2026/hairy_ball/spheres.py` (`fibonacci_sphere` L10–L49, `stereographic_vector_field` L75–L103, `get_sphereical_vector_field` L116–L139, `SphereStreamLines` L142–L158, `IntroduceVectorField` L211–L260).
- **Clean `manim-cube` idiom (Fibonacci Sphere Vector Field + Tangent Plane):**
  ```python
  pts = fibonacci_sphere(320)
  field = VectorField(
      lambda p: np.cross(p, OUT), axes,
      sample_coords=1.01 * radius * pts,
      max_vect_len_to_step_size=0.85, stroke_width=2.0,
  )
  field.apply_depth_test().set_scale_stroke_with_zoom(True)
  mat = z_to_vector(v_tracker.get_center())
  plane.set_points(np.dot(plane.points_at_zenith, mat.T))
  ```

---

## 9. Escher Print Gallery & Conformal Logarithms (`_2026/print_gallery/exponential.py` & `conformal_maps.py`)
- **Video & Audio (`ldxFjLJ3rVY`, 44:52):** Opens inside live Sublime + ManimGL (`00:00–00:23`) → `3.0 s` silent aperture logo (`00:24–00:27`) → horizontal pan from Math class to Art class → cross-fade into 1956 Escher lithograph + 23 s spiral walk (`00:36–00:59`). At `38:45–39:30` (replay peak `39:02`, `1.00`), 4-panel complex pipeline renders Escher's spiral beside the real lithograph, holds a **14-second calm exponential Droste zoom** (`39:09–39:23`) over soft piano, then shrinks the 4-panel diagram into top-left as `e^{c\ln(w)}` finally arrives at `39:29` — algebra strictly *after* 39 minutes of geometry!
- **Source:** `_2026/print_gallery/exponential.py` (`get_log_image` L19–L27, `get_image_slice` L47–L66, `PrintGalleryZoomStages` L102–L129, `ZoomWithColors` L132–L185, `NoteThe256` L188–L233).
- **Clean `manim-cube` idiom (Conformal Warp + Box Clipping + Log Zoom):**
  ```python
  exp_tracker = ValueTracker(0.0)
  self.frame.add_updater(lambda m: m.set_height(FRAME_HEIGHT * np.exp(exp_tracker.get_value())))
  box = ScreenRectangle().set_height(FRAME_HEIGHT * 0.7).set_stroke(RED_B, 3)
  warped_grid.always.clip_to_box(box)
  self.play(exp_tracker.animate.set_value(-math.log(16)), rate_func=linear, run_time=5)
  ```

---

## 10. Pi in the Mandelbrot Set: WGSL Fractal Zoom (`_2026/pi_in_the_mandelbrot/mandelbrot.py`) — *Code-Only Study*
- **Scope note:** Code-only case study (no standalone full episode in the 12-video 2024–2026 audio/video corpus; included as the canonical 2026 minimal `MandelbrotFractal` WGSL + log-zoom blueprint, alongside 2026 full-episode `cross_entropy` `08:20` synchronized dual highlighting and `arithmetic_coding` `15:00` nested precision zoom).
- **Visual craft:** Zero-text pure geometric immersion: a subtle 25%-opacity `ComplexPlane` overlay sits cleanly over a 300-iteration GPU-rendered Mandelbrot fractal while `frame_center` and `frame_height_exp` animate concurrently (`run_time=5` and `run_time=10`) to dive smoothly into a target cusp.
- **Source:** `_2026/pi_in_the_mandelbrot/mandelbrot.py` (`MandelbrotZoom` L10–L35) + `manimlib/shaders/mandelbrot_fractal.wgsl` (L1–L100).
- **Clean `manim-cube` idiom:**
  ```python
  plane = ComplexPlane((-3, 2), (-1.5, 1.5)).set_height(FRAME_HEIGHT).set_stroke(WHITE, opacity=0.25)
  fractal = MandelbrotFractal(plane, n_steps=300)
  height_exp = ValueTracker(0.0)
  center_pt = Point(ORIGIN)
  self.frame.add_updater(lambda f: f.set_height(FRAME_HEIGHT * np.exp(height_exp.get_value())).move_to(center_pt.get_center()))
  self.add(fractal, plane)
  self.play(center_pt.animate(run_time=5).move_to(plane.n2p(-0.75 + 0.1j)), height_exp.animate(run_time=8).set_value(-4.5), rate_func=linear)
  ```
