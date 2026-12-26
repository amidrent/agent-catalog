# Playbook 08: Physics, Optics, Waves & Quantum Reflections (`ManimGL 1.7.2 wgpu`)

Distilled from **Holograms (`_2024/holograms/`)**, **Optics Puzzles (`_2023/optics_puzzles/`)**, **Colliding Blocks v1 & v2 (`_2019/clacks/`, `_2025/colliding_blocks_v2/`)**, and **Grover's Algorithm (`_2025/grover/`)**.

---

## 1. Holograms & Wave Interference (`_2024/holograms/diffraction.py`)

- **One-shot 3-bit wave color encoding (`holograms 12:48–13:00`):** Teach the wave colormap once in 12 seconds (`positive crest = BLUE_C`, `0.5 s` pause; `negative trough = RED_B/ORANGE`, `0.5 s` pause; `zero = BLACK`, `0.5 s` pause), then permanently delete the legend.
- **Superposition → Intensity toggle:** In `LightWaveSlice` (`diffraction.wgsl`), a single uniform `show_intensity` smoothly blends instantaneous amplitude `amp.x` (complex sum $\sum (1+d)^{-\gamma} e^{i\cdot 2\pi(kd - ft)}$) into stationary fringe intensity `length(amp)` — letting the viewer watch animated traveling ripples freeze into a static interference grating!
- **Plane wave shortcut:** Sources at distance `> 999.0` switch automatically to plane-wave phase `source_dist - dot(point, source / source_dist)`, enabling reference-beam + object-beam holography in one shader.
- **Zero-shader fallback (`_2023/optics_puzzles/bending_waves.py`):** For quick 2D wave-front refraction without custom WGSL, construct a dense grid of points `pts = np.array([[x, y, 0.0] for x in xs for y in ys])` and pass `dots = DotCloud(points=pts, radius=0.04)` (note `DotCloud` takes a `(N, 3)` `points` array, not a `density` kwarg!), updating `dots.set_opacity(np.clip(0.5 + 0.5 * np.tanh(amp), 0, 1))` in an updater!

---

## 2. Optics, Snell's Law & Barber-Pole Polarization (`_2023/optics_puzzles/`)

- **Apparent slowing of light in glass (`slowing_waves.py :: SlicedWave`):** Model glass as a stack of thin charge sheets (`layer_xs`), each with its own `ValueTracker` phase kick — summing the primary speed-$c$ wave and phase-delayed secondary waves produces a visible resultant wave traveling at $c/n$!
- **Polarization decomposition (`cylinder.py :: TwistingLightBeam`):** Show a linearly polarized E-field wave splitting into two counter-rotating circular helical waves (`BLUE_C` left-handed, `RED_B` right-handed) traveling at slightly different phase speeds inside sugar syrup, rotating the resultant linear plane along the cylinder axis.
- **Phasor-wave pairing (`adding_waves.py`):** Pair every 1D sine wave with a rotating 2D phasor arrow at its left edge (`get_phasor`) so phase interference reads geometrically as vector addition (`tip-to-tail`) rather than trig identities!

---

## 3. Colliding Blocks & Analytical Unfolded Billiards (`_2025/colliding_blocks_v2/blocks.py`)

Never integrate elastic collisions with naive small-`dt` loops (high mass ratios `10^6 : 1` drift and miss rapid wall/block bounces!). Use Grant's **exact $O(1)$ unfolded billiard `StateTracker`**:

1. Scale positions into $(X, Y) = (\sqrt{m_1}\, x_1, \sqrt{m_2}\, x_2)$ so conservation of kinetic energy is a circle and the constraint $0 \le x_2 \le x_1$ is a mirror wedge of angle $\theta = \arctan(\sqrt{m_2 / m_1})$.
2. Instead of bouncing the ray, **unfold the wedge** and move the virtual point in a straight line: `pos(t) = pos0 + t * vel0`.
3. Collision count at time $t$ is exact in $O(1)$: `n = int(math.atan2(pos[1], pos[0]) / theta)`.
4. Reflect the unfolded state back into the physical wedge via dihedral reflection to recover exact `(x1, x2, v1, v2)` at any `t` (supports arbitrary rewinds and exact `time_from_last_collision()`!).

### `tanh`-Capped Velocity Vectors & Reverse-Built Impact Shockwaves
```python
# Prevent extreme velocity spikes from shooting arrows off-screen:
width = max_width * math.tanh(scale_factor * vel)
vel_arrow.put_start_and_end_on(start, start + width * RIGHT)

# ClackAnimation: build final invisible expanded rings, save_state(), shrink bright, then Restore():
rings = Circle(radius=0.25).replicate(3).move_to(hit_pt).set_stroke(YELLOW, 0, 0)
rings.save_state()
rings.scale(0.12).set_stroke(YELLOW, 2.5, 1.0)
flash = turn_animation_into_updater(Restore(rings, lag_ratio=0.1, run_time=0.25))
```
- **Spatially constant hard reset:** Keep wall, floor, phase circle, and counter at **identical pixel coordinates** across `1 kg → 10 kg → 100 kg → 10^6 kg` so visual memory compares `3`, `10`, `31`, and `3,141` chords effortlessly.
- **Diegetic audio sync:** When rendering with sound assets, fire `self.add_sound(clack_wav, time_offset=-time_since)` for sample-accurate clacks (never hardcode missing audio paths in standalone `manim-cube` scripts).

---

## 4. Grover's Algorithm & Quantum Isomorphism (`_2025/grover/`)

- **2D Subspace Reframe:** Collapse the $N$-dimensional amplitude histogram (zoom out until `N` grey bars look *"effectively invisible"*) into the 2D plane spanned by `|unmarked⟩` (horizontal) and `|target⟩` (vertical), starting at small angle $\theta = \arcsin(1/\sqrt{N})$.
- **Two reflections = rotation by $2\theta$:**
  1. Oracle reflection flips the state across `|unmarked⟩`.
  2. Diffusion reflection flips across the initial uniform vector `|s⟩`, rotating the state `2\theta` closer to `|target⟩`.
  3. After $k \approx \frac{\pi}{4}\sqrt{N}$ steps, the state aligns with `|target⟩` — **identical geometry and identical acoustic clack cadence** to the colliding-blocks mirror wedge!
- **Tapered quantum laser beam (`state_vectors.py:217`):** `beam = Line(src, dst).insert_n_curves(20).set_stroke(RED_B, [1, 3, 3, 3, 1])`.
- **Demote-to-Corner algebra (`grover 25:08`):** Park $\theta \approx 1/\sqrt{N}$ in the top-right corner and delete dot-product algebra before running the clean 2D reflection sequence.
