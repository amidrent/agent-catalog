# A/B Evaluation Report: `manimgl-3b1b` Mega-Skill (v2.0.0) on `ManimGL 1.7.2 wgpu`

Compact evaluation summary comparing **Baseline A** (naive / pre-mega-skill authoring) against **Treatment B** (authored strictly with [SKILL.md](../../library/media/manimgl-3b1b/SKILL.md) Layers 0–3, passing [lint_manimgl_scene.py](../../library/media/manimgl-3b1b/scripts/lint_manimgl_scene.py) under `--strict`) across three stress-test scenes rendered live in `manim-cube` (`wgpu 0.33.0` + Lavapipe Vulkan, `--low --no-sync`).

Heavy `.mp4` renders and extracted `.png` keyframe sheets are kept outside git in `/tmp/eval-3b1b-ab/` and the worker's `manim-cube/out/eval-3b1b-ab/` directory.

---

## 1. Research Corpus & Multimodal Ingestion Honesty Log

| Source | Coverage | Access Status & Notes |
|---|---|---|
| `3b1b/videos` (`_2020.._2026`) | 119 scene `.py` files mined quantitatively; 10 target 2024–2026 projects dissected in [case-studies-2024-2026.md](../../library/media/manimgl-3b1b/references/case-studies-2024-2026.md) | Full local clone; stripped private `custom/` dependencies |
| `3b1b/manim` (`v0.1.4` → `fafa083`, Sep 2026) | Full 2020→2026 tag & commit history + live API/WGSL verification against installed `manimgl 1.7.2 wgpu` (`22` `.wgsl`, `0` `.glsl`) | Full local clone + live introspection |
| `3b1b/captions` (`2020..2024`) + YouTube `.en.srt` & `.info.json` (`2024..2026`) | 14 episodes (`attention`, `transformers`, `holograms`, `inscribed_rect`, `laplace_what`, `laplace_why`, `grover`, `colliding_blocks_v2`, `hairy_ball`, `print_gallery`, `cross_entropy`, `manim_demo`, `riemann_ai`, `cauchy_beautiful`) + 8 exact `sentence_timings.json` files | HTTP 200 via `yt-dlp --skip-download --write-subs --write-info-json`; extracted WPM (181–203), inter-sentence pauses (median `0.56–0.66s`, p90 `1.14–1.24s`), long silences (`2.5–5.9s`), and YouTube replay peaks |
| Official 3b1b public website bucket (`3blue1brown-website-bucket`) | **23 official 2024–2025 1080p/1440p `.mp4` clips** (12 with full AAC audio: Vincent Rubinetti piano/cello bed + diegetic collision clacks) + **12 high-res 2024 keyframes** (`attention` & `gpt`) | HTTP 200 public bucket; 7 MP4 clips + 9 keyframes inspected natively via multimodal frames+audio reading |
| Full-episode YouTube 2024–2026 videos with audio (`yt-videos/` + `manifest.json`) | **12/12 full 2024–2026 episodes with full audio** (`transformers`, `attention`, `holograms`, `inscribed_rect`, `colliding_blocks_v2`, `grover`, `laplace_what`, `hairy_ball`, `cauchy_beautiful`, `print_gallery`, `cross_entropy`, `arithmetic_coding`; 879 MB total) | Initial unauthenticated `yt-dlp` on `cloud-worker` hit `HTTP 403 Forbidden` (no bypass attempted); owner supplied the 12-video corpus + parallel multimodal Layer 1 synthesis (`layer1-video-audio-craft/`), and all 12/12 full episodes were inspected natively (frames + voice + silence + Vincent Rubinetti music + diegetic SFX) and integrated into Layer 1 & Layer 2. |

---

## 2. Quantitative A/B Results (`manim-cube`, `--low --no-sync`)

All 6 scenes compiled and rendered to verified `h264` (`yuv420p`, `854×480`, `30 fps`, `sync_status: "skipped"`):

| Stress Scene | Variant | Static Lint (`lint_manimgl_scene.py`) | Triggered Rules | Duration | File Size | Render Time | Visual Audit Findings |
|---|---|---|---|---:|---:|---:|---|
| **1. Optimization (Silver Stepsizes & KKT)** | Baseline A (`OptSilverBaselineA`) | 0 err, **7 warn** | `MGL-09`, `MGL-10`×3, `MGL-14`, `MGL-15`×2 | 3.40 s | 62 KB | 14 s | Bare white `Tex` collides with Y-axis ticks & zig-zag path; 9 rainbow hues; blunt formula pop; no waits |
| **1. Optimization (Silver Stepsizes & KKT)** | Treatment B (`OptSilverTreatmentB`) | **0 err, 0 warn** (`--strict` PASS) | None | 16.07 s | 232 KB | 111 s | Clean 2-zone split; concentric blue contours; red GD dims to 22% ghost; yellow Silver overshoots & snaps to `x*`; teal KKT tangent line + collinear normals; zero overlaps |
| **2. Transformer Self-Attention** | Baseline A (`AttentionBaselineA`) | 0 err, **6 warn** | `MGL-09`, `MGL-10`×2, `MGL-14`, `MGL-15`×2 | 3.20 s | 62 KB | 19 s | `Attention(Q,K,V)` physically overlaps matrix border; rainbow word boxes; unlabelled grid; zero dimming; no waits |
| **2. Transformer Self-Attention** | Treatment B (`AttentionTreatmentB`) | **0 err, 0 warn** (`--strict` PASS) | None | 16.40 s | 275 KB | 188 s | Persistent `Q=YELLOW`, `K=TEAL_C`, `V=RED_B`; non-active token & columns dim cleanly (`0.16–0.22`); soft alignment discs; coral-red `-\infty` mask → opacity-coded softmax; yellow column frame → `DeltaE` → `Attention(Q,K,V)` |
| **3. 3D Tangent Field on $S^2$ (Hairy Ball)** | Baseline A (`SphereFieldBaselineA`) | 0 err, **7 warn** | `MGL-08`, `MGL-09`, `MGL-10`, `MGL-11`, `MGL-12`, `MGL-13`, `MGL-14` | 3.40 s | 337 KB | 16 s | Unpinned title slices edge-on through 3D sphere; `\chi(S^2)=2` tilts sideways; `35*DEG` in `reorient()` collapses 3D view flat |
| **3. 3D Tangent Field on $S^2$ (Hairy Ball)** | Treatment B (`SphereFieldTreatmentB`) | **0 err, 0 warn** (`--strict` PASS) | None | 12.90 s | 1,674 KB | 57 s | Pinned 2D HUD (`fix_in_frame().set_z_index(10)`); translucent `Sphere` + `SurfaceMesh` with `.deactivate_depth_test()` (zero holes); uniform `fibonacci_sphere` `VectorField` (`apply_depth_test()`); `z_to_vector` tangent square gliding cleanly during smooth `reorient` orbit |

**Aggregate Lint Delta:** **20 anti-slop warnings → 0 errors / 0 warnings** (`-100%` defects under `--strict`).

---

## 3. Real Engine Gotchas Caught During Multimodal Visual Audit (Loop Step 5)

Visual frame-by-frame inspection of the initial Treatment B renders caught **four genuine ManimGL 1.7.2 (`wgpu`) footguns** that were immediately fixed in the scenes and fed back into the Layer 2 playbooks:

1. **`axes.get_parametric_curve(fn)` double-`c2p` shift:** `Axes.get_parametric_curve` applies `axes.c2p` internally; calling `axes.c2p` inside `fn` shifted the optimization contours completely off the left edge of the frame. Fixed using bare `ParametricCurve(lambda t: axes.c2p(...))` and documented in [dynamic-systems-and-updaters.md](../../library/media/manimgl-3b1b/references/playbooks/dynamic-systems-and-updaters.md).
2. **`LaggedStart((FadeTransform(...)))` requires `group_type=Group`:** `FadeTransform` wraps targets in a `Group`, causing `LaggedStart`'s default `VGroup` collector to raise `Only VMobjects can be passed into VGroup`. Fixed and documented in [choreography-and-staging.md](../../library/media/manimgl-3b1b/references/playbooks/choreography-and-staging.md).
3. **`Tex(..., color=...)` ignored vs `.set_fill(...)`:** Passing `color=TEAL_C` to `Tex`/`styled_tex` left glyph fills white (`#FFFFFF`); explicit `.set_fill(TEAL_C)` or `t2c` tinted them properly. Documented in [tex-and-algebra-morphing.md](../../library/media/manimgl-3b1b/references/playbooks/tex-and-algebra-morphing.md).
4. **Braced `t2c` `\special` collision inside `\frac` + stale DVI fallback:** Double-braced `t2c` keys (`\frac{{Q}{K}^T}`) next to `\!\left(` caused `pdflatex` `Missing delimiter` and silently reused the previous SVG (`update_eq`) in `AttentionTreatmentB`! Caught immediately on frame `00:14`, replaced with clean `t2c={"Q": YELLOW, "K": TEAL_C, "V": RED_B}` and `\frac{Q K^T}{\sqrt{d_k}}`, and documented in [tex-and-algebra-morphing.md](../../library/media/manimgl-3b1b/references/playbooks/tex-and-algebra-morphing.md).

---

## 4. Automated Verification & Blind Cross-Family Review

- **Linter unit tests:** `PYTHONDONTWRITEBYTECODE=1 pytest -o cache_dir=/tmp/pytest-cache library/media/manimgl-3b1b/scripts/test_lint_manimgl_scene.py` — **25/25 passed**.
- **Repository lint gates:** `python3 scripts/lint.py` — **PASS (0 errors)**; `catalog lint --root .` — **PASS (0 errors)**; `catalog eval --suite tests/routing-full-24.json --root .` — **160/160 passed**; `go test ./...` — **9/9 packages PASS**.
- **Blind cross-family review (`GPT-6.3 Astra`, `high`, read-only):** Pending initial pass (verdict recorded in the review commit below).
