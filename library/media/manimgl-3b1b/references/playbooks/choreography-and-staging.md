# Playbook: Choreography, Timing, Highlights & Safe Staging (`ManimGL 1.7.2 wgpu`)

Polish in 3Blue1Brown scenes comes from **overlapping staggered timing**, **purposeful rate functions**, **clean visual hierarchy**, and **zero layout accidents**.

---

## 1. Concurrent Scheduling (`time_span`) & Staggering (`lag_ratio`)

In `_2024.._2026`, Grant uses `time_span=` `628` times and `lag_ratio=` `2,018` times. Layering secondary events inside one primary `self.play(..., run_time=T)` creates fluid cinematic flow instead of choppy one-by-one PowerPoint clicks.

### `time_span=(t0, t1)` Pattern
Pass `time_span` directly to animation constructors (`FadeIn`, `FadeOut`, `Write`, `ShowCreation`) or via `.set_anim_args(time_span=...)` on `.animate` builders:
```python
self.play(
    time_tracker.animate.set_value(10.0).set_anim_args(rate_func=linear),
    frame.animate.reorient(-25, 68, 0, ORIGIN, 7.2).set_anim_args(time_span=(1.5, 5.5)),
    FadeIn(eq_top, shift=0.35 * UP, time_span=(3.0, 4.2)),
    FadeOut(helper_label, time_span=(6.0, 7.0)),
    run_time=10.0,
)
self.wait(1.0)
```

### `LaggedStart` & `LaggedStartMap`
- `LaggedStart(*anims, lag_ratio=0.1)` — accepts either positional animations or a generator expression:
  ```python
  self.play(
      LaggedStart(
          (TransformFromCopy(src, dst) for src, dst in zip(tokens, vecs)),
          lag_ratio=0.08,
          run_time=1.8,
      )
  )
  ```
- **Critical `group_type=Group` gotcha with generators:** When passing a **generator expression** of `FadeTransform(...)` (or non-`VMobject` animations) into `LaggedStart((... for ...))`, `AnimationGroup` exhausts the generator during type detection and falls back to `VGroup`, raising `Exception: Only VMobjects can be passed into VGroup`. Either pass `group_type=Group` (`_2024/transformers/attention.py:2245`) or materialize a list/tuple (`LaggedStart(*[...])`).
- **Never target the same mobject with two animations in one `self.play`:** e.g. `self.play(FadeIn(head), MoveAlongPath(head, path))` causes the second/first animation to fight over `head`. Fade the marker in first (`run_time=0.35`), then animate `MoveAlongPath`.
- `LaggedStartMap(FadeIn, group, shift=0.3 * UP, lag_ratio=0.12, run_time=1.4)` — staggers a single animation across every submobject in `group`.
- Fine meshes/grids use tiny `lag_ratio=0.01` (`Write(mesh, time_span=(1, 3), lag_ratio=1e-2)` in `_2026/hairy_ball/spheres.py:229`).

### Purposeful `rate_func` Selection
| `rate_func` | Motion Character | Use For |
|---|---|---|
| `smooth` (default) | Gentle ease-in / ease-out | Camera moves, transforms, reveals, fades |
| `linear` | Constant velocity | Parameter sweeps, trajectories, orbits, logarithmic zooms |
| `there_and_back` / `there_and_back_with_pause` | Excursion and return | Exploring a perturbation (`s_tracker` sweep in `laplace/integration.py:633`) or temporary callout (`ZoomWithColors`) |
| `rush_from` | Fast launch, soft settle | Pop-in counters, snappy emphasis |
| `rush_into` | Accelerating snap | Impacts, collapsing into a target |
| `bezier([0, 1, 1, 1])` | Crisp fast-attack settle | Title slams and snappy UI reveals |
| `squish_rate_func(smooth, 0.2, 0.8)` | Sub-window easing | Nested pacing inside custom animations |

---

## 2. State Transitions: `MoveToTarget` & `save_state() / Restore`

### `MoveToTarget` for Selective Focus & Layout Shifts
Use `generate_target()` whenever multiple properties (position, scale, opacity, spacing) must transform together smoothly:
```python
rows.generate_target()
rows.target.set_opacity(0.22)        # Dim non-active context (QueryKey.jpg idiom)
rows.target[1].set_opacity(1.0)      # Keep active row crisp
rows.target[2].set_opacity(1.0)
self.play(MoveToTarget(rows), run_time=1.0)
```
Pass `use_deepcopy=True` to `generate_target(use_deepcopy=True)` when mutating nested submobject attributes inside a composite `VGroup` (`_2025/laplace/main_equations.py:704`).

### `save_state()` + `Restore` (and `ClackAnimation`)
- **Zero-boilerplate rewind:** `mob.save_state()` → transform/dim/highlight → `self.play(Restore(mob))`.
- **Reverse-build shockwave (`_2025/colliding_blocks_v2/blocks.py:81-90`):** Build the *final* invisible expanded rings, call `rings.save_state()`, shrink them to bright small rings, and play `Restore(rings, lag_ratio=0.1, run_time=0.25)` for an instant impact burst!

---

## 3. Highlights, Pointers & Glowing Accents

| Primitive | Effect | Best Use |
|---|---|---|
| `glow_dot(pt, color=YELLOW)` (`manim_cube_ext`) | Crisp `TrueDot` core + soft `GlowDot` halo | Moving state points, optimal solutions, complex $s$ markers |
| `VHighlight(vmob, n_layers=5, color_bounds=(YELLOW, BLACK), max_stroke_addition=6.0)` | Multi-layer soft outer stroke halo (`vhighlight` in `manimlib`) | Emphasizing a curve, token box, or equation softly without hard box edges |
| `FlashAround(mob, color=YELLOW, time_width=0.4, run_time=1.2)` | Travelling perimeter glint | Drawing the eye to a newly revealed term or label |
| `VShowPassingFlash(curve.copy().set_stroke(YELLOW, 6), time_width=0.35)` | Travelling light pulse along a path | Tracing signal flow, geodesics, or gradient paths |
| `SurroundingRectangle(mob, buff=0.08)` + `MaintainPositionRelativeTo(arrow, rect)` | Sliding focus box with locked pointer arrow (`_2025/laplace/main_equations.py:815`) | Stepping sequentially through equation terms |
| `Line(...).insert_n_curves(20).set_stroke(RED, [1, 3, 3, 3, 1])` | Tapered beam stroke (`_2025/grover/state_vectors.py:217`) | Laser beams, subtle attention arcs, tapered connections |

---

## 4. Z-Index Layering, HUD Pinning & Safe Layout

ManimGL 1.7.2 `wgpu` handles `set_z_index(int)` directly inside the renderer (`#2508`). Standardize every scene on one layering ladder:

| `z_index` | Layer Role |
|---|---|
| `-1000` | Full-frame theme backdrop (`apply_theme(self, gradient=True)` — auto-pinned with `fix_in_frame()`) |
| `-1` | Subtle shaded regions, background panels, dimmed reference grids |
| `0` | Primary axes, curves, surfaces, matrices |
| `1` | Highlight vectors, focal paths, `glow_dot` markers |
| `2`–`5` | Foreground callout labels with `.set_backstroke(backstroke_color(), 4)` |
| `10` | Screen-pinned 2D/3D HUD legends, live readouts, and custom headers (`.fix_in_frame().set_z_index(10)`; note `make_header(...)` pins in frame at `z_index=2` by default — chain `.set_z_index(10)` if placing overlays at `z_index >= 2`) |

### Safe Layout Rules (Zero Clipping, Zero Overlap)
- **Start every `construct()` with `apply_theme(self, name="3b1b", gradient=True)`** (or respect `MANIM_CUBE_THEME` via `apply_theme(self, gradient=True)`).
- **Use named buffers:** `SMALL_BUFF` (`0.1`), `MED_SMALL_BUFF` (`0.25`), `MED_LARGE_BUFF` (`0.5`), `LARGE_BUFF` (`1.0`) with `.to_edge(...)`, `.to_corner(...)`, `.next_to(...)`, `.arrange(...)`, and `place_between(...)` from `manim_cube_ext`.
- **Guard wide equations and headers:** Call `.set_max_width(FRAME_WIDTH - 1.2)` (leaving `0.6` units margin per side on the `14.22 × 8.0` 16:9 frame).
- **Pin HUDs in 3D scenes:** Any title, formula bar, or legend in a scene that calls `frame.reorient(...)` MUST call `.fix_in_frame().set_z_index(10)` (or use `make_header(...)`).
- **Clean stage transitions:** Use `self.remove_all_except(backdrop, header)` (added in PR `#2346`) instead of wiping `apply_theme`'s backdrop with `self.clear()`.
- **Sound cue syncing:** Attach discrete audio cues via `self.add_sound(path, time_offset=-time_since)` when sound assets exist; never leave broken hardcoded audio paths in standalone `manim-cube` scenes.
