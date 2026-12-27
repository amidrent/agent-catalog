# 3Blue1Brown × ManimGL v3 (Production Film Pipeline · Full Canon 2015–2026)

- [Layer 0: Thin Router, Mandatory Reading Order & Output Modes A–E](SKILL.md)
- [Catalog metadata](catalog.json)

## Production: multiple scenes, one clock

- [Film direction, beat schema and delivery contract](references/production-film.md)
- [Beat compiler, scene timing and SRT verification](scripts/beat_sheet.py)
- [FFmpeg assembly and chapter sync](scripts/film_pipeline.py)
- [Decoded audio and contact-sheet QA](scripts/film_qa.py)

## Layer 1: Directing, Roles, Pedagogy, Retention & De-Slop

- [Role modes & output templates (Modes A–E)](references/role-modes.md)
- [Pedagogy & visual economy (12-year zero-excess contract)](references/pedagogy-and-visual-economy.md)
- [Video & audio craft (editing, silence, Rubinetti music & diegetic SFX)](references/video-audio-craft.md)
- [Retention & pre-send audits (Step 5: Non-Progressive Beat Test & Peak-End)](references/retention-and-audits.md)
- [De-Slop & invariants (contrastive craft table, engine barrier & MGL-01..MGL-15)](references/de-slop-and-invariants.md)
- [API evolution 2015–2026 (Cairo → ModernGL → wgpu 1.7.2 internals)](references/api-evolution-2015-2026.md)
- [Case studies 2024–2026 (10 scenes synced to timestamps & manim-cube ports)](references/case-studies-2024-2026.md)
- [Offline worker render contract & visual audit ops (`manim-cube`)](references/cloud-cube-ops.md)

## Layer 2: Ten Verified `ManimGL 1.7.2 wgpu` Playbooks

- [Playbook 01: Linear algebra & matrices (EoLA → wgpu)](references/playbooks/01-linear-algebra-and-matrices.md)
- [Playbook 02: Calculus, differential equations, Fourier & Laplace](references/playbooks/02-calculus-diffeq-and-integrals.md)
- [Playbook 03: Probability, information theory & machine learning](references/playbooks/03-probability-infotheory-and-ml.md)
- [Playbook 04: TeX & algebra morphing](references/playbooks/04-tex-and-algebra-morphing.md)
- [Playbook 05: Dynamic systems, updaters & vector fields](references/playbooks/05-dynamic-systems-and-updaters.md)
- [Playbook 06: 3D camera, surfaces & clip planes](references/playbooks/06-3d-camera-and-surfaces.md)
- [Playbook 07: WGSL shaders, conformal maps, fractals & media](references/playbooks/07-wgsl-shaders-and-conformal-maps.md)
- [Playbook 08: Physics, optics, waves & quantum reflections](references/playbooks/08-physics-optics-and-waves.md)
- [Playbook 09: Choreography, staging & `#1A1A1A` meta-layer](references/playbooks/09-choreography-staging-and-meta-layer.md)
- [Playbook 10: Cairo (2015–2020) & `custom/` → wgpu 1.7.2 migration](references/playbooks/10-cairo-to-wgpu-migration.md)

## Layer 3: Full 2015–2026 FTS5 Canon Atlas & Static Anti-Slop Linter

- [Unified 2015–2026 3b1b JSONL atlas (471 AST/video-verified entries)](data/3b1b_atlas_v2.jsonl)
- [Deterministic atlas builder & validator](scripts/build_3b1b_atlas.py)
- [SQLite FTS5 BM25 search CLI (<10 ms cached)](scripts/search_3b1b.py)
- [Static anti-slop AST linter (`MGL-01..MGL-15`, stdlib Python)](scripts/lint_manimgl_scene.py)
- [Linter pytest suite](scripts/test_lint_manimgl_scene.py)
- [Atlas builder & FTS5 search pytest suite](scripts/test_3b1b_atlas.py)
