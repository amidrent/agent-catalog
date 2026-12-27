# Production film: one question across cuts

Use this route for a narrated film, not for every isolated animation. The executable profile is deliberately narrow: 30 fps, hard cuts, spoken beats, a dark stage with one light label and saturated geometry. A storyboard can leave this profile (e.g. a long silent proof); do not claim it passed these gates.

## Write backwards from the final image

1. Draw the last frame first. What can the viewer now *do* that they could not do at the opening? Write that question in everyday language. Turn a tempting wrong answer into the first visible change. Keep one measure fixed so a second explanation can be tested.
2. Write each line aloud. Underline its operative verb and put that action in the same beat. During the wait let the viewer inspect the result. If the voice has to name three independent things, split the beat. Give the peak to the geometric explanation, not the notation.
3. At every cut, carry one edge, object, color and camera pose through the edit. Compare outgoing hold to incoming first frame at native resolution. List what vanishes and why in `metaphor`. A pan belongs *within* a take; name the new pose on exit. Never change screen position and semantic meaning on the same cut.
4. Name the falsifiable statement in each image. Bind its `claim` to a project oracle; compare `expected` to both the generating data and an independent observation. A correct number in JSON is not proof that the film shows it.

**Example treatment — The sliding roof.** Start with a rectangle between two dashed rails. Could leaning it make more room? Slide only its top. Keep the widened silhouette across the cut; tint the left corner gold. At the peak, carry that triangle across the blue body to plug the right notch. Hold. Retire the question before the count appears. Finish on eighteen cells; keep the gold seam, so the answer still explains itself.

| Global frames (exclusive end) | Voice | Action → hold | Before → after | Camera / claim |
|---|---|---|---|---|
| 0–120 | If we slide the roof, do we gain any space? | shear 90 → 30 | rectangle → wider silhouette | front / shear |
| 120–210 | Cut straight down from the corner. | isolate 60 → 30 | wider silhouette → removable corner | front / partition |
| 210–330 | Slide the gold piece across. It fits exactly. | carry 75 → 45 | removable corner → rectangle reassembled | front / translate |
| 330–450 | Count the squares. Six times three is still eighteen. | grid 75 → 45 | rectangle reassembled → area invariant | front / grid |

### What the archive actually measures

Local `manifest_full_1080p.jsonl`: 156 distinct video IDs, 176,591 seconds; 155 matched `subs-1080p` English SRTs by filename stem. The missing transcript is not a silent film. Of 56,486 cues, discard 11 nonpositive intervals and break adjacency at each. Median usable cue: **2.893 s**. Of 19,295 strictly positive gaps, median **0.620 s**. Per-film whitespace tokens in usable cues divided by full runtime: median **178.6 WPM**, P10–P90 **158.2–204.4**. Captions are not word alignments; blanks are not measured acoustic silence. Compare [the separate active-speech study](video-audio-craft.md).

Start with a roughly three-second spoken thought and a short breath. The sample uses 2.23–3.30 s cue windows and 0.70–0.97 s between cues. The 220 WPM ceiling and 1.5 s maximum dead air below are editorial alarms for this short format, not universal laws. A deliberate longer puzzle hold needs its own explicit audit, not dummy speech.

## Beat contract v1

UTF-8 JSON. Required top-level fields: integer `version: 1`, `fps: 30`, `frames` (exact total), nonempty `question`, `ending`, ordered `scenes` (at least two). Each has a unique ASCII `scene` class name, single-line `chapter` title without FFmetadata delimiters and a nonempty `beats` list. One complete beat:

```json
{
  "act": "peak", "before": "removable corner", "after": "rectangle reassembled",
  "metaphor": "Carry gold across the blue body to fill the right notch.",
  "camera": ["front", "front"], "play": 75, "wait": 45,
  "cue": [6, 105], "vo": "Slide the gold piece across. It fits exactly.",
  "claim": "translate", "expected": 18
}
```

- Start `hook`, build with `construct`, designate exactly one `peak`, optionally `resolve`, finish `end`. `before` and `after` must differ. Adjacent state and camera exit/entry strings must match, including across scenes. Check the actual visual match yourself.
- Time is integer frames. Every beat begins at the previous end. One top-level `self.play(..., run_time=2.5)` then `self.wait(1.5)` in `construct` corresponds to 75 + 45 frames. Use literal seconds, at least two play frames and 15–45 hold frames. No timing in loops, aliases, helpers, callbacks or branches. The AST verifier compares direct calls, not arbitrary Python behavior. Check actual take lengths too.
- `cue` is beat-relative, half-open, must start during the play and fit inside the beat. Use one printable line of plain speech per cue. SRT is numbered from 1, absolute times rounded independently to milliseconds, no markup. `claim` is a string key, `expected` a finite number, **never** an expression to execute.

## Offline conform and acceptance

Work outside the installation. Use trusted local files, a fresh workspace and the [worker render contract](cloud-cube-ops.md). `S` points to this skill's scripts. The planning step uses only Python 3.11+ stdlib. The render environment also provides NumPy, Pillow, FFmpeg (`concat`, `loudnorm`, H.264, AAC, mov_text) and ffprobe.

```sh
export PYTHONDONTWRITEBYTECODE=1
S="$(dirname "$(catalog show manimgl-3b1b --path)")/scripts"
python3 -B "$S/lint_manimgl_scene.py" film.py --strict
python3 -B "$S/beat_sheet.py" roof.json film.py > guide.srt
python3 -B "$S/beat_sheet.py" roof.json film.py --check-srt voice.srt
# Render each class serially under the same fresh project name, always --no-sync.
# TAKES is that project's output folder. Files are named SceneClass.mp4.
~/manim-cube/.venv/bin/python -B "$S/film_pipeline.py" roof.json film.py "$TAKES" voice.wav voice.srt master
```

Record or align authorized narration against `guide.srt`. Export a full-length mono PCM16 WAV, 48 kHz (1,600 samples per frame), including pauses. Do not trim an overrun or time-stretch mathematics to fit; rewrite, re-record or change the budget and re-render. No music or take audio is mixed. The example in the repository, `evals/3b1b-v3`, uses the local FFmpeg Flite voice for a reproducible scratch reading.

The [beat compiler](../scripts/beat_sheet.py) checks script and captions. The [conformer](../scripts/film_pipeline.py) verifies take dimensions and clock, concatenates video, embeds subtitles and frame-derived chapters, normalizes voice and stages the master. The [QA pass](../scripts/film_qa.py) reopens that MP4 before publishing `film.mp4`, `qa.json` and `contact.png` to a new directory:

- Compare frame count/rate, duration, start, chapters (1 ms), extracted SRT and AAC length (less than one frame tail). Measure −16 ±1 LUFS integrated and ≤−1 dBTP on the decode. Flag RMS above −45 dBFS outside cues (one frame tolerance), less than 35% activity per cue, >0.4 s onset/tail slack or >1.5 s continuous silence. This checks alignment, not spoken words; listen against the transcript.
- Rows are beats; columns are first, mid-action and mid-hold. Check full-resolution pixels before shrinking. Reject frozen start→hold, edge hits, <4% margin, weak or tiny labels (neutral RGB ≥180, height ≥3%, coverage ≥0.02%), missing colored artwork and label/art boxes closer than 1.5% of height. Colored pieces may overlap intentionally. This is not OCR, same-color collision detection or continuous-frame proof. For multiple labels, camera cuts or another palette, supply separate masks and thresholds before claiming a pass.
- Inspect the contact sheet, peaks, cuts and intervening motion yourself. Reconcile the project math oracles and [retention checklist](retention-and-audits.md) before delivery. Report actual coverage, not just the renderer exit status.
