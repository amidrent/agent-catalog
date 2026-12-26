# Evaluation Report: `manimgl-3b1b` v2 Full Canon (`2015–2026`) on `ManimGL 1.7.2 wgpu`

End-to-end engineering, mathematical, and visual evaluation of the flagship **3Blue1Brown × ManimGL v2 (`v2.1.0`)** skill in [library/media/manimgl-3b1b/](../../library/media/manimgl-3b1b/INDEX.md). Heavy `.mp4` renders and extracted `3×2` `.png` contact sheets are kept outside git in `/tmp/eval-3b1b-v2/` and `~/manim-cube/out/eval-3b1b-v2/` (`--no-sync`).

---

## 1. Full 12-Year Canon Coverage & Honesty Log (`2015–2026`)

| Artifact / Source | Verified Coverage | Notes |
|---|---|---|
| `3b1b/videos` full Python codebase (`_2015.._2026` + `once_useful_constructs/` + `custom/` + `outside_videos/`) | **443 / 443** `.py` files (**251** classic `2015–2020` + **192** modern `2021–2026`), **7,381** `Scene` classes (**4,498** + **2,883**) | 100% AST-inventoried (`3` genuine source syntax errors flagged explicitly in the shard inventories) |
| Timed English captions (`3b1b/captions/2015..2024`) | **153** English `sentence_timings.json` files (**155** `transcript.txt`) verified on `cloud-worker` | Grounded WPM, inter-sentence pause distributions, and verbatim quotes (`MM:SS`) across classic & modern series |
| Natively inspected video + audio (`frames + audio`) | **19** real 2024–2026 episodes/clips (**12/12** full 2024–2026 episodes in Layer 1 + **7** additional 2025–2026 clips in Shard C+D) + **23** official website MP4 clips | Grounded `#000000` vs `#1A1A1A` dual-background grammar, delayed silent logo, Rubinetti ducking, `WindmillTilings` 45 s wordless / 17 s+15 s static holds, `RobotEncodings`, `CoreDiagrm`, `DampedSpringSolutionsOnSPlane` |
| Unified FTS5 Canon Atlas ([data/3b1b_atlas_v2.jsonl](../../library/media/manimgl-3b1b/data/3b1b_atlas_v2.jsonl)) | **471** unique verified records (**177** Shard A+B classic + **241** Shard C+D modern + **53** Layer 1 video+audio beats), **229** unique source files, **172** video slugs, `730 KB` diffable JSONL (zero binaries in git) | Built deterministically by [build_3b1b_atlas.py](../../library/media/manimgl-3b1b/scripts/build_3b1b_atlas.py) with `--verify-ast` (`0` errors, `0` duplicate IDs, `0` banned Cairo/ManimCE/bare `AnimatedStreamLines` tokens, `0` PII); cached SQLite FTS5 BM25 query via [search_3b1b.py](../../library/media/manimgl-3b1b/scripts/search_3b1b.py) runs in `~2.3 ms` |
| 5-Layer Skill Architecture | Layer 0 [SKILL.md](../../library/media/manimgl-3b1b/SKILL.md) (**58 lines**, strictly `≤ 120` lines) + **6** Layer 1 craft/dramaturgy/audit guides + **10** Layer 2 playbooks (`01..10`) + Layer 3 FTS5 Atlas & AST linter | Enforces Shima-style `Mandatory Reading Order`, 4 hybrid roles, `Non-Progressive Beat Test`, `Peak-End`, `Active Focus ≤ 1`, contrastive De-Slop, and Output Modes `A–E` (works with or without rendering) |

---

## 2. Ten-Scene Live Render, Math Oracle & Visual Audit Matrix (`ManimGL 1.7.2 wgpu`)

Every scene passed [lint_manimgl_scene.py](../../library/media/manimgl-3b1b/scripts/lint_manimgl_scene.py) `--strict` (**0 ERROR / 0 WARN**), passed the independent stdlib mathematical oracle [verify_eval_math.py](verify_eval_math.py) (**10/10 PASS** under both system `python3` and `manim-cube/.venv`), rendered live via `render-and-sync.sh ... --no-sync` (`h264`, `yuv420p`, `30 fps`, Lavapipe Vulkan), and was inspected visually across 6 evenly-spaced frames (`3×2` contact sheets in `/tmp/eval-3b1b-v2/sheets/`):

| # | Genre & Scene | Quality / Res | Duration | Size | Render | Strict Lint | Math Oracle & Visual Inspection Verdict |
|---|---|---|---:|---:|---:|---|---|
| 01 | **Optimization:** [01_opt_silver_kkt.py](scenes/01_opt_silver_kkt.py) (`OptSilverKktScene`) | **`--hd`** (`1920×1080`) | `13.4 s` | `665 KB` | `89 s` | `0 err / 0 warn` | Exact Altschuler–Parrilo Silver-7 (`0.064`) vs `1/L` GD (`0.308`, `4.81×` lower loss); strictly isotropic axes with collinear KKT normals ($\mu^* = 16/41 \approx 0.390$) on $2x+3y\ge 2$; 0 overlap/clip |
| 02 | **ML:** [02_ml_transformer_attention.py](scenes/02_ml_transformer_attention.py) (`TransformerAttentionScene`) | **`--hd`** (`1920×1080`) | `12.8 s` | `833 KB` | `127 s` | `0 err / 0 warn` | Exact 4×4 column-wise causal softmax (`err < 1e-15`), col 2 spotlight `[0.40, 0.55, 0.05, 0.00]` (`sum = 1.00`), inactive cols dimmed `0.18`, full color-coded Vaswani formula at bottom; 0 overlap |
| 03 | **3D / WGSL:** [03_3d_wgsl_sphere_field.py](scenes/03_3d_wgsl_sphere_field.py) + [.wgsl](scenes/03_3d_wgsl_sphere_field.wgsl) (`SphereWgslFieldScene`) | **`--hd`** (`1920×1080`) | `10.4 s` | `3,049 KB` | `53 s` | `0 err / 0 warn` | Live custom WGSL `WaveFieldQuad` ripples below translucent `Sphere` + `SurfaceMesh` (`.deactivate_depth_test()`, 0 holes), `fibonacci_sphere` field (`max|p·v|=0`), gliding `z_to_vector` patch, pinned HUD |
| 04 | **Linear Algebra:** [04_linalg_determinant_area.py](scenes/04_linalg_determinant_area.py) (`DeterminantAreaScene`) | `--med` (`1280×720`) | `13.5 s` | `2,324 KB` | `87 s` | `0 err / 0 warn` | Ghost grid + basis vectors (`GREEN_C`/`RED_C`) + yellow unit square scaling `det(A)=+2.5`, then clean inversion through 0-area line to flipped red parallelogram `det(B)=-2.5` |
| 05 | **Calculus:** [05_calculus_local_linearity_integral.py](scenes/05_calculus_local_linearity_integral.py) (`CalculusLocalLinearityScene`) | `--med` (`1280×720`) | `15.5 s` | `238 KB` | `35 s` | `0 err / 0 warn` | Live `make_number_changeable` secant slope converging to exact $f'(2)=1.00$, clean transition to shaded integral $\int_0^3 f(x)\,dx = 3.75$ + glowing `dA` strip + $dA/dx = f(x)$; 0 clipping |
| 06 | **Probability:** [06_probability_bayes_area.py](scenes/06_probability_bayes_area.py) (`BayesAreaGeometryScene`) | `--med` (`1280×720`) | `12.7 s` | `354 KB` | `35 s` | `0 err / 0 warn` | Pure unit-square area geometry first (0 cold formulas); rejected bottom blocks dim to `0.14`, growing exact $P(H\mid E) = 17/29 \approx 58.6\%$ from surviving blue/teal bars |
| 07 | **Conformal Map:** [07_conformal_print_gallery_uv.py](scenes/07_conformal_print_gallery_uv.py) (`ConformalLogUvScene`) | `--med` (`1280×720`) | `12.2 s` | `599 KB` | `38 s` | `0 err / 0 warn` | Live `TexturedSurface.set_image_coords_by_uv_func` unwrapping concentric rings into horizontal `log(z)` bands + conformal `w -> exp(w)` sector preserving `90°` angles (Cauchy–Riemann `<1e-7`) |
| 08 | **Dynamical System:** [08_dynamics_phase_streamlines.py](scenes/08_dynamics_phase_streamlines.py) (`PhasePortraitStreamlinesScene`) | `--med` (`1280×720`) | `11.5 s` | `1,571 KB` | `76 s` | `0 err / 0 warn` | Live `SafeAnimatedStreamLines` + dimmed `VectorField` + RK4 particle with glowing `TracingTail` spiraling into `(0, 0)` while live energy drops monotonically (`1.69 -> 0.14`, $\dot{E}=-\mu\omega^2$) |
| 09 | **Info Theory:** [09_infotheory_entropy_square.py](scenes/09_infotheory_entropy_square.py) (`EntropyAreaCodingScene`) | `--med` (`1280×720`) | `9.5 s` | `390 KB` | `58 s` | `0 err / 0 warn` | Width=$p_i$ ($\frac{1}{2},\frac{1}{4},\frac{1}{8},\frac{1}{8}$), height=$\ell_i$ (`1,2,3,3` bits), Kraft=`1.0`, exact $H=E[\ell]=1.75$ bits vs dashed `2.00`-bit baseline (`saves 0.25 bits/symbol`); 0 overlap |
| 10 | **Optimal Control (BSU):** [10_optimal_control_pontryagin.py](scenes/10_optimal_control_pontryagin.py) (`PontryaginMaxPrincipleScene`) | **`--hd`** (`1920×1080`) | `13.0 s` | `392 KB` | `102 s` | `0 err / 0 warn` | Double integrator $(2,0)\to(0,0)$: switching parabola $x_1=-\frac{1}{2}x_2|x_2|$, live rotating adjoint $\vec{\psi}(t)$, exact switch $t_s=\sqrt{2}$, $T^*=2\sqrt{2}$, synchronized $\psi_2(t)$ & $u^*(t)$, $H\equiv 0$ (`<1e-13`) |

---

## 3. Real `ManimGL 1.7.2 wgpu` Footguns Discovered Live & Fed Back Into Playbooks

1. **WGSL `quad_corners.wgsl` & `project_point.wgsl` exact signatures:** `quad_corner(index)` (not `quad_corner_index`), guarded by `if (index >= VERTS_PER_QUAD)`, and `let projection = project_point(pt); out.position = projection.position; out.clip_distances = projection.clip_distances;` (fixed in [03_3d_wgsl_sphere_field.wgsl](scenes/03_3d_wgsl_sphere_field.wgsl) and [Playbook 07](../../library/media/manimgl-3b1b/references/playbooks/07-wgsl-shaders-and-conformal-maps.md)).
2. **Silent stale-SVG reuse on `\!\left(` with `t2c`:** `\text{softmax}\!\left(\frac{Q K^T}{\sqrt{d_k}}\right)` silently failed `pdflatex` under labelled-SVG `t2c` and reused the prior cached SVG without raising! Omitting `\!` compiled all 35 glyphs cleanly (caught visually on Scene 02 and documented in [Playbook 03](../../library/media/manimgl-3b1b/references/playbooks/03-probability-infotheory-and-ml.md) & [Playbook 04](../../library/media/manimgl-3b1b/references/playbooks/04-tex-and-algebra-morphing.md)).
3. **`ApplyMatrix` lacks `about_point=`:** For shifted `NumberPlane` groups, call `group.animate.apply_matrix(M, about_point=origin)` rather than `ApplyMatrix(M, group, about_point=origin)` (caught on Scene 04 and added to [Playbook 01](../../library/media/manimgl-3b1b/references/playbooks/01-linear-algebra-and-matrices.md)).
4. **`TransformFromCopy` on a `make_number_changeable` `Tex`:** Raises `ValueError` in `StructuredArray.interpolate` due to mismatched `DecimalNumber` point layout; source `TransformFromCopy` from a static `Tex` or clear updaters + `FadeTransform` (caught on Scene 08 and added to [Playbook 04](../../library/media/manimgl-3b1b/references/playbooks/04-tex-and-algebra-morphing.md)).

---

## 4. Automated Repository L1 & Blind Cross-Family L2 Audit

- **Pytest (Linter + Atlas Builder + FTS5 Search):** `54/54 passed` (`0.86 s`).
- **Math Oracle (`verify_eval_math.py`):** `10/10 passed` (both system `python3` and `manim-cube/.venv`).
- **Static Scene Lint (`lint_manimgl_scene.py --strict`):** `10/10 scenes`, `0` errors, `0` warnings.
- **Repository Gates:** `python3 scripts/lint.py` PASS (`0` errors); `catalog lint --root .` PASS (`0` errors, `0` PII/secrets); `catalog eval --suite tests/routing-full-24.json --root .` `160/160` passed; `go test ./...` `9/9` packages PASS; `git diff --check` clean.
- **Blind Cross-Family L2 Review (`GPT-6.3 Astra`, `high`, strictly read-only):** Pending final run on committed SHA.
