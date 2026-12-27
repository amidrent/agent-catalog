# Production film acceptance — The sliding roof

[Skill](../../library/media/manimgl-3b1b/INDEX.md) · [Beat and delivery contract](../../library/media/manimgl-3b1b/references/production-film.md) · [Storyboard](roof.json) · [Manim takes](film.py) · [Geometry](geometry.py)

The question is whether a wider silhouette means a larger area. Hold the rails fixed, lean the roof, cut off one corner, fit it into the opposite notch and only then count the unit cells. The peak is the fit at 9.5 s; the ending image keeps the gold seam inside the grid. No archive video or voice samples are used.

## Reproduce offline

From the repository root on the render worker, with the existing ManimGL 1.7.2 cube, FFmpeg with Flite, ffprobe, Pillow and NumPy:

```sh
export PYTHONDONTWRITEBYTECODE=1
python3 -B evals/3b1b-v3/corpus.py
python3 -B -m pytest -q -p no:cacheprovider library/media/manimgl-3b1b/scripts evals/3b1b-v3
OUT=$(mktemp -d)
~/manim-cube/.venv/bin/python -B evals/3b1b-v3/evaluate.py "$OUT/roof"
```

[Evaluation](evaluate.py) renders serially in a fresh project using `--med --theme 3b1b --no-sync`. Keep its receipts. For an explicit edit-only replay add `--takes DIR` pointing at the same three rendered classes; this is not a fresh render. The output path must be new. Inspect `voice.srt`, `voice.wav`, `master/film.mp4`, `master/contact.png`, `master/qa.json` and `master/chapters.ffmeta` outside Git. The scratch narration is offline `flite=voice=slt`, not a human recording; if a different build changes its timing, re-time instead of truncating it.

## Measurements on the worker

| Check | Observed |
|---|---|
| [Local archive census](corpus.py) | 156 unique IDs; 155 English SRTs; 56,475 usable cues, 11 nonpositive discarded. Median duration 2,893 ms, median positive gap 620 ms. |
| Clock | `Lean` 120 frames + `Dissect` 210 + `Count` 120 = 450 at 30 fps, 15.000 s, H.264 1280×720. Chapters `[0,4)`, `[4,11)`, `[11,15)` s. All four text/timing cues round-trip through mov_text. |
| Audio | Mono AAC 48 kHz, decoded −16.42 LUFS integrated, −3.48 dBTP; longest inactive interval 37 frames at −45 dBFS. |
| Picture | 12 native-resolution tiles (start, mid-action, settled for each beat), 4% margin, no label/art box collisions or clipping detected. Inspected the sheet; the equation enters after the question retires, not on top of it. |
| Math A | Signed polygon areas on the actual vertices: 18 before and after shear, 15 + 3 before and after translation. Shared seam endpoints coincide. All four storyboard claims bind in order. |
| Math B | Count colored pixels at frames 105, 195, 307, 427; divide by 90² px² per unit. Measured 18.245, 18.249, 18.238, 17.322 (absolute tolerance 0.85 for outline and black grid). Independently require five vertical and two horizontal internal rulings at unit spacing in the last image. |
| Negative controls | [19 clock tests](test_beats.py) including positive paths, offsetting play errors, dynamic timing, caption drift, state discontinuity and pacing. Nine injected AV/math faults rejected: edge, margin, faint, tiny, collision, silence, shifted VO, false raster count and wrong grid. |

This is a sampled, palette-specific test, not OCR, speech recognition or a guarantee about every intervening frame. A visual collision between two objects in the same mask is outside the detector. The exact geometry check and decoded-pixel check intentionally have different error modes.

## Regression commands

```sh
export PYTHONDONTWRITEBYTECODE=1
S=library/media/manimgl-3b1b/scripts
python3 -B "$S/build_3b1b_atlas.py" --check
python3 -B "$S/lint_manimgl_scene.py" --strict evals/3b1b-v2/scenes/[0-9]*.py
python3 -B evals/3b1b-v2/verify_eval_math.py
~/manim-cube/.venv/bin/python -B evals/3b1b-v2/verify_eval_math.py
python3 -B scripts/lint.py
go test ./...
BIN=$(mktemp -d)/catalog
go build -o "$BIN" ./cmd/catalog
"$BIN" lint --root .
"$BIN" eval --root . --suite tests/routing-full-24.json
```

The [search regression](../../cmd/catalog/main_test.go) introduces binary cache debris in a disposable copy. Search and show retain the same content pin. Links posing as bytecode fail. Only `search`, `show`, `list` and `eval` use discovery snapshots; lint, runtime, transaction, sync and release verification remain strict. Never put test caches into a live release.
