#!/usr/bin/env python3
"""Static anti-slop and ManimGL 1.7.2 (wgpu) API linter for 3b1b-grade scenes.

Pure Python stdlib (no external dependencies). Checks 15 concrete failure modes
(MGL-01..MGL-15) documented in ../references/anti-patterns.md:
  - ERROR (MGL-01..MGL-07): runtime crashes, ManimCE / custom/ leaks, silent wgpu bugs
  - WARN  (MGL-08..MGL-15): 3D depth-test bugs, unpinned HUDs, missing pauses, visual slop

Usage:
  python3 lint_manimgl_scene.py scene.py [more.py ...] [--strict] [--json]

Inline suppression: append `# noqa: MGL-10` (or `# noqa: MGL-10, MGL-15`) on a line.
"""

from __future__ import annotations

import argparse
import ast
import io
import json
import re
import sys
import tokenize
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Iterable

CE_ONLY_NAMES = {
    "MathTex": "Use Tex(R'...', t2c=...) or styled_tex(...) in ManimGL 1.7.2.",
    "Create": "Use ShowCreation(...) in ManimGL 1.7.2.",
    "MovingCameraScene": "Inherit from InteractiveScene and animate self.frame instead.",
    "TexTemplate": "Pass additional_preamble=... or template=... to Tex(...) in ManimGL.",
}

CE_ONLY_METHODS = {
    "move_camera": "Use self.frame.animate.reorient(theta, phi, gamma, center, height).",
    "set_camera_orientation": "Use self.frame.reorient(theta, phi, gamma, center, height).",
    "begin_ambient_camera_rotation": "Use self.frame.add_ambient_rotation(rate=...).",
    "add_fixed_in_frame_mobjects": "Call mob.fix_in_frame() on HUD mobjects instead.",
}

ENTRY_EXIT_ANIMS = {
    "FadeIn",
    "ShowCreation",
    "Write",
    "GrowFromCenter",
    "FadeOut",
    "Uncreate",
    "VFadeIn",
    "DrawBorderThenFill",
}

TEX_CREATORS = {"Tex", "TexText", "styled_tex"}
SURFACE_CREATORS = {"Surface", "ParametricSurface", "Sphere"}
RADIAN_MARKERS = {"DEG", "DEGREES", "PI", "TAU"}

COLOR_FAMILIES = (
    "BLUE",
    "TEAL",
    "GREEN",
    "YELLOW",
    "GOLD",
    "ORANGE",
    "RED",
    "PINK",
    "PURPLE",
    "MAROON",
)
COLOR_RE = re.compile(r"^(" + "|".join(COLOR_FAMILIES) + r")(?:_[A-E])?$")
NOQA_RE = re.compile(r"#\s*noqa:\s*([A-Z0-9,\s-]+)", re.IGNORECASE)
CONTROL_ESCAPES = set("\a\b\f\t\r\v")


@dataclass(frozen=True)
class Finding:
    file: str
    line: int
    rule: str
    severity: str  # "ERROR" or "WARN"
    message: str
    fix: str


def _parse_noqa_map(source: str) -> dict[int, set[str]]:
    suppressed: dict[int, set[str]] = {}
    for lineno, text in enumerate(source.splitlines(), start=1):
        match = NOQA_RE.search(text)
        if match:
            codes = {c.strip().upper() for c in match.group(1).split(",") if c.strip()}
            suppressed[lineno] = codes
    return suppressed


def _collect_string_tokens(source: str) -> dict[tuple[int, int], str]:
    """Map (line, col) of string literal tokens to their raw source text."""
    tokens: dict[tuple[int, int], str] = {}
    try:
        for tok in tokenize.generate_tokens(io.StringIO(source).readline):
            if tok.type == tokenize.STRING:
                tokens[(tok.start[0], tok.start[1])] = tok.string
    except tokenize.TokenError:
        pass
    return tokens


def _call_name(node: ast.Call) -> str | None:
    if isinstance(node.func, ast.Name):
        return node.func.id
    if isinstance(node.func, ast.Attribute):
        return node.func.attr
    return None


def _is_numeric_literal(node: ast.AST) -> bool:
    if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)) and not isinstance(node.value, bool):
        return True
    if isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.UAdd, ast.USub)):
        return _is_numeric_literal(node.operand)
    return False


def _numeric_value(node: ast.AST) -> float | None:
    if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)) and not isinstance(node.value, bool):
        return float(node.value)
    if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.USub):
        v = _numeric_value(node.operand)
        return -v if v is not None else None
    if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.UAdd):
        return _numeric_value(node.operand)
    return None


def _contains_name(node: ast.AST, names: set[str]) -> bool:
    return any(isinstance(n, ast.Name) and n.id in names for n in ast.walk(node))


def _contains_call(node: ast.AST, attr_or_name: str) -> bool:
    for n in ast.walk(node):
        if isinstance(n, ast.Call) and _call_name(n) == attr_or_name:
            return True
    return False


def _assigned_targets(node: ast.Assign) -> list[str]:
    names: list[str] = []
    for target in node.targets:
        for sub in ast.walk(target):
            if isinstance(sub, ast.Name):
                names.append(sub.id)
    return names


def _is_raw_string_token(raw: str) -> bool:
    prefix = re.match(r"^[rRuUbBfF]*", raw)
    return bool(prefix and "r" in prefix.group(0).lower())


def _expr_has_chain_call(expr: ast.AST, method_name: str) -> bool:
    """Check whether an expression or call chain invokes `.method_name(...)`."""
    return _contains_call(expr, method_name)


def _is_self_play(stmt: ast.stmt) -> ast.Call | None:
    if isinstance(stmt, ast.Expr) and isinstance(stmt.value, ast.Call):
        call = stmt.value
        if (
            isinstance(call.func, ast.Attribute)
            and call.func.attr == "play"
            and isinstance(call.func.value, ast.Name)
            and call.func.value.id == "self"
        ):
            return call
    return None


def _is_self_wait(stmt: ast.stmt) -> bool:
    if isinstance(stmt, ast.Expr) and isinstance(stmt.value, ast.Call):
        call = stmt.value
        if (
            isinstance(call.func, ast.Attribute)
            and call.func.attr == "wait"
            and isinstance(call.func.value, ast.Name)
            and call.func.value.id == "self"
        ):
            return True
    return False


def _single_anim_target(play_call: ast.Call, anim_name: str) -> str | None:
    if len(play_call.args) != 1:
        return None
    arg = play_call.args[0]
    if isinstance(arg, ast.Call) and _call_name(arg) == anim_name and arg.args:
        first = arg.args[0]
        if isinstance(first, ast.Name):
            return first.id
    return None


def _has_translucent_surface(method: ast.AST) -> tuple[bool, int]:
    """Detect Surface/ParametricSurface/Sphere with opacity < 1.0 inside a method."""
    surface_vars: set[str] = set()
    surface_line = 0
    translucent = False

    for node in ast.walk(method):
        if isinstance(node, ast.Assign) and isinstance(node.value, ast.Call):
            cname = _call_name(node.value)
            if cname in SURFACE_CREATORS or (
                cname == "get_graph" and any(isinstance(k, ast.keyword) and k.arg == "resolution" for k in node.value.keywords)
            ):
                surface_vars.update(_assigned_targets(node))
                surface_line = surface_line or node.lineno
                for kw in node.value.keywords:
                    if kw.arg in ("opacity", "fill_opacity"):
                        val = _numeric_value(kw.value)
                        if val is not None and val < 1.0:
                            translucent = True

    for node in ast.walk(method):
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute):
            attr = node.func.attr
            recv = node.func.value
            is_surf = isinstance(recv, ast.Name) and recv.id in surface_vars
            if not is_surf and isinstance(recv, ast.Call):
                is_surf = _call_name(recv) in SURFACE_CREATORS
            if not is_surf:
                continue
            if attr == "set_opacity" and node.args:
                val = _numeric_value(node.args[0])
                if val is not None and val < 1.0:
                    translucent = True
                    surface_line = surface_line or node.lineno
            elif attr == "set_color":
                if len(node.args) >= 2:
                    val = _numeric_value(node.args[1])
                    if val is not None and val < 1.0:
                        translucent = True
                        surface_line = surface_line or node.lineno
                for kw in node.keywords:
                    if kw.arg == "opacity":
                        val = _numeric_value(kw.value)
                        if val is not None and val < 1.0:
                            translucent = True
                            surface_line = surface_line or node.lineno
            elif attr == "set_fill":
                if len(node.args) >= 2:
                    val = _numeric_value(node.args[1])
                    if val is not None and val < 1.0:
                        translucent = True
                        surface_line = surface_line or node.lineno
                for kw in node.keywords:
                    if kw.arg == "opacity":
                        val = _numeric_value(kw.value)
                        if val is not None and val < 1.0:
                            translucent = True
                            surface_line = surface_line or node.lineno

    return translucent, surface_line


def lint_source(source: str, filename: str = "<string>") -> list[Finding]:
    findings: list[Finding] = []
    noqa = _parse_noqa_map(source)
    str_tokens = _collect_string_tokens(source)

    def add(line: int, rule: str, severity: str, message: str, fix: str) -> None:
        if rule in noqa.get(line, set()):
            return
        findings.append(Finding(filename, line, rule, severity, message, fix))

    try:
        tree = ast.parse(source, filename=filename)
    except SyntaxError as exc:
        add(
            exc.lineno or 1,
            "MGL-00",
            "ERROR",
            f"Python syntax error: {exc.msg}",
            "Fix Python syntax before linting.",
        )
        return findings

    local_defs: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            local_defs.add(node.name)
        elif isinstance(node, ast.Assign):
            local_defs.update(_assigned_targets(node))

    # MGL-01: Forbidden ManimCE and private 3b1b/videos imports
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                top = alias.name.split(".")[0]
                if top in ("manim", "manim_imports_ext", "custom"):
                    add(
                        node.lineno,
                        "MGL-01",
                        "ERROR",
                        f"Forbidden import '{alias.name}' (ManimCE or private 3b1b custom/ dependency).",
                        "Use 'from manim_cube_ext import *' (or 'from manimlib import *').",
                    )
        elif isinstance(node, ast.ImportFrom):
            mod = node.module or ""
            top = mod.split(".")[0]
            if top in ("manim", "manim_imports_ext", "custom"):
                add(
                    node.lineno,
                    "MGL-01",
                    "ERROR",
                    f"Forbidden import from '{mod}' (ManimCE or private 3b1b custom/ dependency).",
                    "Use 'from manim_cube_ext import *' (or 'from manimlib import *').",
                )

    # MGL-02, MGL-03, MGL-04, MGL-05, MGL-07, MGL-11 across module
    for node in ast.walk(tree):
        # MGL-02: ManimCE-only symbols & camera methods
        if isinstance(node, ast.Name) and isinstance(node.ctx, ast.Load):
            if node.id in CE_ONLY_NAMES and node.id not in local_defs:
                add(
                    node.lineno,
                    "MGL-02",
                    "ERROR",
                    f"ManimCE-only symbol '{node.id}' does not exist in ManimGL 1.7.2.",
                    CE_ONLY_NAMES[node.id],
                )
            elif node.id == "CYAN" and "CYAN" not in local_defs:
                add(
                    node.lineno,
                    "MGL-05",
                    "ERROR",
                    "Color constant 'CYAN' does not exist in manimlib.",
                    "Use TEAL, TEAL_C, or BLUE_B instead.",
                )

        if isinstance(node, ast.Attribute):
            if node.attr in CE_ONLY_METHODS:
                add(
                    node.lineno,
                    "MGL-02",
                    "ERROR",
                    f"ManimCE-only method '.{node.attr}()' is unsupported in ManimGL 1.7.2.",
                    CE_ONLY_METHODS[node.attr],
                )
            if (
                node.attr == "frame"
                and isinstance(node.value, ast.Attribute)
                and node.value.attr == "camera"
            ):
                add(
                    node.lineno,
                    "MGL-02",
                    "ERROR",
                    "ManimCE 'camera.frame' does not exist in ManimGL 1.7.2.",
                    "Use 'self.frame' on InteractiveScene.",
                )

        # MGL-03: Mutating camera.background_color
        if isinstance(node, ast.Assign):
            for target in node.targets:
                if (
                    isinstance(target, ast.Attribute)
                    and target.attr == "background_color"
                    and isinstance(target.value, ast.Attribute)
                    and target.value.attr == "camera"
                ):
                    add(
                        node.lineno,
                        "MGL-03",
                        "ERROR",
                        "Mutating camera.background_color inside a scene is a no-op in ManimGL 1.7.2 wgpu.",
                        "Call apply_theme(self, name='3b1b', gradient=True) at the start of construct().",
                    )

        # MGL-04: TrueDot(<numeric>) passing radius as point
        if isinstance(node, ast.Call) and _call_name(node) == "TrueDot":
            if node.args and _is_numeric_literal(node.args[0]):
                add(
                    node.lineno,
                    "MGL-04",
                    "ERROR",
                    "TrueDot() first positional argument is 'center' (point), not 'radius'.",
                    "Pass TrueDot(point, radius=0.055) or glow_dot(point, color=YELLOW).",
                )

        # MGL-07: Non-raw LaTeX strings with backslash escapes
        if isinstance(node, ast.Call) and _call_name(node) in TEX_CREATORS:
            for arg in node.args:
                if isinstance(arg, ast.Constant) and isinstance(arg.value, str):
                    raw_tok = str_tokens.get((arg.lineno, arg.col_offset), "")
                    has_ctrl = any(ch in CONTROL_ESCAPES for ch in arg.value)
                    non_raw_backslash = bool(raw_tok) and not _is_raw_string_token(raw_tok) and "\\" in raw_tok
                    if has_ctrl or non_raw_backslash:
                        add(
                            arg.lineno,
                            "MGL-07",
                            "ERROR",
                            "LaTeX string without raw prefix (r'...' / R'...') risks broken backslash escapes (\\frac, \\theta, \\alpha).",
                            "Prefix every TeX string literal with R'...' or r'...'.",
                        )

        # MGL-11: Radians passed to reorient(...)
        if isinstance(node, ast.Call) and _call_name(node) == "reorient":
            angle_nodes: list[ast.AST] = list(node.args[:3])
            for kw in node.keywords:
                if kw.arg in ("theta_degrees", "phi_degrees", "gamma_degrees"):
                    angle_nodes.append(kw.value)
            if any(_contains_name(expr, RADIAN_MARKERS) for expr in angle_nodes):
                add(
                    node.lineno,
                    "MGL-11",
                    "WARN",
                    "frame.reorient() expects DEGREES, but DEG/DEGREES/PI/TAU was passed.",
                    "Pass plain degree numbers: frame.animate.reorient(30, 65, 0, center, height).",
                )

    # Scene-level checks (MGL-06, MGL-08..MGL-10, MGL-12..MGL-15)
    for cls in (n for n in tree.body if isinstance(n, ast.ClassDef)):
        base_names = [
            b.id if isinstance(b, ast.Name) else (b.attr if isinstance(b, ast.Attribute) else "")
            for b in cls.bases
        ]
        is_scene = any(b in ("InteractiveScene", "Scene", "ThreeDScene", "MovingCameraScene") for b in base_names)
        if not is_scene:
            continue

        # MGL-08: Legacy Scene / ThreeDScene
        if any(b in ("Scene", "ThreeDScene") for b in base_names):
            bad_base = next(b for b in base_names if b in ("Scene", "ThreeDScene"))
            add(
                cls.lineno,
                "MGL-08",
                "WARN",
                f"Scene '{cls.name}' inherits from legacy '{bad_base}' instead of InteractiveScene.",
                "Inherit from InteractiveScene for unified 2D/3D frame support in ManimGL 1.7.2.",
            )

        methods = {
            m.name: m
            for m in cls.body
            if isinstance(m, (ast.FunctionDef, ast.AsyncFunctionDef))
        }
        construct = methods.get("construct")
        setup = methods.get("setup")

        # MGL-09: Missing apply_theme(self)
        scene_body_nodes = [m for m in (setup, construct) if m is not None]
        has_theme = any(
            _contains_call(m, "apply_theme")
            or _contains_call(m, "FullScreenRectangle")
            or _contains_call(m, "get_gradient_backdrop")
            for m in scene_body_nodes
        )
        if construct is not None and not has_theme:
            add(
                construct.lineno,
                "MGL-09",
                "WARN",
                f"Scene '{cls.name}' does not call apply_theme(self) (or place a backdrop plate).",
                "Call apply_theme(self, gradient=True) as the first line of construct().",
            )

        # MGL-15b: Chromatic rainbow overload across scene class
        color_families: set[str] = set()
        for n in ast.walk(cls):
            if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Load):
                m = COLOR_RE.match(n.id)
                if m:
                    color_families.add(m.group(1))
        if len(color_families) > 5:
            add(
                cls.lineno,
                "MGL-15",
                "WARN",
                f"Scene '{cls.name}' uses {len(color_families)} chromatic color families ({', '.join(sorted(color_families))}); risks rainbow slop.",
                "Cap palette to <= 4 semantic color roles (1 primary, 1 highlight, <= 2 contrast) plus muted greys.",
            )

        # Per-method analyses across all methods of the scene
        for method in methods.values():
            _lint_scene_method(method, cls, add)

    return sorted(findings, key=lambda f: (f.line, 0 if f.severity == "ERROR" else 1, f.rule))


def _lint_scene_method(method: ast.FunctionDef | ast.AsyncFunctionDef, cls: ast.ClassDef, add) -> None:
    # Track always_redraw variables and Tex/TexText variables
    always_redraw_vars: set[str] = set()
    bare_tex_vars: dict[str, int] = {}
    all_tex_vars: set[str] = set()
    vars_with_backstroke: set[str] = set()
    vgroup_members: dict[str, set[str]] = {}

    for node in ast.walk(method):
        if isinstance(node, ast.Assign):
            targets = _assigned_targets(node)
            val = node.value
            if isinstance(val, ast.Call):
                cname = _call_name(val)
                if cname == "always_redraw":
                    always_redraw_vars.update(targets)
                elif cname in ("Tex", "TexText"):
                    all_tex_vars.update(targets)
                    if not _expr_has_chain_call(val, "set_backstroke"):
                        for t in targets:
                            bare_tex_vars[t] = node.lineno
                elif cname == "styled_tex":
                    all_tex_vars.update(targets)
                elif cname == "VGroup":
                    members = {a.id for a in val.args if isinstance(a, ast.Name)}
                    for t in targets:
                        vgroup_members[t] = members
                    if _expr_has_chain_call(val, "set_backstroke"):
                        vars_with_backstroke.update(members)
                elif _expr_has_chain_call(val, "VGroup"):
                    # Handle chained calls such as grp = VGroup(a, b).set_backstroke(BLACK, 4)
                    members: set[str] = set()
                    for sub in ast.walk(val):
                        if isinstance(sub, ast.Call) and _call_name(sub) == "VGroup":
                            members.update(a.id for a in sub.args if isinstance(a, ast.Name))
                    for t in targets:
                        vgroup_members[t] = members
                    if _expr_has_chain_call(val, "set_backstroke"):
                        vars_with_backstroke.update(members)
                elif _expr_has_chain_call(val, "Tex") or _expr_has_chain_call(val, "TexText"):
                    all_tex_vars.update(targets)
                    if not _expr_has_chain_call(val, "set_backstroke"):
                        for t in targets:
                            bare_tex_vars[t] = node.lineno
                elif _expr_has_chain_call(val, "styled_tex"):
                    all_tex_vars.update(targets)

        if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and node.func.attr == "set_backstroke":
            # Walk down chained attribute calls to find root Name
            cur: ast.AST = node.func.value
            while isinstance(cur, ast.Call) and isinstance(cur.func, ast.Attribute):
                cur = cur.func.value
            if isinstance(cur, ast.Name):
                vars_with_backstroke.add(cur.id)
                vars_with_backstroke.update(vgroup_members.get(cur.id, set()))

    # MGL-06: Animating always_redraw without suspend_mobject_updating=True
    for node in ast.walk(method):
        if isinstance(node, ast.Call) and _call_name(node) in ENTRY_EXIT_ANIMS and node.args:
            target = node.args[0]
            is_ar = (
                (isinstance(target, ast.Name) and target.id in always_redraw_vars)
                or (isinstance(target, ast.Call) and _call_name(target) == "always_redraw")
            )
            if is_ar:
                has_suspend = any(
                    kw.arg == "suspend_mobject_updating"
                    and isinstance(kw.value, ast.Constant)
                    and kw.value.value is True
                    for kw in node.keywords
                )
                if not has_suspend:
                    add(
                        node.lineno,
                        "MGL-06",
                        "ERROR",
                        f"Animating always_redraw mobject with {_call_name(node)}() without suspend_mobject_updating=True.",
                        f"Pass {_call_name(node)}(mob, suspend_mobject_updating=True).",
                    )

    # MGL-10: Bare Tex/TexText without backstroke
    for var, lineno in bare_tex_vars.items():
        if var not in vars_with_backstroke:
            add(
                lineno,
                "MGL-10",
                "WARN",
                f"TeX mobject '{var}' has no .set_backstroke(...) call (may lose contrast over curves/grids).",
                "Use styled_tex(...) from manim_cube_ext or chain .set_backstroke(backstroke_color(), 4).",
            )

    # MGL-12: Translucent 3D surface + SurfaceMesh without deactivate_depth_test
    has_mesh = _contains_call(method, "SurfaceMesh")
    translucent, surf_line = _has_translucent_surface(method)
    if has_mesh and translucent and not _contains_call(method, "deactivate_depth_test"):
        add(
            surf_line or method.lineno,
            "MGL-12",
            "WARN",
            "Translucent 3D surface paired with SurfaceMesh without .deactivate_depth_test() (wgpu depth-hole risk).",
            "Call .deactivate_depth_test() on both the translucent surface and its SurfaceMesh.",
        )

    # MGL-13: Unpinned HUD/title in a 3D reorient scene
    uses_reorient = _contains_call(method, "reorient")
    if uses_reorient:
        has_hud_pin = _contains_call(method, "fix_in_frame") or _contains_call(method, "make_header")
        if not has_hud_pin:
            for node in ast.walk(method):
                if isinstance(node, ast.Call) and _call_name(node) in ("to_edge", "to_corner"):
                    add(
                        node.lineno,
                        "MGL-13",
                        "WARN",
                        "Screen-anchored title/HUD (.to_edge/.to_corner) in a 3D reorient scene without .fix_in_frame().",
                        "Pin 3D HUD overlays with make_header(...) or .fix_in_frame().set_z_index(10).",
                    )
                    break

    # MGL-14b: mob.become(...) inside add_updater without set_z_index
    for node in ast.walk(method):
        if isinstance(node, ast.Call) and _call_name(node) == "add_updater" and node.args:
            cb = node.args[0]
            if isinstance(cb, ast.Lambda):
                if _contains_call(cb, "become") and not _contains_call(cb, "set_z_index"):
                    add(
                        node.lineno,
                        "MGL-14",
                        "WARN",
                        "Updater calls .become(...) without re-applying .set_z_index(...) (become() resets z_index in 1.7.2).",
                        "Chain .set_z_index(z) after .become(...) inside the updater.",
                    )

    # Checks scoped specifically to construct()
    if method.name != "construct":
        return

    # MGL-14a: Missing breathing waits
    play_count = 0
    wait_count = 0
    consecutive_plays = 0
    max_consecutive_plays = 0
    burst_line = method.lineno
    prev_fadeout_tex: tuple[str, int] | None = None

    for stmt in method.body:
        play_call = _is_self_play(stmt)
        if play_call is not None:
            play_count += 1
            consecutive_plays += 1
            if consecutive_plays > max_consecutive_plays:
                max_consecutive_plays = consecutive_plays
                burst_line = stmt.lineno

            # MGL-15a: Blunt FadeOut(eq1) immediately followed by FadeIn(eq2)
            fo_target = _single_anim_target(play_call, "FadeOut")
            fi_target = _single_anim_target(play_call, "FadeIn")
            if prev_fadeout_tex and fi_target and fi_target in all_tex_vars:
                add(
                    stmt.lineno,
                    "MGL-15",
                    "WARN",
                    f"Blunt FadeOut({prev_fadeout_tex[0]}) followed immediately by FadeIn({fi_target}) on TeX mobjects.",
                    "Morph formulas with TransformMatchingTex, TransformFromCopy, or FadeTransform.",
                )
            prev_fadeout_tex = (fo_target, stmt.lineno) if (fo_target and fo_target in all_tex_vars) else None
        elif _is_self_wait(stmt):
            wait_count += 1
            consecutive_plays = 0
            prev_fadeout_tex = None
        else:
            # Loops/ifs that contain waits reset streak conservatively
            if _contains_call(stmt, "wait"):
                wait_count += 1
                consecutive_plays = 0
            if _contains_call(stmt, "play"):
                play_count += 1
            prev_fadeout_tex = None

    if play_count >= 2 and wait_count == 0:
        add(
            method.lineno,
            "MGL-14",
            "WARN",
            f"Scene '{cls.name}' has {play_count} self.play() calls and zero self.wait() breathing pauses.",
            "Insert self.wait(0.6) to self.wait(1.5) after conceptual reveals so beats settle cleanly.",
        )
    elif max_consecutive_plays >= 5:
        add(
            burst_line,
            "MGL-14",
            "WARN",
            f"Scene '{cls.name}' chains {max_consecutive_plays} consecutive self.play() calls without a self.wait() pause.",
            "Insert a 0.5-1.5s self.wait() breath between pedagogical beats.",
        )

    # MGL-15c: Zero-fate clutter overload
    added_count = 0
    for node in ast.walk(method):
        if isinstance(node, ast.Call):
            cname = _call_name(node)
            if cname == "add" and isinstance(node.func, ast.Attribute) and isinstance(node.func.value, ast.Name) and node.func.value.id == "self":
                added_count += len(node.args)
            elif cname in ("FadeIn", "ShowCreation", "Write", "GrowFromCenter"):
                added_count += 1
    has_fate = any(
        _contains_call(method, fn)
        for fn in ("set_opacity", "fade", "FadeOut", "Uncreate", "remove", "remove_all_except", "clear", "TransformMatchingTex", "ReplacementTransform", "FadeTransform")
    )
    if added_count > 12 and not has_fate:
        add(
            method.lineno,
            "MGL-15",
            "WARN",
            f"Scene '{cls.name}' adds {added_count} mobjects without ever dimming, morphing, or removing any (Law of Zero Excess).",
            "Give earlier mobjects an explicit fate: dim (.set_opacity(0.2)), morph, or FadeOut/remove_all_except.",
        )


def lint_files(paths: Iterable[Path]) -> list[Finding]:
    all_findings: list[Finding] = []
    for path in paths:
        src = path.read_text(encoding="utf-8")
        all_findings.extend(lint_source(src, str(path)))
    return all_findings


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Static anti-slop & ManimGL 1.7.2 (wgpu) linter for scene files."
    )
    parser.add_argument("files", nargs="+", type=Path, help="Python scene file(s) to lint.")
    parser.add_argument("--strict", action="store_true", help="Exit non-zero on WARN as well as ERROR.")
    parser.add_argument("--json", action="store_true", dest="as_json", help="Emit machine-readable JSON.")
    args = parser.parse_args(argv)

    missing = [p for p in args.files if not p.is_file()]
    if missing:
        for p in missing:
            print(f"ERROR: file not found: {p}", file=sys.stderr)
        return 2

    findings = lint_files(args.files)
    errors = [f for f in findings if f.severity == "ERROR"]
    warns = [f for f in findings if f.severity == "WARN"]

    if args.as_json:
        print(
            json.dumps(
                {
                    "files": [str(p) for p in args.files],
                    "errors": len(errors),
                    "warnings": len(warns),
                    "findings": [asdict(f) for f in findings],
                },
                indent=2,
            )
        )
    else:
        for f in findings:
            print(f"{f.file}:{f.line}: {f.severity} [{f.rule}] {f.message}")
            print(f"    fix: {f.fix}")
        print(
            f"manimgl-lint: {len(args.files)} file(s), "
            f"{len(errors)} error(s), {len(warns)} warning(s)"
        )

    if errors or (args.strict and warns):
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
