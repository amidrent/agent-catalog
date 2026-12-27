# Retention & Pre-Send Audits (Mandatory Step 5 Gate)

Per-shot aesthetics, clean `styled_tex`, and even a passing AST lint score **each individual frame**. A viewer does not click away because one arrow lacked a glow — a viewer leaves because the **sequence goes numb**: the premise was never paid off, two neighboring beats teach the exact same intuition, a wall of algebra landed before geometry earned it, or the scene stopped on whatever frame the duration counter hit.

This file is the **piece-level audit** adapted from Serge Shima's `retention.md` to 3Blue1Brown mathematical essays and ManimGL scenes. Run it **before sending any deliverable (Modes A–E)**.

---

## 1. Subordination Table (Never Break Intentional 3b1b Choices)

When a retention heuristic below conflicts with a deliberate 3Blue1Brown choice in this table, **the row wins**:

| Already Chosen | What Retention Does |
|---|---|
| **Contemplative Visual Hold** (`WindmillTilings` 17 s static hold, `grover` 19 s table, `matrix-exponents` 19.3 s stream flow) | Keep the hold. Do NOT inject jittery animations or fake camera zooms to "avoid stillness." Confirm the hold sits *after* a concrete shift (proof verification, side-by-side synthesis). |
| **Pure-Visual Wordless Essay / Immersion** (`SudaneseBand`, `MandelbrotZoom`, `WindmillTilings` 45 s wordless stretch) | Keep zero text. Grade progression strictly through geometric state changes, color spotlight shifts, and camera framing. |
| **Live Lecture / 0%-Music Piece** (`cauchy_beautiful`, classroom Manim clips) | Boundary audio shift is diegetic (pause, click, verbal turn) or purely visual. Never invent a music score for a no-music brief. |
| **Single Short Standalone Clip (`≤ 20 s`)** | Do not manufacture artificial multi-act sub-blocks. Run the **Non-Progressive Beat Test**, **Peak-End Aha-Moment**, **Active Focus ≤ 1**, and **Code/Math/Visual Gates** directly on its 3–6 beats. |
| **Toy → Hard Escalation Repeat** (`colliding_blocks_v2`: `1 → 10 → 100 → 10^6 kg` at fixed pixel coordinates) | Keep the spatial repeat — each pass escalates the parameter and reveals a new digit of $\pi$. Cut only a repeat at the *same* complexity delivering the *same* fact. |
| **Delayed Silent Aperture Logo / Pause-Before-Impact** (`2.0–3.5 s` silence) | Keep the pause. Never cut a single breath before a Peak "Aha!" reveal; cut only duplicated empty waits. |
| **Persistent Semantic `T2C` Color Map & Background Ghost Grid** | Never treat persistent color locks or dimmed ghost grids as "repetition." They are spatial continuity anchors. |

---

## 2. The Three-Job Check (Per Beat)

Every beat on a storyboard or in `construct()` MUST perform at least one of three jobs. If it performs none, delete it:
1. **Shift Intuition (Emotion / Understanding):** Resolve confusion, trigger surprise, expose a contradiction, or snap two representations into equivalence.
2. **Advance Visual Construction:** Add a mathematically necessary geometric object, morph a concrete diagram into its algebraic compression, or execute a real parameter sweep.
3. **Raise Cognitive Stake / Reframe:** Introduce the obstacle (e.g., `det = 0` collapse, causal mask $-\infty$, north-pole arrow clumping, $13,002$-D intractability) that motivates the next representation upgrade.

*"Pretty rotating 3D axes"* and *"decorative formula pop-in"* are **not** jobs — they are wallpaper.

---

## 3. Non-Progressive Beat Test (Mandatory)

A beat can carry a valid job tag and **still stall the viewer** when two consecutive beats leave the viewer in the same state of understanding.

For every beat (or scene segment), write the exact state pair:
```text
Beat k: Viewer Understanding Before -> Viewer Understanding After
        Visual / Geometric State Before -> Visual / Geometric State After
```
- **Rule:** If both states are unchanged — **cut the beat or merge/rewrite it**.
- **Common Manim/AI-slop stalls caught by this test:**
  - Explaining a formula in prose *after* showing the formula, while nothing on screen moves or highlights.
  - Orbiting a 3D surface a second time from another angle without revealing a new geometric feature (self-intersection, pole singularity, cross-section).
  - Running three separate `FadeIn` beats for three axes/labels that carry one single conceptual step (collapse into one choreographed `LaggedStart` or `time_span` beat).
  - Repeating a Toy Case at the same scale without escalating or generalizing.

---

## 4. Peak-End Rule (`Peak "Aha!" Frame` + `Ending Image`)

Every piece — whether a 12-second standalone ManimGL scene or a 30-minute video treatment — MUST explicitly designate **two distinct frames** (they may coincide only in a single-reveal short):

1. **Peak "Aha!" Frame:** The single strongest geometric/conceptual snap where the core premise pays off (equivalent to the YouTube replay-heatmap `1.00` peak: e.g., unit square area = `|det(A)|`, causal column softmax weights lighting up `V_1` & `V_2`, KKT gradient aligning cleanly with the active boundary normal, winding-machine center-of-mass jumping at resonance $f = 2\text{ Hz}$). Give this frame the highest contrast (`Active Focus = 1`), cleanest geometry, and a `0.8–1.5 s` post-reveal silent breath.
2. **Ending Image:** A deliberate closing landing frame — **never** whatever cluttered intermediate state happened to be on screen when the script ended. Examples:
   - Demoted summary diagram + crisp color-locked takeaway equation centered cleanly (`print_gallery 39:29`).
   - Clean equivalence / synthesis card (`colliding_blocks_v2 24:29`, `inscribed_rect 25:42`).
   - Calm resolved trajectory settled at equilibrium (`OptSilverTreatmentB` comparing `f(x_7)` residuals cleanly with zero overlap).

---

## 5. Three-Level Piece Pass (For Storyboards, Treatments & Multi-Beat Scenes)

1. **Mechanical (Can the viewer follow without guessing?):**
   - State the **Premise** in **1 sentence** a smart student outside the subfield can repeat back.
   - Verify **Algebra Strictly After Geometry**: zero cold formulas before visual intuition is earned.
   - Verify **Readability Holds**: any equation, matrix, or labeled diagram the viewer must parse stays steady for at least `1.5–3.0 s` (never flash a dense equation for `0.4 s`).
2. **Experiential (Does every block pay a distinct gift?):**
   - Assign each 5–15 s block **one gift** (a concrete insight or emotional shift: *puzzle*, *toy clarity*, *crack/obstacle*, *aha reframe*, *formal compression*, *synthesis*).
   - Two neighboring blocks with the same gift are waste — cut or sharpen one (except escalations in §1).
   - **Sound / Pacing Arc (Modes B–D):** Each block names its cadence (`motion`, `silent breath`, `static hold`), audio layer (`music stem shift` vs `diegetic SFX` vs `0%-music lecture`), and boundary change so neighbouring blocks cannot be swapped without breaking contrast.
3. **Wide-Appeal Math Filter (Keep the Concrete Particular, Cut Unshown Jargon):**
   - Never rely on an unexplained acronym, symbol, or domain term (`"by KKT complementary slackness"`, `"apply stereographic pull-back"`) before showing the physical fact on screen (gradient aligned with constraint normal, projecting from the North Pole onto the floor plane).
   - Keep the concrete particular (`8-word sentence`, `210 people`, `1 L/s fountain`, `4×4 bit square`); cut unmotivated glossary words.
4. **Two Enjoyments:**
   - **Hedonic (Perceptual craft):** Crisp `#000000` contrast, fluid `TransformFromCopy` morphs, glowing focal markers, calibrated `0.8–1.5 s` stillness, diegetic clacks/swells.
   - **Eudaimonic (Intellectual ownership):** The viewer leaves able to *re-derive* or *see* the theorem on their own next time they meet it.

---

## 6. Ten-Point Fail-Closed Pre-Send Checklist

Run every applicable check before delivering output. Fix any failed row before sending:

- [ ] **1. One-sentence Premise & Toy Case** stated explicitly; algebra arrives *after* geometry.
- [ ] **2. Non-Progressive Beat Test passed:** every beat specifies `Viewer State Before → After` with a genuine shift (intentional contemplative holds explicitly labeled).
- [ ] **3. Peak "Aha!" Frame & Ending Image** both designated explicitly (neither is a leftover last frame).
- [ ] **4. Active Focus ≤ 1:** at every beat, only one focal element/pair sits at `100%` contrast; secondary context dimmed `0.15–0.35`.
- [ ] **5. Zero Orphaned Mobjects:** every added object has an explicit fate (dim, demote-to-corner, morph, or `FadeOut`/`remove_all_except`).
- [ ] **6. Semantic Color Lock (`≤ 4` chromatic hues):** persistent `T2C` map across visuals and equations; zero legend boxes (unless one-shot encoded and deleted).
- [ ] **7. Dual-Background & Pacing Discipline:** `#000000` (or `apply_theme` gradient) for live math, `#1A1A1A` for meta/recap cards; `0.6–1.5 s` breathing waits after every reveal; motivated camera only.
- [ ] **8. Engine Purity (Mode A / Code Audit):** 0 ManimCE, 0 pre-2020 Cairo, 0 ModernGL GLSL, 0 `custom/` imports; `lint_manimgl_scene.py --strict` exits `0` (**0 ERROR / 0 WARN**).
- [ ] **9. Independent Math Verification (Mode A):** every displayed formula, matrix, softmax weight, trajectory, integral, probability, or switching time is numerically verified against an independent Python oracle (zero hand-typed fake numbers!).
- [ ] **10. Visual Keyframe Inspection (Mode A when rendered):** `ffprobe` verifies valid stream + extracted `ffmpeg` keyframes inspected visually with **0** text/curve overlap, **0** frame-edge clipping, **0** translucent 3D depth-test holes, and pinned HUD across all camera moves.
