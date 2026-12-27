"""Pytest suite for build_3b1b_atlas.py, 3b1b_atlas_v2.jsonl, and search_3b1b.py."""

from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import pytest

SCRIPT_DIR = Path(__file__).resolve().parent
ATLAS_PATH = SCRIPT_DIR.parent / "data" / "3b1b_atlas_v2.jsonl"

sys.path.insert(0, str(SCRIPT_DIR))
import build_3b1b_atlas as builder
import search_3b1b as searcher


def test_canonical_atlas_exists_and_passes_strict_validation():
    assert ATLAS_PATH.is_file(), f"Missing canonical atlas: {ATLAS_PATH}"
    records = builder.load_jsonl(ATLAS_PATH)
    assert len(records) == 471  # 177 Shard A+B + 241 Shard C+D + 53 Layer 1 beats
    errors = builder.validate_records(records)
    assert errors == []

    counts = {}
    for r in records:
        counts[r["record_type"]] = counts.get(r["record_type"], 0) + 1
    assert counts["classic_scene"] == 177
    assert counts["modern_scene"] == 241
    assert counts["video_audio_beat"] == 53

    years = {r["year"] for r in records}
    assert min(years) == 2015 and max(years) == 2026
    assert builder.main(["--check", "--output", str(ATLAS_PATH)]) == 0


def test_builder_normalizes_animated_streamlines_and_rejects_bad_records():
    norm = builder.normalize_modern_wgpu_pattern("VectorField + AnimatedStreamLines(lines)")
    assert "SafeAnimatedStreamLines" in norm
    assert "update(self, dt=0, **kwargs)" in norm

    base = {
        "id": "demo-01",
        "record_type": "modern_scene",
        "era": "2021-2026",
        "year": 2025,
        "series": "Standalone",
        "video_slug": "demo",
        "source_file": "_2025/demo.py",
        "scene_class": "DemoScene",
        "math_topic": "Demo topic",
        "visual_metaphor": "Clean demo metaphor",
        "pedagogy_beat": "Beat",
        "technique": "reorient",
        "shader_or_3d_pattern": "",
        "audio_timing_note": "",
        "visual_economy_rule": "Active Focus <= 1",
        "legacy_api_traps": [],
        "manim_cube_compat": "native_wgpu_ready",
        "modern_wgpu_pattern": "InteractiveScene + styled_tex(R'x')",
        "tags": ["demo"],
    }
    assert builder.validate_records([base]) == []

    # Duplicate ID rejected
    dup_errs = builder.validate_records([base, dict(base)])
    assert any("duplicate id" in e for e in dup_errs)

    # Empty record list rejected fail-closed
    assert builder.validate_records([])

    # Missing / empty source_file or scene_class rejected unconditionally
    assert builder.validate_records([dict(base, source_file=None)])
    assert builder.validate_records([dict(base, source_file="")])
    assert builder.validate_records([dict(base, scene_class="")])

    # Banned ManimCE/legacy/bare AnimatedStreamLines/broken 1.7.2 APIs rejected
    for bad_pat in (
        "MathTex(R'x^2')",
        "Create(circle)",
        "from manim import *",
        "import manim",
        "from custom.characters.pi_creature import Randolph",
        "import custom.characters",
        "digest_config(self, kwargs)",
        "Randolph()",
        "AnimatedStreamLines(lines)",
        "set_stroke(BLACK, 2, background=True)",
        "self.move_camera(phi=1.0)",
        "DoubleArrow(LEFT, RIGHT)",
        "ZoomedScene",
        "ParametricFunction(f)",
        "TexTemplate()",
        "ImageMobject.set_rgba_array_direct()",
        "ImageMobject(rgba_array)",
        "VGroup of 16 ImageMobject tiles",
        "VGroup(ImageMobject('a.png'))",
        "DotCloud(10_000)",
        "TransformMatchingTex(R'ad', R'ad - bc')",
        "Slider(lam)",
        "Slider(ValueTracker, x_range=(-2, 2))",
        "ApplyMatrix(rot_M)",
        "3 nested Torus rings in VGroup3D",
        "3D Cube VGroup",
        "mob.save_state(expanded, opacity=0)",
        "VFadeOut(time_span=(0.5,1))",
        "TexturedSurface(Sphere)",
        "always_shift(UP, rate=1)",
        "self.frame.animate.reorient(center=tiles[0], height=3.0)",
        "Restore(path_arc=PI)",
        "Restore()",
        "Tex.make_number_changeable()",
        "SurroundingRectangle()",
        "SphereStreamLines",
        "Rectangle(dx, x, YELLOW)",
        "Rectangle(dx.get_value(), x, YELLOW)",
        "Square(dx, RED_C)",
        "Square(dx.get_value(), RED_C)",
        "always_redraw(Square(x))",
        "always_redraw(axes.get_tangent_line(x.get_value(), g, length=3.5))",
        "always_redraw(axes.get_graph(lambda x: c0+c1*x+c2*x**2, color=YELLOW))",
        "glow_dot(exp(1j*theta))",
        "self.wait(0.8-1.5)",
        "self.wait(-0.7)",
        "video_frame_box(title, height=6.25)",
        "Axes.get_area_under_graph()",
        "VMobject.add_line_to()",
        "z_to_color()",
        "make_header()",
        "face_camera()",
        "self.add_sound()",
        "Sprite()",
        "Text()",
    ):
        bad = dict(base, modern_wgpu_pattern=bad_pat)
        errs = builder.validate_records([bad])
        assert any("banned legacy/CE tokens" in e for e in errs), f"Should reject: {bad_pat}"

    # ReDoS safety: linear-time check on long non-matching Rectangle(...) input
    t0 = time.perf_counter()
    long_ok = "Rectangle(" + "a" * 500 + ", " + "b" * 500 + ", fill_color=YELLOW)"
    assert builder.BANNED_MODERN_PATTERN_RE.search(long_ok) is None
    assert (time.perf_counter() - t0) < 0.05

    # PII / personal path leak rejected (constructed dynamically to keep source clean)
    fake_personal = "/".join(["", "home", "alice", "project"])
    pii = dict(base, audio_timing_note=f"Rendered on {fake_personal}")
    assert any("personal host path" in e for e in builder.validate_records([pii]))


def test_builder_synthetic_round_trip(tmp_path: Path):
    ab = tmp_path / "ab.jsonl"
    cd = tmp_path / "cd.jsonl"
    l1 = tmp_path / "l1.json"
    out = tmp_path / "out.jsonl"

    ab.write_text(
        json.dumps(
            {
                "id": "ab_test_01",
                "era": "2015-2020",
                "year": 2016,
                "series": "Essence of Linear Algebra",
                "video_slug": "determinant",
                "source_file": "_2016/eola/chapter5.py",
                "scene_class": "NameDeterminant",
                "math_topic": "Determinant as signed area scaling factor",
                "visual_metaphor": "Unit square sheared into parallelogram",
                "pedagogy_beat": "Area before formula",
                "timing_quote_from_captions": "[01:08] scaled its area by a factor of 6",
                "visual_economy_rule": "Single yellow square on ghost grid",
                "legacy_api_traps": ["LinearTransformationScene"],
                "modern_wgpu_pattern": "InteractiveScene + NumberPlane + ApplyMatrix(M, group)",
                "tags": ["determinant", "area"],
            }
        )
        + "\n",
        encoding="utf-8",
    )
    cd.write_text(
        json.dumps(
            {
                "id": "cd-test-01",
                "era": "2021-2026",
                "year": 2026,
                "series": "Topology",
                "video_slug": "hairy_ball",
                "source_file": "_2026/hairy_ball/spheres.py",
                "scene_class": "IntroduceVectorField",
                "math_topic": "Hairy ball theorem on S^2",
                "visual_metaphor": "Combing a furry 3D sphere",
                "advanced_technique": "fibonacci_sphere sampling",
                "shader_or_3d_pattern": "ThreeDAxes + VectorField",
                "audio_transition_note": "2.0s silent intertitle",
                "visual_economy_rule": "Strip sphere to wireframe",
                "manim_cube_compat": "native_wgpu_ready",
                "modern_wgpu_pattern": "InteractiveScene + fibonacci_sphere + AnimatedStreamLines(lines)",
                "tags": ["sphere", "topology"],
            }
        )
        + "\n",
        encoding="utf-8",
    )
    l1.write_text(
        json.dumps(
            {
                "beats": [
                    {
                        "video_id": "eMlx5fFNoYc",
                        "slug": "attention",
                        "episode_title": "Attention in transformers",
                        "upload_date": "2024-04-07",
                        "beat_role": "silent_demo",
                        "beat_timestamp": "09:58-10:00",
                        "visual_mechanism": "2D softmax grid tilts 35 degrees during column sweep",
                        "transition_type": "camera_tilt_2d_to_3d",
                        "audio_pacing_cue": "2.0s pure silence during sweep",
                        "why_nothing_extra": "Eyes track mechanics without speech",
                        "manim_scene_hint": "_2024/transformers/attention.py :: ShowMasking",
                    }
                ]
            }
        ),
        encoding="utf-8",
    )

    records = builder.build_atlas(ab, cd, l1)
    assert len(records) == 3
    assert builder.validate_records(records) == []
    builder.write_jsonl(records, out)
    # AnimatedStreamLines normalized automatically
    cd_rec = next(r for r in records if r["id"] == "cd-test-01")
    assert "SafeAnimatedStreamLines" in cd_rec["modern_wgpu_pattern"]


@pytest.mark.parametrize(
    "query,expected_slug_or_substr",
    [
        ("determinant area unit square", "determinant"),
        ("attention softmax causal masking", "attention"),
        ("hairy ball fibonacci sphere", "hairy_ball"),
        ("WGSL diffraction point_sources hologram", "holograms"),
        ("bayes square odds mammography", "bayes"),
        ("windmill 45 silence imo 2025", "2025_P6"),
        ("escher droste conformal logarithm print gallery", "print_gallery"),
        ("entropy compression robot moon area", "entropy"),
    ],
)
def test_fts5_search_relevance_across_12_years(tmp_path: Path, query: str, expected_slug_or_substr: str):
    hits = searcher.search_atlas(query, limit=5, atlas_path=ATLAS_PATH, cache_dir=tmp_path)
    assert hits, f"Expected matches for query: {query}"
    blob = " ".join(
        f"{h['video_slug']} {h['source_file']} {h['math_topic']} {h['visual_metaphor']}"
        for h in hits
    ).lower()
    assert expected_slug_or_substr.lower() in blob


def test_search_filters_special_chars_cache_and_cli(tmp_path: Path, capsys):
    # Special math symbols must not crash FTS5 syntax
    hits_sym = searcher.search_atlas(
        "e^{-st} d/dx S^2 (1/sqrt(N)) : * [test]",
        limit=5,
        atlas_path=ATLAS_PATH,
        cache_dir=tmp_path,
    )
    assert isinstance(hits_sym, list)

    # Era & record_type filters
    classic = searcher.search_atlas(
        "fourier winding",
        era="2015-2020",
        record_type="classic_scene",
        limit=5,
        atlas_path=ATLAS_PATH,
        cache_dir=tmp_path,
    )
    assert classic and all(r["era"] == "2015-2020" and r["record_type"] == "classic_scene" for r in classic)

    l1_hits = searcher.search_atlas(
        "silence",
        record_type="video_audio_beat",
        limit=5,
        atlas_path=ATLAS_PATH,
        cache_dir=tmp_path,
    )
    assert l1_hits and all(r["record_type"] == "video_audio_beat" for r in l1_hits)

    # Warm-cache latency check (< 100 ms even under load)
    t0 = time.perf_counter()
    _ = searcher.search_atlas("laplace spiral", limit=5, atlas_path=ATLAS_PATH, cache_dir=tmp_path)
    elapsed_ms = (time.perf_counter() - t0) * 1000.0
    assert elapsed_ms < 100.0

    # CLI JSON mode & --stats
    rc = searcher.main(
        [
            "grover clacks reflection",
            "--limit",
            "3",
            "--json",
            "--atlas",
            str(ATLAS_PATH),
            "--cache-dir",
            str(tmp_path),
        ]
    )
    assert rc == 0
    payload = json.loads(capsys.readouterr().out)
    assert payload["count"] == 3 and payload["results"]

    rc_stats = searcher.main(["--stats", "--atlas", str(ATLAS_PATH), "--cache-dir", str(tmp_path)])
    assert rc_stats == 0
    stats = json.loads(capsys.readouterr().out)
    assert stats["total_records"] == 471
    assert stats["year_span"] == [2015, 2026]

    # Adversarial boundary checks (P2.2 regressions):
    # 1. Huge year & huge positive limit never raise SQLite OverflowError
    assert searcher.search_atlas("attention", year=99999999999999999999, atlas_path=ATLAS_PATH, cache_dir=tmp_path) == []
    huge_lim_hits = searcher.search_atlas("attention", limit=99999999999999999999, atlas_path=ATLAS_PATH, cache_dir=tmp_path)
    assert len(huge_lim_hits) > 0
    # 2. --limit 0 returns 0 rows cleanly
    assert searcher.search_atlas("attention", limit=0, atlas_path=ATLAS_PATH, cache_dir=tmp_path) == []
    # 3. LIKE wildcards % and _ in filters are escaped literally
    assert searcher.search_atlas(series="%", atlas_path=ATLAS_PATH, cache_dir=tmp_path) == []
    assert searcher.search_atlas(slug="___", atlas_path=ATLAS_PATH, cache_dir=tmp_path) == []
    # 4. Nonexistent --technique and JSON key names like 'source_file' return 0 hits
    assert (
        searcher.search_atlas(
            "attention",
            technique="nonexistent_xyz_api_999",
            atlas_path=ATLAS_PATH,
            cache_dir=tmp_path,
        )
        == []
    )
    assert (
        searcher.search_atlas(
            "attention",
            technique="source_file",
            atlas_path=ATLAS_PATH,
            cache_dir=tmp_path,
        )
        == []
    )
