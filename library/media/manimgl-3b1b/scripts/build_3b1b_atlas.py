#!/usr/bin/env python3
"""Deterministic builder and validator for the unified 2015-2026 3Blue1Brown FTS5 atlas.

Combines three validated corpus artifacts into a single diffable JSONL file
(`../data/3b1b_atlas_v2.jsonl`, zero binaries in git):
  1. Shard A+B (2015-2020): 177 classic-era AST-verified scene records
  2. Shard C+D (2021-2026): 241 modern-era AST-verified scene records
  3. Layer 1 (2024-2026):    53 natively watched video+audio dramaturgy beats

Enforces fail-closed gates:
  - 0 duplicate IDs
  - 100% canonical 19-field schema compliance
  - 0 banned legacy/Cairo/ManimCE tokens in `modern_wgpu_pattern`
  - 0 personal host paths or email/secret leaks
  - Optional `--verify-ast` check against a local `3b1b/videos` checkout

Usage:
  python3 -B build_3b1b_atlas.py --corpus ~/.local/share/3b1b-research-corpus --verify-ast
  python3 -B build_3b1b_atlas.py --check
"""

from __future__ import annotations

import argparse
import ast
import json
import re
import sys
import warnings
from pathlib import Path
from typing import Any

SCRIPT_DIR = Path(__file__).resolve().parent
DEFAULT_OUTPUT = SCRIPT_DIR.parent / "data" / "3b1b_atlas_v2.jsonl"
DEFAULT_CORPUS = Path.home() / ".local" / "share" / "3b1b-research-corpus"

REQUIRED_KEYS = (
    "id",
    "record_type",
    "era",
    "year",
    "series",
    "video_slug",
    "source_file",
    "scene_class",
    "math_topic",
    "visual_metaphor",
    "pedagogy_beat",
    "technique",
    "shader_or_3d_pattern",
    "audio_timing_note",
    "visual_economy_rule",
    "legacy_api_traps",
    "manim_cube_compat",
    "modern_wgpu_pattern",
    "tags",
)

# Banned legacy Cairo, ModernGL, private custom/, ManimCE, or broken 1.7.2 APIs in modern_wgpu_pattern
BANNED_MODERN_PATTERN_RE = re.compile(
    r"(?:\bMathTex\b|\bOldTex\b|\bOldTexText\b|\bTexMobject\b|\bTextMobject\b"
    r"|\bMovingCameraScene\b|\bGraphScene\b|\bLinearTransformationScene\b|\bSampleSpaceScene\b|\bZoomedScene\b"
    r"|\bParametricFunction\b|\bDoubleArrow\b|\bTexTemplate\b|\bdigest_config\b|\bRandolph\b|\bMortimer\b"
    r"|\bmove_camera\b|\bset_camera_orientation\b|\bbegin_ambient_camera_rotation\b"
    r"|\badd_fixed_in_frame_mobjects\b|\bShaderWrapper\b|\bVShaderWrapper\b|\bshader_folder\b"
    r"|\bmanim_imports_ext\b|\bfrom\s+manim\s+import\b|\bimport\s+manim\b"
    r"|\bfrom\s+custom(?:\.[A-Za-z0-9_]+)*\s+import\b|\bimport\s+custom(?:\.[A-Za-z0-9_]+)*\b"
    r"|\bCYAN\b|\bCreate\s*\(|\bbackground\s*=\s*True\b|\bCONFIG\s*="
    r"|\b(?<!Safe)AnimatedStreamLines\b|\bset_rgba_array_direct\b"
    r"|\bDotCloud\s*\(\s*[0-9_]+\s*\)|\bImageMobject\s*\(\s*rgba_array\s*\)"
    r"|\bVGroup\s*(?:\(\s*|of\s+\d+\s+)ImageMobject\b|\bVGroup3D\b|\bCube\s+VGroup\b"
    r"|\bTransformMatchingTex\s*\(\s*[rRbBuU]?['\"]"
    r"|\bSlider\s*\(\s*(?:lam|ValueTracker\s*,\s*x_range\s*=\s*\([^)]+\))\s*\)"
    r"|\bApplyMatrix\s*\(\s*[A-Za-z_][A-Za-z0-9_]*\s*\)"
    r"|\bsave_state\s*\([^)]*opacity\s*="
    r"|\bVFadeOut\s*\(\s*time_span\s*="
    r"|\bTexturedSurface\s*\(\s*Sphere\s*\)"
    r"|\balways_shift\s*\(\s*(?:UP|DOWN|LEFT|RIGHT|IN|OUT)\b"
    r"|\breorient\s*\([^)]*center\s*=\s*tiles\[0\]\s*[,)]"
    r"|\bRestore\s*\(\s*(?:path_arc\s*=|\))"
    r"|\bmake_number_changeable\s*\(\s*\)"
    r"|\bSurroundingRectangle\s*\(\s*\)"
    r"|\bSphereStreamLines\b"
    r"|\bRectangle\s*\([^(),]*(?:\([^()]*\)[^(),]*)*,\s*[^(),]*(?:\([^()]*\)[^(),]*)*,\s*[A-Z][A-Z0-9_]*\s*\)"
    r"|\bSquare\s*\([^(),]*(?:\([^()]*\)[^(),]*)*,\s*[A-Z][A-Z0-9_]*\s*\)"
    r"|\balways_redraw\s*\(\s*(?:axes\.get_|Square\s*\(|Rectangle\s*\(|Circle\s*\(|Line\s*\(|Polygon\s*\(|VGroup\s*\()"
    r"|\bglow_dot\s*\(\s*(?:np\.)?exp\s*\(\s*1j"
    r"|\bwait\s*\(\s*(?:-\s*\d|\d+(?:\.\d+)?\s*-\s*\d)"
    r"|\bvideo_frame_box\s*\([^)]*(?<!screen_)height\s*="
    r"|\b(?:z_to_color|get_side_braces_and_labels|add_sound|make_header|face_camera|Sprite|Text|get_area_under_graph|add_line_to|apply_matrix|apply_complex_function|put_start_and_end_on|set_height)\s*\(\s*\))"
)

PII_RE = re.compile(
    r"(?i)(?:/(?:home|users|root)/[^/\s]+|[a-z]:[\\/]+users[\\/]+[^\\/\s]+"
    r"|\b[a-z0-9._%+-]+@[a-z0-9.-]+\.[a-z]{2,}\b)"
)

L1_SERIES_MAP: dict[str, str] = {
    "transformers": "Deep Learning",
    "attention": "Deep Learning",
    "holograms": "Physics & Optics",
    "inscribed_rect": "Topology & Geometry",
    "colliding_blocks_v2": "Colliding Blocks v2",
    "grover": "Quantum Computing",
    "laplace_what": "Laplace Transform",
    "hairy_ball": "Topology & Geometry",
    "cauchy_beautiful": "Complex Analysis & Live Lecture",
    "print_gallery": "Conformal Maps & Escher",
    "cross_entropy": "Compression is Intelligence",
    "arithmetic_coding": "Compression is Intelligence",
}

L1_MODERN_PATTERNS: dict[str, str] = {
    "hard_cut": (
        "InteractiveScene + apply_theme(self) + self.wait(0.8) NLE hold + "
        "self.remove_all_except(backdrop) clean hard cut (no decorative wipes)"
    ),
    "continuous_morph": (
        "InteractiveScene + TransformFromCopy / TransformMatchingTex / MoveToTarget "
        "preserving spatial identity with self.wait(1.0) (0.8-1.5s post-reveal settle)"
    ),
    "camera_pan": (
        "InteractiveScene + self.frame.animate.reorient(theta, phi, gamma, center, height) "
        "(plain degrees) gliding along cause->effect without a hard cut"
    ),
    "camera_tilt_2d_to_3d": (
        "InteractiveScene + self.frame.animate.reorient(theta, 70, 0, center, height) "
        "+ .fix_in_frame().set_z_index(10) HUD + .deactivate_depth_test() on translucent Surface/SurfaceMesh"
    ),
    "shrink_to_pip": (
        "InteractiveScene + mob.generate_target(); mob.target.scale(0.32).to_corner(UL) "
        "+ MoveToTarget(mob) demoting active diagram into a corner thumbnail"
    ),
    "pip_expand": (
        "InteractiveScene + inset.generate_target(); inset.target.set_height(FRAME_HEIGHT - 0.8).center() "
        "+ MoveToTarget(inset) expanding preview smoothly to fullscreen"
    ),
    "live_overlay_match_cut": (
        "InteractiveScene + VideoMobject (ManimGL 1.7.2 wgpu) or clean procedural backdrop "
        "with matched VMobject vector overlay + FadeOut(backdrop) into pure #000000 math space"
    ),
    "reset_cut": (
        "InteractiveScene + 0.4-0.6s pure #000000 working-memory reset via "
        "self.remove_all_except(backdrop) + self.wait(0.5) before step-by-step walkthrough"
    ),
    "red_strikethrough": (
        "InteractiveScene + Line(old.get_left(), old.get_right(), color=RED_C, stroke_width=4) "
        "+ FadeIn(new_label, shift=0.25 * UP) in-place conceptual reframe"
    ),
    "intertitle_reset": (
        "InteractiveScene + centered styled_tex/Text on #000000 + self.wait(2.0) silent beat "
        "before stripping geometry to minimal wireframe focal elements"
    ),
    "exponential_zoom": (
        "InteractiveScene + exp_t = ValueTracker(0.0); "
        "self.frame.add_updater(lambda f: f.set_height(FRAME_HEIGHT * np.exp(exp_t.get_value()))) "
        "+ exp_t.animate.set_value(-4.0) with rate_func=linear"
    ),
    "spatial_constant_reset": (
        "InteractiveScene + preserve exact screen coordinates for wall, floor, phase circle, "
        "and counter while scaling only the numeric parameter across toy->hard escalations"
    ),
}

DEFAULT_L1_MODERN_PATTERN = (
    "InteractiveScene + apply_theme(self, gradient=True) + semantic t2c color lock "
    "+ MoveToTarget dimming (0.20 opacity) + self.wait(1.0) (0.8-1.5s breathing silence)"
)


def normalize_modern_wgpu_pattern(pattern: str) -> str:
    """Fix known ManimGL 1.7.2 wgpu footguns and API inaccuracies inside modern_wgpu_pattern strings."""
    cleaned = pattern.strip()
    if re.search(r"\b(?<!Safe)AnimatedStreamLines\b", cleaned):
        cleaned = re.sub(
            r"\b(?<!Safe)AnimatedStreamLines\b",
            "SafeAnimatedStreamLines",
            cleaned,
        )
        if "frame_rate" not in cleaned and "**kwargs" not in cleaned:
            cleaned += " (override update(self, dt=0, **kwargs) for 1.7.2 frame_rate compatibility)"
    cleaned = cleaned.replace(
        "ImageMobject.set_rgba_array_direct() or Texture update",
        "PIL.Image.fromarray(rgba).save(path) -> ImageMobject(path)",
    )
    cleaned = cleaned.replace(
        "ImageMobject.set_rgba_array_direct()",
        "PIL.Image.fromarray(rgba).save(path) -> ImageMobject(path)",
    )
    cleaned = cleaned.replace(
        "VGroup of 16 ImageMobject",
        "Group of 16 ImageMobject",
    )
    cleaned = cleaned.replace(
        "Prism/Rectangle slabs with always_sort_to_camera()",
        "Prism/Surface slabs with set_z_index(1) (or Surface.set_sort_to_camera())",
    )
    cleaned = re.sub(
        r"\bDotCloud\s*\(\s*10_000\s*\)",
        "DotCloud(points=pts_10k)",
        cleaned,
    )
    # Fix clip_plane sign conventions: WGSL clip_test keeps dot(p, vect) + threshold >= 0
    cleaned = cleaned.replace(
        "set_clip_plane((1, 1, 0), s)",
        "set_clip_plane((1, 1, 0), -s)",
    )
    cleaned = cleaned.replace(
        "set_clip_plane(IN, -z_max)",
        "set_clip_plane(IN, z_max)",
    )
    cleaned = cleaned.replace(
        "set_clip_plane(UP, keyboard_y)",
        "set_clip_plane(UP, -keyboard_y)",
    )
    # Fix exact ManimGL 1.7.2 call signatures & Mobject/Group rules
    cleaned = cleaned.replace(
        "Tex.make_number_changeable()",
        "tex.make_number_changeable('0.0')",
    )
    cleaned = cleaned.replace(
        "TransformMatchingTex(R'ad', R'ad - bc')",
        "TransformMatchingTex(styled_tex(R'ad'), styled_tex(R'ad - bc'))",
    )
    cleaned = cleaned.replace(
        "built by ApplyMatrix(B, NumberPlane(...).set_color(PURPLE_C))",
        "built by NumberPlane(...).apply_matrix(B).set_color(PURPLE_C)",
    )
    cleaned = cleaned.replace(
        "Slider(lam)",
        "Slider(lam, var_name=R'\\lambda')",
    )
    cleaned = cleaned.replace(
        "Slider(ValueTracker, x_range=(-2, 2))",
        "Slider(ValueTracker(0), x_range=(-2, 2), var_name='x_i')",
    )
    cleaned = cleaned.replace(
        "TransformMatchingTex(R'e^y = x', R'e^y\\,dy = dx', R'\\frac{dy}{dx} = \\frac{1}{e^y} = \\frac{1}{x}')",
        "pairwise TransformMatchingTex(eq1, eq2) and TransformMatchingTex(eq2, eq3) across styled_tex lines (e^y = x -> e^y dy = dx -> dy/dx = 1/x)",
    )
    cleaned = cleaned.replace(
        "self.frame.animate.reorient(center=tiles[0], height=3.0)",
        "self.frame.animate.reorient(center=tiles[0].get_center(), height=3.0)",
    )
    cleaned = cleaned.replace(
        "ApplyMatrix(rot_M)",
        "ApplyMatrix(rot_M, plane_group)",
    )
    cleaned = cleaned.replace(
        "ApplyMatrix(skew_M)",
        "ApplyMatrix(skew_M, plane_group)",
    )
    cleaned = re.sub(r"\bVGroup3D\b", "Group", cleaned)
    cleaned = cleaned.replace(
        "SurroundingRectangle().round_corners(0.1)",
        "SurroundingRectangle(die).round_corners(0.1)",
    )
    cleaned = cleaned.replace(
        "Cube VGroup",
        "Cube Group",
    )
    cleaned = cleaned.replace(
        "Adopt the save_state(expanded, opacity=0) -> shrink(opacity=1) -> Restore() idiom for crisp pulse/ripple bursts",
        "Adopt mob.scale(k).set_opacity(0).save_state(); mob.scale(1/k).set_opacity(1) -> Restore(mob) for crisp pulse/ripple bursts",
    )
    cleaned = cleaned.replace(
        "VFadeOut(time_span=(0.5,1))",
        "VFadeOut(shutter, time_span=(0.5, 1))",
    )
    cleaned = cleaned.replace(
        "TexturedSurface(Sphere)",
        "TexturedSurface(Sphere(), image_file)",
    )
    cleaned = cleaned.replace(
        "SphereStreamLines",
        "StreamLines(sphere_field, ...) + SafeAnimatedStreamLines",
    )
    cleaned = cleaned.replace(
        "always_shift(UP, rate=...)",
        "always_shift(credits_group, UP, rate=0.5)",
    )
    cleaned = cleaned.replace(
        "Restore(path_arc=PI)",
        "Restore(emblem, path_arc=PI)",
    )
    # Fix always_redraw non-callable / Rectangle-Square positional colors / complex glow_dot
    cleaned = cleaned.replace(
        "always_redraw(Square(x), right Rectangle(dx, x, YELLOW), top Rectangle(x, dx, YELLOW), corner Square(dx, RED_C))",
        "always_redraw(lambda: _x2_strips(base, d := dx.get_value())) with Rectangle(d, x, fill_color=YELLOW, fill_opacity=0.65).next_to(base, RIGHT, buff=0), top Rectangle(x, d, fill_color=YELLOW, fill_opacity=0.65).next_to(base, UP, buff=0), and Square(d, fill_color=RED_C, fill_opacity=0.8).next_to(base, UR, buff=0)",
    )
    cleaned = cleaned.replace(
        "always_redraw(axes.get_tangent_line(x.get_value(), g, length=3.5))",
        "always_redraw(lambda: axes.get_tangent_line(x.get_value(), g, length=3.5))",
    )
    cleaned = cleaned.replace(
        "always_redraw(axes.get_graph(lambda x: c0+c1*x+c2*x**2, color=YELLOW))",
        "always_redraw(lambda: axes.get_graph(lambda x: c0.get_value() + c1.get_value()*x + c2.get_value()*x**2, color=YELLOW))",
    )
    cleaned = cleaned.replace(
        "always_redraw(axes.get_graph(lambda x: np.exp(-0.5*t.get_value())*np.sin(x), color=YELLOW))",
        "always_redraw(lambda: axes.get_graph(lambda x: np.exp(-0.5*t.get_value())*np.sin(x), color=YELLOW))",
    )
    cleaned = cleaned.replace(
        "glow_dot(exp(1j*theta))",
        "glow_dot(plane.n2p(np.exp(1j * theta.get_value())))",
    )
    # Replace empty-paren calls on functions/methods with required arguments & fix Playbook 09 helper kwarg
    cleaned = cleaned.replace("z_to_color()", "z_to_color(z)")
    cleaned = cleaned.replace("get_side_braces_and_labels()", "get_side_braces_and_labels(labels)")
    cleaned = cleaned.replace("self.add_sound()", "self.add_sound(sound_path)")
    cleaned = cleaned.replace("make_header()", "make_header(title)")
    cleaned = cleaned.replace("styled_tex()", "styled_tex(R'...')")
    cleaned = cleaned.replace("face_camera()", "face_camera(mob, self.frame)")
    cleaned = cleaned.replace("Sprite()", "Sprite(gif_path)")
    cleaned = cleaned.replace("Text()", "Text(suit_glyph)")
    cleaned = cleaned.replace("overriding get_sample_coords()", "overriding get_sample_coords")
    cleaned = cleaned.replace("use Tex(),", "use Tex(R'...'),")
    cleaned = cleaned.replace("Slerp + apply_matrix()", "Slerp + mob.apply_matrix(R)")
    cleaned = cleaned.replace("Axes.get_area_under_graph()", "axes.get_area_under_graph(graph)")
    cleaned = cleaned.replace("np.polynomial.polynomial.polyfromroots()", "np.polynomial.polynomial.polyfromroots(roots)")
    cleaned = cleaned.replace("put_start_and_end_on()", "put_start_and_end_on(start, end)")
    cleaned = cleaned.replace("np.convolve()", "np.convolve(p, q)")
    cleaned = cleaned.replace(
        "styled_tex(t2c={'Q': YELLOW, 'K': TEAL, 'V': BLUE})",
        "styled_tex(R'Q, K, V', t2c={'Q': YELLOW, 'K': TEAL, 'V': BLUE})",
    )
    cleaned = cleaned.replace("Use f_always.set_value(tracker.get_x)", "Use num.f_always.set_value(tracker.get_x)")
    cleaned = cleaned.replace("apply_complex_function()", "apply_complex_function(f)")
    cleaned = cleaned.replace("VMobject.add_line_to() + glow_dot()", "path.add_line_to(pt) + glow_dot(path.get_end())")
    cleaned = cleaned.replace(
        "styled_tex(t2c={'r': BLUE})",
        "styled_tex(R'r', t2c={'r': BLUE})",
    )
    cleaned = cleaned.replace(
        "video_frame_box(title, height=6.25)",
        "video_frame_box(title, screen_height=6.25)",
    )
    cleaned = cleaned.replace("frame.animate.set_height()", "self.frame.animate.set_height(target_h)")
    return cleaned


def normalize_shader_pattern(pattern: str) -> str:
    """Normalize known clip-plane sign inaccuracies in shader_or_3d_pattern notes."""
    cleaned = pattern.strip()
    cleaned = cleaned.replace(
        "set_clip_plane(OUT, z_max) capping infinite blowup",
        "set_clip_plane(IN, z_max) capping infinite blowup (keeps z <= z_max)",
    )
    return cleaned


def _dedupe_tags(raw_tags: list[str]) -> list[str]:
    seen: set[str] = set()
    out: list[str] = []
    for tag in raw_tags:
        t = str(tag).strip()
        if not t:
            continue
        key = t.casefold()
        if key not in seen:
            seen.add(key)
            out.append(t)
    return out


def _parse_scene_hint(hint: str) -> tuple[str, str]:
    """Extract canonical primary (source_file, scene_class) from a Layer 1 manim_scene_hint."""
    file_match = re.search(r"(_\d{4}/[^\s,;:]+\.py)", hint)
    source_file = file_match.group(1) if file_match else ""
    scene_class = ""
    if "::" in hint:
        after = hint.split("::", 1)[1].strip()
        cls_match = re.match(r"([A-Za-z_]\w*)", after)
        if cls_match:
            scene_class = cls_match.group(1)
    return source_file, scene_class


def convert_shard_ab(row: dict[str, Any]) -> dict[str, Any]:
    tags = _dedupe_tags(
        list(row.get("tags", []))
        + ["classic", "2015-2020", str(row.get("video_slug", ""))]
    )
    return {
        "id": str(row["id"]).strip(),
        "record_type": "classic_scene",
        "era": str(row.get("era", "2015-2020")).strip(),
        "year": int(row["year"]),
        "series": str(row.get("series", "Standalone")).strip(),
        "video_slug": str(row["video_slug"]).strip(),
        "source_file": str(row["source_file"]).strip(),
        "scene_class": str(row["scene_class"]).strip(),
        "math_topic": str(row["math_topic"]).strip(),
        "visual_metaphor": str(row["visual_metaphor"]).strip(),
        "pedagogy_beat": str(row.get("pedagogy_beat", "")).strip(),
        "technique": "classic_cairo_pedagogy_ported_to_wgpu",
        "shader_or_3d_pattern": "",
        "audio_timing_note": str(row.get("timing_quote_from_captions", "")).strip(),
        "visual_economy_rule": str(row.get("visual_economy_rule", "")).strip(),
        "legacy_api_traps": [str(x).strip() for x in row.get("legacy_api_traps", []) if str(x).strip()],
        "manim_cube_compat": "requires_cairo_to_wgpu_port",
        "modern_wgpu_pattern": normalize_modern_wgpu_pattern(str(row["modern_wgpu_pattern"])),
        "tags": tags,
    }


def convert_shard_cd(row: dict[str, Any]) -> dict[str, Any]:
    tags = _dedupe_tags(
        list(row.get("tags", []))
        + ["modern", "2021-2026", str(row.get("video_slug", ""))]
    )
    return {
        "id": str(row["id"]).strip(),
        "record_type": "modern_scene",
        "era": str(row.get("era", "2021-2026")).strip(),
        "year": int(row["year"]),
        "series": str(row.get("series", "Standalone")).strip(),
        "video_slug": str(row["video_slug"]).strip(),
        "source_file": str(row["source_file"]).strip(),
        "scene_class": str(row["scene_class"]).strip(),
        "math_topic": str(row["math_topic"]).strip(),
        "visual_metaphor": str(row["visual_metaphor"]).strip(),
        "pedagogy_beat": str(row.get("advanced_technique", "")).strip(),
        "technique": str(row.get("advanced_technique", "")).strip(),
        "shader_or_3d_pattern": normalize_shader_pattern(str(row.get("shader_or_3d_pattern", ""))),
        "audio_timing_note": str(row.get("audio_transition_note", "")).strip(),
        "visual_economy_rule": str(row.get("visual_economy_rule", "")).strip(),
        "legacy_api_traps": [],
        "manim_cube_compat": str(row.get("manim_cube_compat", "")).strip(),
        "modern_wgpu_pattern": normalize_modern_wgpu_pattern(str(row["modern_wgpu_pattern"])),
        "tags": tags,
    }


def convert_layer1_beat(beat: dict[str, Any], index: int) -> dict[str, Any]:
    slug = str(beat["slug"]).strip()
    role = str(beat["beat_role"]).strip()
    ts = str(beat["beat_timestamp"]).strip()
    transition = str(beat["transition_type"]).strip()
    title = str(beat["episode_title"]).strip()
    upload_date = str(beat.get("upload_date", "2024-01-01")).strip()
    year = int(upload_date[:4])
    source_file, scene_class = _parse_scene_hint(str(beat.get("manim_scene_hint", "")))
    modern_pat = L1_MODERN_PATTERNS.get(transition, DEFAULT_L1_MODERN_PATTERN)
    tags = _dedupe_tags(
        [
            slug,
            role,
            transition,
            "layer1",
            "video-audio-craft",
            "multimodal-verified",
            "2024-2026",
            str(beat.get("video_id", "")),
        ]
    )
    return {
        "id": f"l1-{slug}-{index:02d}-{role}",
        "record_type": "video_audio_beat",
        "era": "2024-2026",
        "year": year,
        "series": L1_SERIES_MAP.get(slug, "Standalone"),
        "video_slug": slug,
        "source_file": source_file,
        "scene_class": scene_class,
        "math_topic": f"{title} — {role.replace('_', ' ')} ({ts})",
        "visual_metaphor": str(beat["visual_mechanism"]).strip(),
        "pedagogy_beat": f"[{role} | {transition}] {str(beat['why_nothing_extra']).strip()}",
        "technique": f"{transition} / {role}",
        "shader_or_3d_pattern": str(beat.get("manim_scene_hint", "")).strip(),
        "audio_timing_note": f"[{ts}] {str(beat['audio_pacing_cue']).strip()}",
        "visual_economy_rule": str(beat["why_nothing_extra"]).strip(),
        "legacy_api_traps": [],
        "manim_cube_compat": "layer1_multimodal_verified",
        "modern_wgpu_pattern": normalize_modern_wgpu_pattern(modern_pat),
        "tags": tags,
    }


def _extract_classes(py_path: Path) -> set[str]:
    text = py_path.read_text(encoding="utf-8", errors="ignore")
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", SyntaxWarning)
            tree = ast.parse(text)
        return {n.name for n in ast.walk(tree) if isinstance(n, ast.ClassDef)}
    except SyntaxError:
        return set(re.findall(r"^class\s+(\w+)\s*\(", text, re.M))


def validate_records(
    records: list[dict[str, Any]],
    videos_dir: Path | None = None,
) -> list[str]:
    """Return a list of validation errors (empty list == PASS)."""
    errors: list[str] = []
    if not records:
        return ["atlas contains zero records"]
    seen_ids: set[str] = set()
    class_cache: dict[str, set[str]] = {}

    for idx, rec in enumerate(records, start=1):
        missing = [k for k in REQUIRED_KEYS if k not in rec]
        extra = [k for k in rec if k not in REQUIRED_KEYS]
        if missing:
            errors.append(f"row {idx}: missing keys {missing}")
            continue
        if extra:
            errors.append(f"row {idx} ({rec.get('id')}): unexpected keys {extra}")

        rid = rec["id"]
        if not isinstance(rid, str) or not rid.strip():
            errors.append(f"row {idx}: empty id")
        elif rid in seen_ids:
            errors.append(f"row {idx}: duplicate id '{rid}'")
        else:
            seen_ids.add(rid)

        if rec["record_type"] not in ("classic_scene", "modern_scene", "video_audio_beat"):
            errors.append(f"{rid}: invalid record_type '{rec['record_type']}'")
        if not isinstance(rec["year"], int) or not (2015 <= rec["year"] <= 2026):
            errors.append(f"{rid}: invalid year '{rec['year']}'")
        if not isinstance(rec["tags"], list) or not rec["tags"]:
            errors.append(f"{rid}: tags must be a non-empty list")
        if not isinstance(rec["legacy_api_traps"], list):
            errors.append(f"{rid}: legacy_api_traps must be a list")

        for field in ("math_topic", "visual_metaphor", "modern_wgpu_pattern", "video_slug", "source_file", "scene_class"):
            if not isinstance(rec[field], str) or not rec[field].strip():
                errors.append(f"{rid}: empty required field '{field}'")

        banned = BANNED_MODERN_PATTERN_RE.findall(rec["modern_wgpu_pattern"])
        if banned:
            errors.append(f"{rid}: banned legacy/CE tokens in modern_wgpu_pattern: {banned}")

        serialized = json.dumps(rec, ensure_ascii=False)
        if PII_RE.search(serialized):
            errors.append(f"{rid}: personal host path or email leak detected")

        if videos_dir is not None:
            sf = rec["source_file"] if isinstance(rec["source_file"], str) else ""
            sc = rec["scene_class"] if isinstance(rec["scene_class"], str) else ""
            if sf.strip() and sc.strip():
                full = videos_dir / sf
                if not full.is_file():
                    errors.append(f"{rid}: source_file not found in videos_dir: {sf}")
                elif sc != "module_helpers":
                    if sf not in class_cache:
                        class_cache[sf] = _extract_classes(full)
                    tokens = [t.strip() for t in re.split(r"[,/|]+", sc) if t.strip()]
                    if not any(t in class_cache[sf] for t in tokens):
                        errors.append(f"{rid}: scene_class '{sc}' not found in {sf}")

    return errors


def build_atlas(
    shard_ab_path: Path,
    shard_cd_path: Path,
    layer1_beats_path: Path,
) -> list[dict[str, Any]]:
    ab_raw = [
        json.loads(line)
        for line in shard_ab_path.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]
    cd_raw = [
        json.loads(line)
        for line in shard_cd_path.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]
    l1_payload = json.loads(layer1_beats_path.read_text(encoding="utf-8"))
    l1_beats = l1_payload["beats"] if isinstance(l1_payload, dict) else l1_payload

    records: list[dict[str, Any]] = []
    records.extend(convert_shard_ab(r) for r in ab_raw)
    records.extend(convert_shard_cd(r) for r in cd_raw)
    records.extend(convert_layer1_beat(b, i) for i, b in enumerate(l1_beats, start=1))

    order_rank = {"classic_scene": 0, "modern_scene": 1, "video_audio_beat": 2}
    records.sort(key=lambda r: (r["year"], order_rank[r["record_type"]], r["id"]))
    return records


def write_jsonl(records: list[dict[str, Any]], output_path: Path) -> None:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    lines = [json.dumps(r, ensure_ascii=False) for r in records]
    output_path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def load_jsonl(path: Path) -> list[dict[str, Any]]:
    return [
        json.loads(line)
        for line in path.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Build and validate the unified 2015-2026 3Blue1Brown JSONL atlas."
    )
    parser.add_argument(
        "--corpus",
        type=Path,
        default=DEFAULT_CORPUS,
        help="Path to local 3b1b research corpus directory.",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=DEFAULT_OUTPUT,
        help="Destination JSONL path.",
    )
    parser.add_argument(
        "--verify-ast",
        action="store_true",
        help="Verify every source_file and scene_class against <corpus>/videos/ via Python AST.",
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="Validate the existing output JSONL without rebuilding from raw shards.",
    )
    args = parser.parse_args(argv)

    videos_dir = (args.corpus / "videos") if args.verify_ast else None
    if args.check:
        if not args.output.is_file():
            print(f"ERROR: atlas file not found: {args.output}", file=sys.stderr)
            return 2
        records = load_jsonl(args.output)
    else:
        shard_ab = args.corpus / "shards" / "shard-ab-2015-2020" / "shard_ab_atlas_entries.jsonl"
        shard_cd = args.corpus / "shards" / "shard-cd-2021-2026" / "shard_cd_atlas_entries.jsonl"
        layer1 = args.corpus / "layer1-video-audio-craft" / "episode-beat-atlas-2024-2026.json"
        for p in (shard_ab, shard_cd, layer1):
            if not p.is_file():
                print(f"ERROR: required corpus input missing: {p}", file=sys.stderr)
                return 2
        records = build_atlas(shard_ab, shard_cd, layer1)

    errors = validate_records(records, videos_dir=videos_dir)
    if errors:
        for err in errors[:30]:
            print(f"ERROR: {err}", file=sys.stderr)
        print(f"FAILED ({len(errors)} validation error(s))", file=sys.stderr)
        return 1

    if not args.check:
        write_jsonl(records, args.output)

    by_type: dict[str, int] = {}
    for r in records:
        by_type[r["record_type"]] = by_type.get(r["record_type"], 0) + 1
    unique_files = len({r["source_file"] for r in records if r["source_file"]})
    unique_slugs = len({r["video_slug"] for r in records if r["video_slug"]})
    mode = "CHECK" if args.check else "BUILT"
    print(
        f"{mode} {args.output.name}: {len(records)} records "
        f"(classic={by_type.get('classic_scene', 0)}, "
        f"modern={by_type.get('modern_scene', 0)}, "
        f"l1_beats={by_type.get('video_audio_beat', 0)}), "
        f"{unique_files} source files, {unique_slugs} video slugs, 0 errors"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
