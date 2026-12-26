# Case Studies 2024–2026: Ten 3Blue1Brown Masterpieces Synced Across Video, Script & Code

Every case study below synchronizes three primary artifacts:
1. **Video / Frame / Audio craft** (exact YouTube episode ID, chapter & replay peak `MM:SS`, inspected official 3b1b MP4/JPG observations, and `sentence_timings.json` silence data).
2. **Original `3b1b/videos` engineering** (exact file path, class name, and line range from `_2024.._2026`).
3. **Clean `manim-cube` (`ManimGL 1.7.2 wgpu`) idiom** stripped of all private `custom/` dependencies and Dropbox paths.

---

## 1. Attention in Transformers (`_2024/transformers/attention.py`)
- **Video:** `eMlx5fFNoYc` (*Attention in transformers, step-by-step*, 26:09, 187.5 WPM). Chapters: `04:29 The attention pattern`, `11:08 Masking`, `13:10 Values`, `19:19 Multiple heads`. **Replay peaks:** `06:32` (`1.00`, Query×Key grid), `13:52` (`0.81`, Value column update).
- **Audio & visual craft (12 official keyframes + `sentence_timings.json`):** `4.44s` silence at `00:21` after the opening framing; `2.76s` pause at `09:57` during softmax normalization; `3.24s` pause at `17:23`. In `QueryKey.jpg` and `DeltaE.jpg`, non-active tokens/columns drop to `~0.20` opacity while active adjectives (`fluffy`, `blue`) and the target column (`creature`) stay crisp. `Q=YELLOW`, `K=TEAL_C`, `V=RED_B`, `O=PURPLE_B` stay locked across all 26 minutes.
- **Source:** `_2024/transformers/attention.py` (`AttentionPatterns` L10–L230, `ShowMasking` L2169–L2256).
- **Clean `manim-cube` idiom (Causal Masking + Opacity-Encoded Softmax):**
  ```python
  # Opacity encodes normalized attention probability; causal mask stays RED_B
  for idx, dec in enumerate(norm_values):
      r, c = divmod(idx, n)
      if r > c:
          dec.set_fill(RED_B, opacity=0.75)
      else:
          dec.set_fill(WHITE, opacity=interpolate(0.30, 1.0, rush_from(dec.get_value())))
  ```

---

## 2. Holograms & Wave Diffraction (`_2024/holograms/diffraction.py` + `diffraction.wgsl`)
- **Video:** `EmKQsSDlaa4` (*How are holograms possible?*, 46:23, 187.2 WPM). Chapters: `11:45 The simplest hologram`, `17:12 Diffraction gratings`, `25:15 Reconstructing the simplest hologram`, `38:27 The formal explanation`. **Replay peak:** `25:03` (`1.00`, optical reconstruction).
- **Audio & visual craft (`sentence_timings.json`):** Ten structural silences `≥2.5s`, led by a `5.92s` pause at `01:43` right after *"What you're looking at is a hologram."* and `3.18s` at `09:09` letting interfering spherical wavefronts breathe silently before adding algebra.
- **Source:** `_2024/holograms/diffraction.py` (`LightWaveSlice` L41–L198) + `_2024/holograms/diffraction.wgsl` (L1–L87).
- **Clean `manim-cube` idiom (Custom WGSL Shader + Clock Preservation):**
  - Uses `shader_file = str(Path(__file__).with_suffix(".wgsl"))`, `uniform_block_dtype(*COMMON_UNIFORMS, ..., ("point_sources", 4, 32))`, `#INSERT mobject_uniforms.wgsl` / `frame_uniforms.wgsl` / `clip_test.wgsl`.
  - Overrides `interpolate()` to save/restore `self.uniforms["time"]` so fading or moving the wave slice never freezes phase propagation.

---

## 3. Inscribed Rectangle & Möbius Strip Topology (`_2024/inscribed_rect/loops.py`)
- **Video:** `IQqtsm-bBRU` (*This open problem taught me what topology is*, 27:25, 196.3 WPM). Chapters: `03:04 The main surface`, `10:47 The secret surface`, `16:45 Klein bottles`. **Replay peak:** `10:41` (`0.70`, Möbius strip identification).
- **Audio & visual craft (watched 3 official 1080p MP4s: `drawing-3d-surface.mp4`, `map-strip-to-surface.mp4`, `sudanese-band.mp4`):** Zero hard cuts between 2D and 3D; camera smoothly tilts from `phi=0°` to `79°` (`run_time=3–6s`) while `(x, y)` and `d` fly via `TransformFromCopy` into `(x, y, d)`. A 1D `TracedPath` + `TracingTail` blooms directly into the translucent teal 3D surface (`Surface` + `SurfaceMesh`). `sudanese-band.mp4` runs 36s with zero text — pure translucent teal mesh + coral-red boundary loop on black.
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
- **Video:** `j0wJBEZdwLs` (*But what is a Laplace Transform?*, 34:40, 181.4 WPM). Chapters: `05:41 Definition and intuition`, `10:43 Complex integration`, `20:43 Analytic continuation`, `26:15 A deep look at cos(t)`. **Replay peak:** `13:52` (`1.00`, complex exponential spiral).
- **Audio & visual craft:** Lowest speaking cadence in the 2024–2026 corpus (`181.4 WPM`, `154` cues ≥0.5s pause) to give complex-plane integration room to sink in. Leaves a 40%-opacity ghost spiral (`path_ghost`) while stepping through unit intervals `[n, n+1]` and dimming each prior mean vector (`set_fill(opacity=0.5)`) the moment the next arrives.
- **Source:** `_2025/laplace/main_equations.py` (`IntroduceTransform` L672–L820) and `_2025/laplace/integration.py` (`IntegrateComplexExponential` L579–L780).
- **Clean `manim-cube` idiom (Braced `t2c` + `ComplexValueTracker` + Ghost Trace):**
  ```python
  T2C = {"{t}": BLUE_C, "{s}": YELLOW}
  s_tracker = ComplexValueTracker(0.2 + 1j)
  path = always_redraw(lambda: plane.get_parametric_curve(
      lambda t: plane.n2p(np.exp(-s_tracker.get_value() * t)), t_range=(0, 12, 0.05)
  ).set_stroke(MAROON_B, 3))
  self.play(ShowCreation(path, suspend_mobject_updating=True), run_time=3, rate_func=linear)
  path.suspend_updating()
  ghost = path.copy().set_stroke(opacity=0.35)
  self.remove(path); self.add(ghost)
  ```

---

## 5. Grover's Algorithm & Quantum State Vectors (`_2025/grover/state_vectors.py`)
- **Video:** `RQWpF2Gb-gU` (*But what is quantum computing? (Grover's Algorithm)*, 36:54, 203.5 WPM). Chapters: `06:03 The state vector`, `12:00 Qubits`, `18:38 Grover's Algorithm`, `31:27 Why square root?`. **Replay peak:** `18:27` (`1.00`, geometric state-vector reflections).
- **Audio & visual craft:** Builds classical abstraction layers while zoomed into the left half (`frame.animate.match_x(classical)`), then pans back to `x=0` while stretching those exact bands across `FRAME_WIDTH` (`MoveToTarget(layers)`) to unify classical bits and quantum kets in one continuous visual metaphor.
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
- **Video:** `6dTyOl1fmDo` (*Why colliding blocks compute pi*, 26:07, 203.0 WPM). Chapters: `03:58 How to analyze the blocks`, `13:30 The geometry puzzle`, `18:35 Small angle approximations`. **Replay peak:** `23:14` (`1.00`, phase-circle angle bound).
- **Audio & visual craft (watched 4 official 1440p MP4+AAC clips: `complete-process.mp4`, `3141.mp4`, `velocities-in-phase-space.mp4`, `momentum-remains-constant.mp4`):**
  - Escalates `1 kg → 10 kg → 100 kg → 1,000,000 kg` at **identical screen coordinates** so visual memory compares chord counts immediately.
  - Combines a soft Vincent Rubinetti piano bed with sample-accurate wooden clacks and yellow impact rings (`ClackAnimation`), leaving `2.5–5.0s` quiet drift windows before the final clack (`31` and `3,141`) so the payoff lands cleanly.
  - Dims the inactive momentum equation to `0.20` opacity while keeping live yellow-braced numbers synced to velocity red everywhere.
- **Source:** `_2025/colliding_blocks_v2/blocks.py` (`StateTracker` L7–L78, `ClackAnimation` L81–L90, `Blocks` L93–L220, `check_for_clacks` L1091–L1121).
- **Clean `manim-cube` idiom (Analytical `StateTracker` + `tanh`-Capped Arrows + Shockwave Ring):**
  ```python
  # Bound dynamic arrows smoothly so high speeds never clip the frame:
  width = max_width * math.tanh(scale_factor * vel)
  vector.put_start_and_end_on(start, start + width * RIGHT)
  # Shockwave spark via save_state + Restore:
  rings = Circle(radius=0.25).replicate(3).move_to(pt).set_stroke(YELLOW, 0, 0)
  rings.save_state()
  rings.scale(0.1).set_stroke(YELLOW, 2.5, 1.0)
  flash = turn_animation_into_updater(Restore(rings, lag_ratio=0.1, run_time=0.25))
  ```

---

## 7. Riemann Zeta Partial Sums (`_2025/zeta/play.py`)
- **Video context:** Complex continuation & zeta-zero exploration (companion code to 2025–2026 zeta/Riemann studies, `zqzk43bSdDI`).
- **Visual craft:** Dual side-by-side `ComplexPlane` layout — compact input $s$-plane on the left (`width=4`), spacious output sum-plane on the right (`width=6`, `buff=2.0`), one `glow_dot` driving an entire spiral partial sum $\sum_{n=1}^N n^{-s} e^{-cn}$ live as $s$ travels to nontrivial zeros $\frac{1}{2} + i\gamma_k$.
- **Source:** `_2025/zeta/play.py` (`ZetaSum` L21–L145).
- **Clean `manim-cube` idiom:**
  ```python
  s_tracker = ComplexValueTracker(1.0 + 0j)
  s_dot = glow_dot(s_plane.n2p(1.0), color=YELLOW)
  s_dot.add_updater(lambda m: m.move_to(s_plane.n2p(s_tracker.get_value())))
  s_lbl = styled_tex(R"s", color=YELLOW).always.next_to(s_dot[0], UR, SMALL_BUFF)
  ```

---

## 8. Hairy Ball Theorem on $S^2$ (`_2026/hairy_ball/spheres.py`)
- **Video:** `BHdbsHFs2P0` (*Why you can't comb a hairy ball, and why we care*, 29:39). Chapters: `00:00 To comb a hairy ball`, `08:46 The puzzle of one null point`, `12:12 The proof outline`, `16:41 Defining orientation`, `21:44 Why inside-out is impossible`. **Replay peak:** `13:03` (`1.00`, proof outline on sphere).
- **Visual craft:** Smooth camera arc from equatorial horizon `(0, 90, 0)` to `(30, 65, 0)` while `ShowCreation(sphere)` and `Write(mesh, time_span=(1, 3), lag_ratio=1e-2)` unfurl concurrently (`run_time=3`). Uniform spherical arrow seeds avoid polar bunching via `fibonacci_sphere(N)` offset slightly outside the surface (`1.01 * pts`).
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
  # Orient a tangent square at any point on S^2 without gimbal lock:
  mat = z_to_vector(v_tracker.get_center())
  plane.set_points(np.dot(plane.points_at_zenith, mat.T))
  ```

---

## 9. Escher Print Gallery & Conformal Logarithms (`_2026/print_gallery/exponential.py` & `conformal_maps.py`)
- **Video:** `ldxFjLJ3rVY` (*How (and why) to take a logarithm of an image*, 44:52, 190.4 WPM). Chapters: `00:00 The print gallery`, `13:04 Conformal maps`, `21:41 The complex exponential`, `25:56 The complex logarithm`, `33:14 Constructing the key function`. **Replay peak:** `39:02` (`1.00`, spiral zoom completion).
- **Audio & visual craft:** `175` pauses ≥0.5s and `10` ≥1.5s anchor dense complex-plane warps. Uses a logarithmic camera height updater (`FRAME_HEIGHT * np.exp(exp_tracker.get_value())`) over a `256×` Droste zoom, keeping perceived zoom velocity completely uniform while `there_and_back_with_pause` highlights nested landmarks on overlapping `time_span` windows (`(0,5)`, `(3,10)`, `(7,12)`).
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

## 10. Pi in the Mandelbrot Set: WGSL Fractal Zoom (`_2026/pi_in_the_mandelbrot/mandelbrot.py`)
- **Video context:** 2026 Mandelbrot pixel-shader scene paired with ManimGL's native `shaders/mandelbrot_fractal.wgsl`.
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
