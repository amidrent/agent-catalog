# Playbook 09: Choreography, Staging & Meta-Layer (`ManimGL 1.7.2 wgpu`)

Polish in 3Blue1Brown essays comes from **overlapping staggered timing (`time_span` / `lag_ratio`)**, **explicit visual hierarchy (`MoveToTarget` dimming)**, **dual-background `#000000` vs `#1A1A1A` staging**, and **clean non-SVG replacements for private `custom/` Pi-creature reactions**.

---

## 1. Concurrent Scheduling (`time_span`) & Staggering (`lag_ratio`)

Across `_2024.._2026`, Grant uses `time_span=` `628` times and `lag_ratio=` `2,018` times. Layer secondary reveals inside one primary `self.play(..., run_time=T)` instead of choppy sequential clicks:

```python
self.play(
    time_tracker.animate.set_value(10.0).set_anim_args(rate_func=linear),
    self.frame.animate.reorient(-25, 68, 0, ORIGIN, 7.2).set_anim_args(time_span=(1.5, 5.5)),
    FadeIn(eq_top, shift=0.35 * UP, time_span=(3.0, 4.2)),
    FadeOut(helper_label, time_span=(6.0, 7.0)),
    run_time=10.0,
)
self.wait(1.0)
```

### `LaggedStart` Gotchas (Verified on 1.7.2)
- **Generator expression gotcha:** Passing a generator `(FadeTransform(a, b) for ...)` to `LaggedStart` exhausts the generator during type checks and crashes on `VGroup`. Always pass `group_type=Group` or materialize a list (`LaggedStart(*[...])`)!
- **Never target the same mobject twice in one `self.play`:** Fade a marker in first (`run_time=0.35`), then animate `MoveAlongPath` on the next call.
- **Fine mesh / grid stagger:** `Write(mesh, lag_ratio=1e-2, time_span=(1, 3))`.

### Purposeful `rate_func` Selection
| `rate_func` | Motion Character | Use For |
|---|---|---|
| `smooth` (default) | Gentle ease-in / ease-out | Camera moves, transforms, reveals |
| `linear` | Constant speed | Parameter sweeps, ODE trajectories, log-zooms, orbits |
| `there_and_back` / `there_and_back_with_pause` | Excursion & return | Temporary perturbation sweeps (`laplace/integration.py`) |
| `rush_from` | Fast launch, soft settle | Counters, emphasis callouts |
| `rush_into` | Accelerating snap | Impacts, collapsing to a target |
| `bezier([0, 1, 1, 1])` | Snappy title/UI settle | Crisp callout cards |

---

## 2. State Transitions, Highlights & Clean Replacements for Pi-Creature Reactions

### `MoveToTarget` Selective Dimming (`Active Focus = 1`)
```python
rows.generate_target(use_deepcopy=True)
rows.target.set_opacity(0.20)   # Dim non-active context
rows.target[2].set_opacity(1.0) # Keep focal row crisp
self.play(MoveToTarget(rows), run_time=1.0)
```

### Clean Highlighting Primitives (Zero Private SVG Needed)
Never import `PiCreature`, `Randolph`, `Mortimer`, or `TeacherStudentsScene` (`MGL-01`). Replace character reactions cleanly using native `manimlib 1.7.2` primitives:
- **Spotlight halo:** `VHighlight(vmob, n_layers=5, color_bounds=(YELLOW, BLACK), max_stroke_addition=6.0)`
- **Travelling perimeter glint:** `FlashAround(mob, color=YELLOW, time_width=0.4, run_time=1.2)`
- **Travelling pulse along a curve:** `VShowPassingFlash(curve.copy().set_stroke(YELLOW, 6), time_width=0.35)`
- **Sliding focus box + locked pointer:** `SurroundingRectangle(term, buff=0.08)` + `MaintainPositionRelativeTo(arrow, rect)`
- **Question / callout bubble (built into `manimlib`, zero private SVG!):** `SpeechBubble` / `ThoughtBubble` (`manimlib/mobject/svg/drawings.py`) paired with a geometric focal dot or `VHighlight`.
- **3D hinged reveal shutters (`_2026/AI_in_math/parts_of_math.py :: CoreDiagrm`):** Cover cards with green rectangles, then flip each open via `Rotate(cover, 90 * DEG, axis=RIGHT, about_edge=UP)` + `VFadeOut(cover, time_span=(0.5, 1.0))`.

---

## 3. Dual-Background `#1A1A1A` Meta-Layer & Standalone `video_frame_box`

Encode cognitive layer visually: `#000000` (or `apply_theme(self, gradient=True)`) for live math; `#1A1A1A` charcoal plate + thin grey border (`ScreenRectangle`) for recaps, `<Quick Recap>`, `Pause & Ponder` cards, and picture-in-picture insets (`custom/backdrops.py :: VideoWrapper` ported cleanly with zero private assets — define inline since it is not in `manim_cube_ext.py`):

```python
def video_frame_box(title: str = "", screen_height: float = 5.6, animated: bool = False) -> VGroup:
    """Clean #1A1A1A meta-layer frame replacing custom.backdrops.VideoWrapper (0 private SVG)."""
    backdrop = FullScreenRectangle(fill_color="#1A1A1A", fill_opacity=1.0, stroke_width=0)
    screen = ScreenRectangle(height=screen_height)
    screen.set_fill(BLACK, 1.0).set_stroke(GREY_C, 2.0)
    if title:
        label = Text(title, font_size=36, color=WHITE).set_backstroke("#1A1A1A", 4)
        label.to_edge(UP, buff=0.35)
        screen.next_to(label, DOWN, buff=0.3)
        group = VGroup(backdrop, label, screen)
    else:
        screen.center()
        group = VGroup(backdrop, screen)
    if animated:
        group.add(AnimatedBoundary(screen, colors=[BLUE_C, TEAL_C, YELLOW]))
    return group
```

---

## 4. Standardized `z_index` Ladder & Safe Layout Rules

| `z_index` | Layer Role |
|---|---|
| `-1000` | Theme backdrop (`apply_theme(self, gradient=True)`, auto `fix_in_frame()`, `depth_test=False`) |
| `-1` | Dimmed ghost grids, shaded regions, background panels |
| `0` | Primary axes, curves, matrices, surfaces |
| `1` | Highlight vectors, focal trajectories, `glow_dot` markers |
| `2–5` | Foreground labels with `.set_backstroke(backstroke_color(), 4)` |
| `10` | Pinned 2D/3D HUD titles, equations, readouts (`.fix_in_frame().set_z_index(10)`) |

- **Safe horizontal margin:** Always clamp wide titles/formulas via `.set_max_width(FRAME_WIDTH - 1.2)` (leaving `0.6` units margin on each side of the `14.22 × 8.0` frame).
- **Stage reset without wiping the backdrop:** Call `self.remove_all_except(backdrop, header)` (PR `#2346`) instead of `self.clear()`.
