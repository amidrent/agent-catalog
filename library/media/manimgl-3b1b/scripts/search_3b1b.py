#!/usr/bin/env python3
"""Fast stdlib SQLite FTS5 (BM25) search CLI for the 2015-2026 3Blue1Brown Canon Atlas.

Builds and caches a content-hashed SQLite FTS5 index from `../data/3b1b_atlas_v2.jsonl`
inside `~/.cache/manimgl-3b1b/` (or `/tmp/manimgl-3b1b-cache/` fallback) on first query
(~25 ms) and answers subsequent BM25 searches in <10 ms with zero external dependencies.

Usage:
  python3 -B search_3b1b.py "attention softmax masking" --limit 5
  python3 -B search_3b1b.py --query "hairy ball sphere" --era 2021-2026 --json
  python3 -B search_3b1b.py --series "Essence of Linear Algebra" --technique matrix --limit 8
  python3 -B search_3b1b.py --stats
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import sqlite3
import sys
import tempfile
import time
from pathlib import Path
from typing import Any

SCRIPT_DIR = Path(__file__).resolve().parent
DEFAULT_ATLAS = SCRIPT_DIR.parent / "data" / "3b1b_atlas_v2.jsonl"

FTS_COLUMNS = (
    "id",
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
    "modern_wgpu_pattern",
    "tags_text",
)

# BM25 column weights aligned 1:1 with FTS_COLUMNS
BM25_WEIGHTS = (
    1.0,   # id
    2.5,   # series
    3.5,   # video_slug
    1.5,   # source_file
    3.0,   # scene_class
    4.0,   # math_topic
    3.5,   # visual_metaphor
    2.0,   # pedagogy_beat
    3.0,   # technique
    2.5,   # shader_or_3d_pattern
    2.0,   # audio_timing_note
    2.0,   # visual_economy_rule
    2.5,   # modern_wgpu_pattern
    3.5,   # tags_text
)

TOKEN_RE = re.compile(r"[^\W_]+", re.UNICODE)


def default_cache_dir() -> Path:
    xdg = os.environ.get("XDG_CACHE_HOME", "").strip()
    base = Path(xdg) if xdg else (Path.home() / ".cache")
    candidate = base / "manimgl-3b1b"
    try:
        candidate.mkdir(parents=True, exist_ok=True)
        probe = candidate / ".write_probe"
        probe.write_text("ok", encoding="utf-8")
        probe.unlink(missing_ok=True)
        return candidate
    except OSError:
        fallback = Path(tempfile.gettempdir()) / "manimgl-3b1b-cache"
        fallback.mkdir(parents=True, exist_ok=True)
        return fallback


def atlas_digest(atlas_path: Path) -> str:
    return hashlib.sha256(atlas_path.read_bytes()).hexdigest()[:16]


SCHEMA_VERSION = "v2b"


def ensure_index(
    atlas_path: Path = DEFAULT_ATLAS,
    cache_dir: Path | None = None,
    rebuild: bool = False,
) -> Path:
    """Build (or reuse) a content-addressed SQLite FTS5 database for `atlas_path`."""
    if not atlas_path.is_file():
        raise FileNotFoundError(f"Atlas JSONL not found: {atlas_path}")
    cdir = cache_dir if cache_dir is not None else default_cache_dir()
    cdir.mkdir(parents=True, exist_ok=True)
    digest = atlas_digest(atlas_path)
    db_path = cdir / f"atlas_{SCHEMA_VERSION}_{digest}.sqlite"
    if db_path.is_file() and not rebuild:
        return db_path

    fd, tmp_name = tempfile.mkstemp(prefix=".atlas_tmp_", suffix=".sqlite", dir=str(cdir))
    os.close(fd)
    tmp_path = Path(tmp_name)
    try:
        conn = sqlite3.connect(str(tmp_path))
        try:
            conn.execute("PRAGMA journal_mode=OFF")
            conn.execute("PRAGMA synchronous=OFF")
            conn.execute(
                """
                CREATE TABLE entries (
                    rowid INTEGER PRIMARY KEY,
                    id TEXT UNIQUE NOT NULL,
                    record_type TEXT NOT NULL,
                    era TEXT NOT NULL,
                    year INTEGER NOT NULL,
                    series TEXT NOT NULL,
                    video_slug TEXT NOT NULL,
                    source_file TEXT NOT NULL,
                    scene_class TEXT NOT NULL,
                    technique TEXT NOT NULL,
                    technique_text TEXT NOT NULL,
                    payload_json TEXT NOT NULL
                )
                """
            )
            cols_sql = ", ".join(FTS_COLUMNS)
            conn.execute(
                f"CREATE VIRTUAL TABLE entries_fts USING fts5({cols_sql}, tokenize='unicode61 remove_diacritics 2')"
            )

            rows_meta: list[tuple[Any, ...]] = []
            rows_fts: list[tuple[Any, ...]] = []
            for idx, line in enumerate(atlas_path.read_text(encoding="utf-8").splitlines(), start=1):
                if not line.strip():
                    continue
                rec = json.loads(line)
                tags_text = " ".join(str(t) for t in rec.get("tags", []))
                technique_text = " ".join(
                    str(x)
                    for x in (
                        rec.get("technique", ""),
                        rec.get("shader_or_3d_pattern", ""),
                        rec.get("modern_wgpu_pattern", ""),
                        tags_text,
                    )
                    if x
                ).lower()
                rows_meta.append(
                    (
                        idx,
                        rec["id"],
                        rec["record_type"],
                        rec["era"],
                        int(rec["year"]),
                        rec["series"],
                        rec["video_slug"],
                        rec["source_file"],
                        rec["scene_class"],
                        rec.get("technique", ""),
                        technique_text,
                        json.dumps(rec, ensure_ascii=False),
                    )
                )
                rows_fts.append(
                    (
                        idx,
                        rec["id"],
                        rec["series"],
                        rec["video_slug"],
                        rec["source_file"],
                        rec["scene_class"],
                        rec["math_topic"],
                        rec["visual_metaphor"],
                        rec.get("pedagogy_beat", ""),
                        rec.get("technique", ""),
                        rec.get("shader_or_3d_pattern", ""),
                        rec.get("audio_timing_note", ""),
                        rec.get("visual_economy_rule", ""),
                        rec.get("modern_wgpu_pattern", ""),
                        tags_text,
                    )
                )

            conn.executemany(
                "INSERT INTO entries VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                rows_meta,
            )
            placeholders = ", ".join(["?"] * (len(FTS_COLUMNS) + 1))
            conn.executemany(
                f"INSERT INTO entries_fts(rowid, {cols_sql}) VALUES ({placeholders})",
                rows_fts,
            )
            conn.execute("CREATE INDEX idx_entries_era ON entries(era)")
            conn.execute("CREATE INDEX idx_entries_year ON entries(year)")
            conn.execute("CREATE INDEX idx_entries_type ON entries(record_type)")
            conn.execute("CREATE INDEX idx_entries_slug ON entries(video_slug)")
            conn.commit()
        finally:
            conn.close()
        os.replace(tmp_path, db_path)
    except Exception:
        tmp_path.unlink(missing_ok=True)
        raise

    return db_path


def sanitize_fts_query(raw: str, joiner: str = "AND") -> str:
    """Turn arbitrary math/code/natural-language input into a safe FTS5 MATCH string."""
    tokens = [tok.lower() for tok in TOKEN_RE.findall(raw) if tok.strip()]
    if not tokens:
        return ""
    # Deduplicate preserving order while supporting prefix search for words >= 4 chars
    seen: set[str] = set()
    terms: list[str] = []
    for tok in tokens:
        if tok in seen:
            continue
        seen.add(tok)
        if len(tok) >= 4 and tok.isalpha():
            terms.append(f'"{tok}"*')
        else:
            terms.append(f'"{tok}"')
    return f" {joiner} ".join(terms)


def _escape_like(value: str) -> str:
    """Escape SQLite LIKE metacharacters so % and _ match literally."""
    return value.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")


def search_atlas(
    query: str = "",
    *,
    era: str | None = None,
    series: str | None = None,
    technique: str | None = None,
    record_type: str | None = None,
    slug: str | None = None,
    year: int | None = None,
    entry_id: str | None = None,
    limit: int = 5,
    atlas_path: Path = DEFAULT_ATLAS,
    cache_dir: Path | None = None,
    rebuild: bool = False,
) -> list[dict[str, Any]]:
    """Query the 3b1b FTS5 index with BM25 ranking and optional metadata filters."""
    if limit <= 0:
        return []
    safe_limit = min(int(limit), 10000)
    if year is not None and not (1900 <= int(year) <= 2100):
        return []
    db_path = ensure_index(atlas_path=atlas_path, cache_dir=cache_dir, rebuild=rebuild)
    conn = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)
    try:
        where_clauses: list[str] = []
        params: list[Any] = []

        if entry_id:
            where_clauses.append("e.id = ?")
            params.append(entry_id.strip())
        if era:
            where_clauses.append(r"LOWER(e.era) LIKE ? ESCAPE '\'")
            params.append(f"%{_escape_like(era.strip().lower())}%")
        if series:
            where_clauses.append(r"LOWER(e.series) LIKE ? ESCAPE '\'")
            params.append(f"%{_escape_like(series.strip().lower())}%")
        if record_type:
            where_clauses.append("LOWER(e.record_type) = ?")
            params.append(record_type.strip().lower())
        if slug:
            where_clauses.append(r"LOWER(e.video_slug) LIKE ? ESCAPE '\'")
            params.append(f"%{_escape_like(slug.strip().lower())}%")
        if year is not None:
            where_clauses.append("e.year = ?")
            params.append(int(year))
        if technique and technique.strip():
            # Strict technique filter across technique/shader/wgpu/tags values (never JSON keys!)
            where_clauses.append(r"e.technique_text LIKE ? ESCAPE '\'")
            params.append(f"%{_escape_like(technique.strip().lower())}%")

        q_clean = query.strip()
        weights_sql = ", ".join(str(w) for w in BM25_WEIGHTS)

        def _run_fts(match_expr: str) -> list[dict[str, Any]]:
            clauses = ["entries_fts MATCH ?"] + where_clauses
            sql = f"""
                SELECT e.payload_json, bm25(entries_fts, {weights_sql}) AS score
                FROM entries_fts
                JOIN entries e ON e.rowid = entries_fts.rowid
                WHERE {' AND '.join(clauses)}
                ORDER BY score ASC, e.year DESC, e.id ASC
                LIMIT ?
            """
            rows = conn.execute(sql, [match_expr, *params, safe_limit]).fetchall()
            out: list[dict[str, Any]] = []
            for payload, score in rows:
                rec = json.loads(payload)
                rec["_score"] = round(-float(score), 4)
                out.append(rec)
            return out

        if q_clean:
            and_expr = sanitize_fts_query(q_clean, "AND")
            if and_expr:
                hits = _run_fts(and_expr)
                if hits:
                    return hits
                or_expr = sanitize_fts_query(q_clean, "OR")
                if or_expr and or_expr != and_expr:
                    return _run_fts(or_expr)
            return []

        where_sql = f"WHERE {' AND '.join(where_clauses)}" if where_clauses else ""
        sql = f"""
            SELECT e.payload_json
            FROM entries e
            {where_sql}
            ORDER BY e.year DESC, e.id ASC
            LIMIT ?
        """
        rows = conn.execute(sql, [*params, safe_limit]).fetchall()
        out = []
        for (payload,) in rows:
            rec = json.loads(payload)
            rec["_score"] = 0.0
            out.append(rec)
        return out
    finally:
        conn.close()


def atlas_stats(
    atlas_path: Path = DEFAULT_ATLAS,
    cache_dir: Path | None = None,
) -> dict[str, Any]:
    db_path = ensure_index(atlas_path=atlas_path, cache_dir=cache_dir)
    conn = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)
    try:
        total = conn.execute("SELECT COUNT(*) FROM entries").fetchone()[0]
        by_type = dict(conn.execute("SELECT record_type, COUNT(*) FROM entries GROUP BY record_type").fetchall())
        by_era = dict(conn.execute("SELECT era, COUNT(*) FROM entries GROUP BY era").fetchall())
        unique_files = conn.execute(
            "SELECT COUNT(DISTINCT source_file) FROM entries WHERE source_file != ''"
        ).fetchone()[0]
        unique_slugs = conn.execute(
            "SELECT COUNT(DISTINCT video_slug) FROM entries WHERE video_slug != ''"
        ).fetchone()[0]
        year_min, year_max = conn.execute("SELECT MIN(year), MAX(year) FROM entries").fetchone()
        return {
            "atlas_path": str(atlas_path),
            "cache_db": str(db_path),
            "total_records": total,
            "by_record_type": by_type,
            "by_era": by_era,
            "unique_source_files": unique_files,
            "unique_video_slugs": unique_slugs,
            "year_span": [year_min, year_max],
        }
    finally:
        conn.close()


def format_human(results: list[dict[str, Any]], elapsed_ms: float) -> str:
    if not results:
        return f"No matches found ({elapsed_ms:.1f} ms)."
    lines = [f"Found {len(results)} match(es) in {elapsed_ms:.1f} ms:\n"]
    for i, r in enumerate(results, start=1):
        score_str = f" | score={r['_score']:.2f}" if r.get("_score") else ""
        lines.append(
            f"[{i}] {r['id']} ({r['year']} · {r['series']} · {r['record_type']}{score_str})"
        )
        lines.append(f"    Source:   {r['source_file']} :: {r['scene_class']}  [{r['video_slug']}]")
        lines.append(f"    Topic:    {r['math_topic']}")
        lines.append(f"    Metaphor: {r['visual_metaphor']}")
        if r.get("audio_timing_note"):
            lines.append(f"    Timing:   {r['audio_timing_note']}")
        if r.get("visual_economy_rule"):
            lines.append(f"    Economy:  {r['visual_economy_rule']}")
        lines.append(f"    wgpu 1.7: {r['modern_wgpu_pattern']}")
        lines.append("")
    return "\n".join(lines).rstrip()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Search the unified 2015-2026 3Blue1Brown FTS5 atlas (BM25)."
    )
    parser.add_argument("positional_query", nargs="?", default="", help="Free-text search query.")
    parser.add_argument("--query", "-q", default="", help="Free-text search query (alternative to positional).")
    parser.add_argument("--era", help="Filter by era substring (e.g. 2015-2020, 2021-2026, 2024-2026).")
    parser.add_argument("--series", help="Filter by series substring (e.g. 'Linear Algebra', 'Deep Learning').")
    parser.add_argument("--technique", help="Filter/boost by technique or API keyword (e.g. WGSL, StreamLines, reorient).")
    parser.add_argument(
        "--record-type",
        choices=("classic_scene", "modern_scene", "video_audio_beat"),
        help="Filter by record type.",
    )
    parser.add_argument("--slug", help="Filter by video slug substring.")
    parser.add_argument("--year", type=int, help="Filter by exact year (2015-2026).")
    parser.add_argument("--id", dest="entry_id", help="Exact record ID lookup.")
    parser.add_argument("--limit", "-n", type=int, default=5, help="Max results to return (default: 5).")
    parser.add_argument("--json", action="store_true", dest="as_json", help="Emit JSON output.")
    parser.add_argument("--stats", action="store_true", help="Print atlas index statistics and exit.")
    parser.add_argument("--rebuild", action="store_true", help="Force rebuild of the cached FTS5 index.")
    parser.add_argument("--atlas", type=Path, default=DEFAULT_ATLAS, help="Path to 3b1b_atlas_v2.jsonl.")
    parser.add_argument("--cache-dir", type=Path, default=None, help="Override SQLite cache directory.")
    args = parser.parse_args(argv)

    t0 = time.perf_counter()
    if args.stats:
        info = atlas_stats(atlas_path=args.atlas, cache_dir=args.cache_dir)
        info["elapsed_ms"] = round((time.perf_counter() - t0) * 1000.0, 2)
        print(json.dumps(info, indent=2, ensure_ascii=False))
        return 0

    query = " ".join(p for p in (args.positional_query.strip(), args.query.strip()) if p)
    if not any([query, args.era, args.series, args.technique, args.record_type, args.slug, args.year is not None, args.entry_id]):
        parser.print_help(sys.stderr)
        return 2
    if args.limit < 0:
        print("ERROR: --limit must be >= 0", file=sys.stderr)
        return 2

    results = search_atlas(
        query=query,
        era=args.era,
        series=args.series,
        technique=args.technique,
        record_type=args.record_type,
        slug=args.slug,
        year=args.year,
        entry_id=args.entry_id,
        limit=args.limit,
        atlas_path=args.atlas,
        cache_dir=args.cache_dir,
        rebuild=args.rebuild,
    )
    elapsed_ms = (time.perf_counter() - t0) * 1000.0

    if args.as_json:
        print(
            json.dumps(
                {
                    "query": query,
                    "count": len(results),
                    "elapsed_ms": round(elapsed_ms, 2),
                    "results": results,
                },
                indent=2,
                ensure_ascii=False,
            )
        )
    else:
        print(format_human(results, elapsed_ms))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
