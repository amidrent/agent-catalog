# Offline Worker Render Contract & Visual Audit Operations (`manim-cube`)

All ManimGL 1.7.2 (`wgpu` + Mesa Lavapipe Vulkan) renders run exclusively on `cloud-worker`. Never render on `cloud-hub` (4 GiB RAM) or a laptop.

---

## 1. Environment & Binding Invariants

- **Runtime:** `~/manim-cube/.venv/` (Python 3.12, `manimgl 1.7.2`, `wgpu 0.33.0`, PyAV, `xvfb-run`, `pdflatex`, `dvisvgm`, `ffmpeg`, `ffprobe`).
- **Extensions & Config:** `~/manim-cube/lib/manim_cube_ext.py` and `~/manim-cube/lib/custom_config.yml` (30 fps, `libx264`, `yuv420p`, `crf 18`, `Latin Modern Roman`).
- **Offline safety:** Always pass `--no-sync` to `~/manim-cube/bin/render-and-sync.sh` (and in catalog-managed runs, bind `manim-render --no-upload --no-sync` with network disabled and a serialized TeX cache lock). Never upload to Google Drive without explicit owner approval.

---

## 2. Standard Verification Workflow

### Step A — Static Anti-Slop Lint (Before Rendering)
```sh
export PYTHONDONTWRITEBYTECODE=1
python3 -B library/media/manimgl-3b1b/scripts/lint_manimgl_scene.py path/to/scene.py
```
Require `0` `ERROR`s before launching Xvfb/Lavapipe. Pass `--strict` to fail on `WARN`s as well, or `--json` for CI/eval pipelines.

### Step B — Low-Res Iteration Render (`480p`, `--low --no-sync`)
```sh
~/manim-cube/bin/render-and-sync.sh <project> path/to/scene.py <SceneName> --low --no-sync --json
```
Output is written atomically to `~/manim-cube/out/<project>/<SceneName>.mp4` after internal `ffprobe` validation (`width > 0`, `height > 0`, `duration > 0`, `size > 0`).

### Step C — Independent `ffprobe` + Keyframe Audit Strip (`ffmpeg`)
Never trust exit code `0` alone — a valid `.mp4` can still be blank, overlapped, or clipped. Extract beat keyframes and inspect both the video and frames visually:
```sh
MP4="$HOME/manim-cube/out/<project>/<SceneName>.mp4"
OUT="/tmp/audit-<SceneName>"
mkdir -p "$OUT"

ffprobe -v error -select_streams v:0 -count_frames \
  -show_entries stream=width,height,nb_read_frames,codec_name:format=duration,size \
  -of json "$MP4"

# Extract 1 keyframe every 2 seconds plus a 3x2 contact sheet
ffmpeg -y -v error -i "$MP4" -vf "fps=0.5" "$OUT/kf_%03d.png"
ffmpeg -y -v error -i "$MP4" -vf "fps=0.5,scale=640:-1,tile=3x2" -frames:v 1 "$OUT/sheet.png"
```
Inspect `$MP4` (frames) and `$OUT/kf_*.png` natively with multimodal vision and check:
1. Background theme applied cleanly (`apply_theme`, no unexpected blank/white flicker).
2. Zero text-over-curve collisions (readable backstroke everywhere) and zero frame-edge clipping.
3. No 3D depth-test cutouts on translucent `Surface`/`SurfaceMesh` shells; HUD stays pinned across camera moves.
4. Smooth motion cadence with visible settled frames (`0.6–1.5s` pauses) and zero orphaned mobjects.

### Step D — Final Render (`1080p` / `4K`, `--no-sync`)
```sh
~/manim-cube/bin/render-and-sync.sh <project> path/to/scene.py <SceneName> --hd --no-sync
# Options: --low (480p), --med (720p), --hd (1080p), --uhd (4K), --fps 60, --theme 3b1b|ink|paper
```

---

## 3. Troubleshooting Common Worker Failures

| Failure Symptom | Cause | Fix |
|---|---|---|
| Render hangs indefinitely | Interactive flag `-e` or `-p` passed under Xvfb | Always render through `render-and-sync.sh` (forces `-w --quiet`) |
| `pdflatex` / `dvisvgm` error on valid math | Non-raw string (`"\frac"`) or concurrent TeX cache write | Prefix `R"..."`, serialize renders, use `\lVert`/`\rVert` for norms |
| Background stays black under `--theme paper` | Scene set `self.camera.background_color` instead of `apply_theme(self)` | Call `apply_theme(self)` as line 1 of `construct()` |
| Translucent 3D sphere shows black holes | `wgpu` depth test active on translucent surface/mesh | Call `.deactivate_depth_test()` on both `Surface` and `SurfaceMesh` |
| `AttributeError: 'Group' object has no attribute 'set_backstroke'` | `set_backstroke` exists on `VMobject`/`VGroup`, not `Group` | Apply `.set_backstroke(backstroke_color(), 4)` to individual `Tex`/`Text`/`VGroup` children |
| `always_redraw` object pops in instantly | Missing `suspend_mobject_updating=True` | Pass `suspend_mobject_updating=True` to `FadeIn`/`ShowCreation`/`Write`/`FadeOut` |
