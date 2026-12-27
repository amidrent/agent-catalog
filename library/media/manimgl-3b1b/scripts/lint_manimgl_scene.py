#!/usr/bin/env python3
"""Static anti-slop and ManimGL 1.7.2 (wgpu) API linter for 3b1b-grade scenes.

Pure Python stdlib (no external dependencies). Checks 15 concrete failure modes
(MGL-01..MGL-15) documented in ../references/de-slop-and-invariants.md:
  - ERROR (MGL-01..MGL-07): runtime crashes, ManimCE / custom/ leaks, silent wgpu bugs
  - WARN  (MGL-08..MGL-15): legacy style, 3D depth-test bugs, unpinned HUDs, missing waits, visual slop

Usage:
  python3 -B lint_manimgl_scene.py scene.py [more.py ...] [--strict] [--json]

Inline suppression: append `# noqa: MGL-10` (or `# noqa: MGL-10, MGL-15`) as a real Python comment.
Syntax errors (MGL-00) cannot be suppressed.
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
    "begin_ambient_camera_rotation": "Use self.frame.add_ambient_rotation(angular_speed=...).",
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


def _scan_tokens(source: str) -> tuple[dict[int, set[str]], dict[tuple[int, int], str]]:
    """Collect `# noqa:` rules strictly from COMMENT tokens and raw STRING/FSTRING_START tokens.

    Keys in `str_tokens` use `(lineno, utf8_byte_col_offset)` to match Python `ast.AST.col_offset`
    even on lines containing non-ASCII/Unicode identifiers or text.
    """
    suppressed: dict[int, set[str]] = {}
    str_tokens: dict[tuple[int, int], str] = {}
    lines = source.splitlines(keepends=True)
    fstring_start_type = getattr(tokenize, "FSTRING_START", None)
    try:
        for tok in tokenize.generate_tokens(io.StringIO(source).readline):
            if tok.type == tokenize.COMMENT:
                match = NOQA_RE.search(tok.string)
                if match:
                    codes = {c.strip().upper() for c in match.group(1).split(",") if c.strip()}
                    # Syntax errors (MGL-00) can never be suppressed
                    codes.discard("MGL-00")
                    if codes:
                        suppressed.setdefault(tok.start[0], set()).update(codes)
            elif tok.type == tokenize.STRING or (fstring_start_type is not None and tok.type == fstring_start_type):
                ln, char_col = tok.start
                if 1 <= ln <= len(lines):
                    byte_col = len(lines[ln - 1][:char_col].encode("utf-8"))
                else:
                    byte_col = char_col
                str_tokens[(ln, byte_col)] = tok.string
    except (tokenize.TokenError, IndentationError):
        pass
    return suppressed, str_tokens


def _call_name(node: ast.Call) -> str | None:
    if isinstance(node.func, ast.Name):
        return node.func.id
    if isinstance(node.func, ast.Attribute):
        return node.func.attr
    return None


def _target_key(node: ast.AST) -> str | None:
    """Stable identifier key for simple variables (`d`) and dotted attrs (`self.d`)."""
    if isinstance(node, ast.Name):
        return node.id
    if isinstance(node, ast.Attribute):
        base = _target_key(node.value)
        return f"{base}.{node.attr}" if base else None
    return None


def _assigned_keys(targets: Iterable[ast.AST]) -> list[str]:
    keys: list[str] = []
    for target in targets:
        k = _target_key(target)
        if k:
            keys.append(k)
        elif isinstance(target, (ast.Tuple, ast.List)):
            keys.extend(_assigned_keys(target.elts))
    return keys


def _chain_root_key(expr: ast.AST) -> str | None:
    """Walk down chained attribute calls `a.b().c()` to find root key `a` or `self.a`."""
    cur = expr
    while isinstance(cur, ast.Call) and isinstance(cur.func, ast.Attribute):
        cur = cur.func.value
    return _target_key(cur)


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


def _is_raw_string_token(raw: str) -> bool:
    prefix = re.match(r"^[rRuUbBfF]*", raw)
    return bool(prefix and "r" in prefix.group(0).lower())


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
        return _target_key(arg.args[0])
    return None


def _collect_bound_names_in_block(stmts: Iterable[ast.stmt]) -> set[str]:
    """Collect names bound directly inside a lexical scope without descending into child scopes."""
    bound: set[str] = set()

    def _visit(node: ast.AST) -> None:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            bound.add(node.name)
            return
        if isinstance(node, ast.Lambda):
            return
        if isinstance(node, (ast.ListComp, ast.SetComp, ast.DictComp, ast.GeneratorExp)):
            return
        if isinstance(node, ast.Import):
            for alias in node.names:
                bound.add(alias.asname or alias.name.split(".")[0])
            return
        if isinstance(node, ast.ImportFrom):
            for alias in node.names:
                if alias.name != "*":
                    bound.add(alias.asname or alias.name)
            return
        if isinstance(node, ast.Name) and isinstance(node.ctx, ast.Store):
            bound.add(node.id)
        for child in ast.iter_child_nodes(node):
            _visit(child)

    for s in stmts:
        _visit(s)
    return bound


def _check_scoped_names(tree: ast.Module, add) -> None:
    """Scope-aware check for MGL-02 (CE-only names) and MGL-05 (CYAN).

    Follows Python lexical scoping (PEP 227): a class body scope is visible to
    statements directly inside the class body (and method decorators/defaults),
    but is NOT an enclosing scope for methods, lambdas, or comprehensions inside it.
    """

    def _walk(
        node: ast.AST,
        enclosing_scopes: list[set[str]],
        class_scope: set[str] | None = None,
    ) -> None:
        def _is_bound(name: str) -> bool:
            if class_scope is not None and name in class_scope:
                return True
            return any(name in sc for sc in enclosing_scopes)

        if isinstance(node, ast.Module):
            mod_scope = _collect_bound_names_in_block(node.body)
            for stmt in node.body:
                _walk(stmt, [mod_scope], None)
            return

        if isinstance(node, ast.ClassDef):
            for dec in node.decorator_list:
                _walk(dec, enclosing_scopes, class_scope)
            for base in node.bases:
                _walk(base, enclosing_scopes, class_scope)
            for kw in node.keywords:
                _walk(kw.value, enclosing_scopes, class_scope)
            cls_scope = _collect_bound_names_in_block(node.body)
            for stmt in node.body:
                _walk(stmt, enclosing_scopes, cls_scope)
            return

        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            # Decorators and default values evaluate in the surrounding (possibly class) scope
            for dec in node.decorator_list:
                _walk(dec, enclosing_scopes, class_scope)
            for d in node.args.defaults + [x for x in node.args.kw_defaults if x is not None]:
                _walk(d, enclosing_scopes, class_scope)
            fn_scope = _collect_bound_names_in_block(node.body)
            for arg in (
                node.args.posonlyargs
                + node.args.args
                + node.args.kwonlyargs
                + ([node.args.vararg] if node.args.vararg else [])
                + ([node.args.kwarg] if node.args.kwarg else [])
            ):
                fn_scope.add(arg.arg)
            # Function body drops class_scope (Python class scopes do not enclose methods)
            for stmt in node.body:
                _walk(stmt, enclosing_scopes + [fn_scope], None)
            return

        if isinstance(node, ast.Lambda):
            for d in node.args.defaults + [x for x in node.args.kw_defaults if x is not None]:
                _walk(d, enclosing_scopes, class_scope)
            lam_scope = {
                a.arg
                for a in (
                    node.args.posonlyargs
                    + node.args.args
                    + node.args.kwonlyargs
                    + ([node.args.vararg] if node.args.vararg else [])
                    + ([node.args.kwarg] if node.args.kwarg else [])
                )
            }
            _walk(node.body, enclosing_scopes + [lam_scope], None)
            return

        if isinstance(node, (ast.ListComp, ast.SetComp, ast.DictComp, ast.GeneratorExp)):
            comp_scope: set[str] = set()
            for idx, gen in enumerate(node.generators):
                # First comprehension iterable evaluates in surrounding (possibly class) scope
                iter_cls = class_scope if idx == 0 else None
                _walk(gen.iter, enclosing_scopes + [comp_scope], iter_cls)
                for n in ast.walk(gen.target):
                    if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Store):
                        comp_scope.add(n.id)
                for cond in gen.ifs:
                    _walk(cond, enclosing_scopes + [comp_scope], None)
            if isinstance(node, ast.DictComp):
                _walk(node.key, enclosing_scopes + [comp_scope], None)
                _walk(node.value, enclosing_scopes + [comp_scope], None)
            else:
                _walk(node.elt, enclosing_scopes + [comp_scope], None)
            return

        if isinstance(node, ast.Name) and isinstance(node.ctx, ast.Load):
            if node.id in CE_ONLY_NAMES and not _is_bound(node.id):
                add(
                    node.lineno,
                    "MGL-02",
                    "ERROR",
                    f"ManimCE-only symbol '{node.id}' does not exist in ManimGL 1.7.2.",
                    CE_ONLY_NAMES[node.id],
                )
            elif node.id == "CYAN" and not _is_bound("CYAN"):
                add(
                    node.lineno,
                    "MGL-05",
                    "ERROR",
                    "Color constant 'CYAN' does not exist in manimlib.",
                    "Use TEAL, TEAL_C, or BLUE_B instead.",
                )
            return

        for child in ast.iter_child_nodes(node):
            _walk(child, enclosing_scopes, class_scope)

    _walk(tree, [], None)


def _is_non_raw_tex_arg(arg: ast.AST, str_tokens: dict[tuple[int, int], str], source: str) -> bool:
    if isinstance(arg, ast.Constant) and isinstance(arg.value, str):
        raw_tok = str_tokens.get((arg.lineno, arg.col_offset), "")
        if any(ch in CONTROL_ESCAPES for ch in arg.value):
            return True
        if raw_tok and not _is_raw_string_token(raw_tok) and "\\" in raw_tok:
            return True
    elif isinstance(arg, ast.JoinedStr):
        raw_tok = str_tokens.get((arg.lineno, arg.col_offset), "")
        is_raw = bool(raw_tok and _is_raw_string_token(raw_tok))
        for part in arg.values:
            if isinstance(part, ast.Constant) and isinstance(part.value, str):
                if any(ch in CONTROL_ESCAPES for ch in part.value):
                    return True
                if not is_raw:
                    seg = ast.get_source_segment(source, part) or ""
                    if "\\" in seg:
                        return True
    return False


def _surface_opacity_from_call(call: ast.Call) -> float | None:
    cname = _call_name(call)
    if cname in SURFACE_CREATORS or (
        cname == "get_graph"
        and any(isinstance(k, ast.keyword) and k.arg == "resolution" for k in call.keywords)
    ):
        for kw in call.keywords:
            if kw.arg in ("opacity", "fill_opacity"):
                return _numeric_value(kw.value)
        return 1.0
    return None


def _receiver_chain_calls(expr: ast.AST) -> list[ast.Call]:
    """Return Call nodes strictly along the fluent receiver chain `a().b().c()` without descending into args."""
    calls: list[ast.Call] = []
    cur: ast.AST = expr
    while isinstance(cur, ast.Call):
        calls.append(cur)
        if isinstance(cur.func, ast.Attribute):
            cur = cur.func.value
        else:
            break
    return calls


def _is_surface_expr(expr: ast.AST) -> tuple[bool, bool]:
    """Return (is_surface, is_translucent) strictly for an expression's own receiver chain."""
    is_surf = False
    translucent = False
    for sub in _receiver_chain_calls(expr):
        op = _surface_opacity_from_call(sub)
        if op is not None:
            is_surf = True
            if op < 1.0:
                translucent = True
        cname = _call_name(sub)
        if cname == "set_opacity" and sub.args:
            val = _numeric_value(sub.args[0])
            if val is not None and val < 1.0:
                translucent = True
        elif cname in ("set_color", "set_fill"):
            if len(sub.args) >= 2:
                val = _numeric_value(sub.args[1])
                if val is not None and val < 1.0:
                    translucent = True
            for kw in sub.keywords:
                if kw.arg == "opacity":
                    val = _numeric_value(kw.value)
                    if val is not None and val < 1.0:
                        translucent = True
    return is_surf, translucent


def _expr_has_always_redraw(expr: ast.AST, ar_keys: set[str]) -> bool:
    """Return True if expr evaluates to an always_redraw-backed mobject whose updaters remain active."""
    calls = _receiver_chain_calls(expr)
    if any(_call_name(c) in ("clear_updaters", "suspend_updating") for c in calls):
        return False
    if any(_call_name(c) == "always_redraw" for c in calls):
        return True
    rkey = _chain_root_key(expr)
    return rkey is not None and rkey in ar_keys


def _check_always_redraw_seq(stmts: list[ast.stmt], ar_keys: set[str], add) -> None:
    """Sequential statement walk for MGL-06 so rebindings and clear_updaters update tracking."""
    for stmt in stmts:
        if isinstance(stmt, ast.Assign):
            _check_anim_calls_in_expr(stmt.value, ar_keys, add)
            keys = _assigned_keys(stmt.targets)
            if _expr_has_always_redraw(stmt.value, ar_keys):
                ar_keys.update(keys)
            else:
                ar_keys.difference_update(keys)
        elif isinstance(stmt, ast.AnnAssign) and stmt.value is not None:
            _check_anim_calls_in_expr(stmt.value, ar_keys, add)
            k = _target_key(stmt.target)
            if k:
                if _expr_has_always_redraw(stmt.value, ar_keys):
                    ar_keys.add(k)
                else:
                    ar_keys.discard(k)
        elif isinstance(stmt, ast.Expr) and isinstance(stmt.value, ast.Call):
            _check_anim_calls_in_expr(stmt.value, ar_keys, add)
            calls = _receiver_chain_calls(stmt.value)
            if any(_call_name(c) in ("clear_updaters", "suspend_updating") for c in calls):
                rkey = _chain_root_key(stmt.value)
                if rkey:
                    ar_keys.discard(rkey)
        elif isinstance(stmt, ast.If):
            _check_anim_calls_in_expr(stmt.test, ar_keys, add)
            branch_a = set(ar_keys)
            branch_b = set(ar_keys)
            _check_always_redraw_seq(stmt.body, branch_a, add)
            _check_always_redraw_seq(stmt.orelse, branch_b, add)
            ar_keys.clear()
            ar_keys.update(branch_a | branch_b)
        elif isinstance(stmt, (ast.For, ast.AsyncFor, ast.While)):
            _check_always_redraw_seq(stmt.body, ar_keys, add)
            _check_always_redraw_seq(stmt.orelse, ar_keys, add)
        elif isinstance(stmt, (ast.With, ast.AsyncWith)):
            _check_always_redraw_seq(stmt.body, ar_keys, add)
        elif isinstance(stmt, ast.Try):
            _check_always_redraw_seq(stmt.body, ar_keys, add)
            for handler in stmt.handlers:
                _check_always_redraw_seq(handler.body, ar_keys, add)
            _check_always_redraw_seq(stmt.orelse, ar_keys, add)
            _check_always_redraw_seq(stmt.finalbody, ar_keys, add)
        else:
            _check_anim_calls_in_expr(stmt, ar_keys, add)


def _check_anim_calls_in_expr(node: ast.AST, ar_keys: set[str], add) -> None:
    for sub in ast.walk(node):
        if isinstance(sub, ast.Call) and _call_name(sub) in ENTRY_EXIT_ANIMS and sub.args:
            target = sub.args[0]
            if _expr_has_always_redraw(target, ar_keys):
                has_suspend = any(
                    kw.arg == "suspend_mobject_updating"
                    and isinstance(kw.value, ast.Constant)
                    and kw.value.value is True
                    for kw in sub.keywords
                )
                if not has_suspend:
                    add(
                        sub.lineno,
                        "MGL-06",
                        "ERROR",
                        f"Animating always_redraw mobject with {_call_name(sub)}() without suspend_mobject_updating=True.",
                        f"Pass {_call_name(sub)}(mob, suspend_mobject_updating=True).",
                    )


def lint_source(source: str, filename: str = "<string>") -> list[Finding]:
    findings: list[Finding] = []
    noqa, str_tokens = _scan_tokens(source)
    source_lines = source.splitlines()

    def add(line: int, rule: str, severity: str, message: str, fix: str) -> None:
        if rule != "MGL-00" and rule in noqa.get(line, set()):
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

    # Collect subclasses of AnimatedStreamLines that safely accept **kwargs in update()
    safe_stream_subclasses: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.ClassDef):
            bases = [_target_key(b) for b in node.bases]
            if "AnimatedStreamLines" in bases:
                for item in node.body:
                    if isinstance(item, ast.FunctionDef) and item.name == "update":
                        if item.args.kwarg is not None or any(a.arg == "frame_rate" for a in item.args.args + item.args.kwonlyargs):
                            safe_stream_subclasses.add(node.name)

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

    # Scope-aware MGL-02 (CE-only names) & MGL-05 (CYAN)
    _check_scoped_names(tree, add)

    # Module-wide checks (MGL-02 methods, MGL-03, MGL-04, MGL-07, MGL-08 camera.frame, MGL-11, MGL-14b)
    for node in ast.walk(tree):
        if isinstance(node, ast.Attribute):
            if node.attr in CE_ONLY_METHODS:
                add(
                    node.lineno,
                    "MGL-02",
                    "ERROR",
                    f"ManimCE-only method '.{node.attr}()' is unsupported in ManimGL 1.7.2.",
                    CE_ONLY_METHODS[node.attr],
                )
            elif (
                node.attr == "frame"
                and isinstance(node.value, ast.Attribute)
                and node.value.attr == "camera"
            ):
                add(
                    node.lineno,
                    "MGL-08",
                    "WARN",
                    "Prefer 'self.frame' over 'self.camera.frame' (2024-2026 InteractiveScene convention).",
                    "Replace 'self.camera.frame' with 'self.frame'.",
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

        # MGL-07: Non-raw LaTeX strings (including f-strings) with backslash escapes
        if isinstance(node, ast.Call) and _call_name(node) in TEX_CREATORS:
            for arg in node.args:
                if _is_non_raw_tex_arg(arg, str_tokens, source):
                    add(
                        arg.lineno,
                        "MGL-07",
                        "ERROR",
                        "LaTeX string without raw prefix (r'...' / R'...') risks broken backslash escapes (\\frac, \\theta, \\alpha).",
                        "Prefix every TeX string literal (including f-strings) with R'...' / r'...' / Rf'...'.",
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

        # MGL-14b: Bare AnimatedStreamLines instantiation (incompatible with Scene.update_mobjects frame_rate kwarg in 1.7.2)
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "AnimatedStreamLines":
            if "AnimatedStreamLines" not in safe_stream_subclasses:
                add(
                    node.lineno,
                    "MGL-14",
                    "WARN",
                    "Bare AnimatedStreamLines raises TypeError on frame_rate in ManimGL 1.7.2 wgpu Scene.update_mobjects().",
                    "Subclass AnimatedStreamLines with 'def update(self, dt=0, **kwargs): super().update(dt)'.",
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
                "Inherit from InteractiveScene for 2024-2026 ManimGL conventions.",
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
                f"Scene '{cls.name}' references {len(color_families)} chromatic color families ({', '.join(sorted(color_families))}); risks rainbow slop.",
                "Cap palette to <= 4 semantic color roles (1 primary, 1 highlight, <= 2 contrast) plus muted greys.",
            )

        # Collect setup-level self.* always_redraw keys without duplicating MGL-06 findings
        setup_ar_keys: set[str] = set()
        if setup is not None:
            _check_always_redraw_seq(setup.body, setup_ar_keys, lambda *_: None)

        for method in methods.values():
            init_ar = set(k for k in setup_ar_keys if k.startswith("self.")) if method is not setup else set()
            _lint_scene_method(method, cls, init_ar, add)

    return sorted(findings, key=lambda f: (f.line, 0 if f.severity == "ERROR" else 1, f.rule))


def _chain_has_method(node: ast.AST, attr_name: str, parent_map: dict[int, ast.AST]) -> bool:
    """Return True if attr_name() is called strictly on node's own receiver chain (down or up), never inside args."""
    if any(_call_name(c) == attr_name for c in _receiver_chain_calls(node)):
        return True
    cur: ast.AST = node
    while True:
        par = parent_map.get(id(cur))
        if isinstance(par, ast.Attribute) and par.value is cur:
            grand = parent_map.get(id(par))
            if isinstance(grand, ast.Call) and grand.func is par:
                if par.attr == attr_name:
                    return True
                cur = grand
                continue
        break
    return False


def _chain_assigned_root(node: ast.AST, parent_map: dict[int, ast.AST]) -> bool:
    """Return True if node's outermost attribute-call chain is the RHS of an assignment."""
    cur: ast.AST = node
    while True:
        par = parent_map.get(id(cur))
        if isinstance(par, ast.Attribute) and par.value is cur:
            grand = parent_map.get(id(par))
            if isinstance(grand, ast.Call) and grand.func is par:
                cur = grand
                continue
        break
    par = parent_map.get(id(cur))
    return isinstance(par, (ast.Assign, ast.AnnAssign)) and par.value is cur


def _extract_surface_mesh_target(call: ast.Call) -> tuple[str | None, bool, bool]:
    """Return (target_surface_key, inline_is_surface, inline_is_translucent) for SurfaceMesh(surf, ...)."""
    surf_arg: ast.AST | None = call.args[0] if call.args else None
    if surf_arg is None:
        for kw in call.keywords:
            if kw.arg == "uv_surface":
                surf_arg = kw.value
                break
    if surf_arg is None:
        return None, False, False
    tkey = _chain_root_key(surf_arg)
    is_surf, is_trans = _is_surface_expr(surf_arg)
    return tkey, is_surf, is_trans


def _lint_scene_method(
    method: ast.FunctionDef | ast.AsyncFunctionDef,
    cls: ast.ClassDef,
    init_ar_keys: set[str],
    add,
) -> None:
    # MGL-06: Sequential always_redraw check
    _check_always_redraw_seq(method.body, set(init_ar_keys), add)

    # Precompute parent pointers for upward fluent-chain checks (MGL-10, MGL-12, MGL-13)
    parent_map: dict[int, ast.AST] = {}
    for p in ast.walk(method):
        for ch in ast.iter_child_nodes(p):
            parent_map[id(ch)] = p

    # Track variable assignments & group memberships for MGL-10, MGL-12, MGL-13, MGL-15a
    assigned_tex_calls: set[int] = set()
    bare_tex_vars: dict[str, int] = {}
    all_tex_keys: set[str] = set()
    keys_with_backstroke: set[str] = set()
    group_members: dict[str, set[str]] = {}

    # Surface & SurfaceMesh per-object tracking (MGL-12)
    surface_keys: dict[str, int] = {}
    translucent_surfaces: dict[str, int] = {}
    mesh_keys: dict[str, int] = {}
    mesh_targets: dict[str, tuple[str | None, bool, bool]] = {}
    assigned_mesh_calls: set[int] = set()
    inline_meshes: list[tuple[int, bool, str | None, bool, bool]] = []  # (lineno, has_nd, tkey, inline_is_surf, inline_trans)
    keys_with_no_depth: set[str] = set()

    # HUD per-object tracking (MGL-13)
    hud_keys: dict[str, int] = {}
    inline_unpinned_hud_lines: list[int] = []
    keys_pinned_in_frame: set[str] = set()

    for node in ast.walk(method):
        if isinstance(node, ast.Assign):
            keys = _assigned_keys(node.targets)
            val = node.value
            val_chain = _receiver_chain_calls(val)
            val_chain_names = {_call_name(c) for c in val_chain}

            # Track VGroup/Group membership
            if "VGroup" in val_chain_names or "Group" in val_chain_names:
                members: set[str] = set()
                for c in val_chain:
                    if _call_name(c) in ("VGroup", "Group"):
                        for a in c.args:
                            mk = _target_key(a)
                            if mk:
                                members.add(mk)
                for k in keys:
                    group_members[k] = members
                if "set_backstroke" in val_chain_names:
                    keys_with_backstroke.update(members)
                if "deactivate_depth_test" in val_chain_names:
                    keys_with_no_depth.update(members)
                if "fix_in_frame" in val_chain_names:
                    keys_pinned_in_frame.update(members)

            # Track Tex / TexText / styled_tex assignments
            tex_chain_calls = [c for c in val_chain if _call_name(c) in ("Tex", "TexText")]
            if tex_chain_calls:
                for tc in tex_chain_calls:
                    assigned_tex_calls.add(id(tc))
                all_tex_keys.update(keys)
                if "set_backstroke" in val_chain_names:
                    keys_with_backstroke.update(keys)
                else:
                    for k in keys:
                        bare_tex_vars[k] = node.lineno
            elif "styled_tex" in val_chain_names:
                all_tex_keys.update(keys)

            # Track 3D surfaces & meshes (strictly on the assigned expression's own receiver chain)
            is_surf, is_trans = _is_surface_expr(val)
            if is_surf:
                for k in keys:
                    surface_keys[k] = node.lineno
                    if is_trans:
                        translucent_surfaces[k] = node.lineno
                if "deactivate_depth_test" in val_chain_names:
                    keys_with_no_depth.update(keys)

            mesh_chain_calls = [c for c in val_chain if _call_name(c) == "SurfaceMesh"]
            if mesh_chain_calls:
                for mc in mesh_chain_calls:
                    assigned_mesh_calls.add(id(mc))
                target_info = _extract_surface_mesh_target(mesh_chain_calls[0])
                for k in keys:
                    mesh_keys[k] = node.lineno
                    mesh_targets[k] = target_info
                if "deactivate_depth_test" in val_chain_names:
                    keys_with_no_depth.update(keys)

            # Track HUD anchoring (.to_edge / .to_corner) on assigned vars
            if ("to_edge" in val_chain_names or "to_corner" in val_chain_names) and "make_header" not in val_chain_names:
                if "fix_in_frame" in val_chain_names:
                    keys_pinned_in_frame.update(keys)
                else:
                    for k in keys:
                        hud_keys[k] = node.lineno
            elif "fix_in_frame" in val_chain_names or "make_header" in val_chain_names:
                keys_pinned_in_frame.update(keys)

        # Standalone method calls on variables/groups (e.g., eq.set_backstroke(...), surf.set_color(..., 0.4), surf.deactivate_depth_test(), title.to_edge(UP))
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute):
            attr = node.func.attr
            root = _chain_root_key(node.func.value)
            if attr == "set_backstroke" and root:
                keys_with_backstroke.add(root)
                keys_with_backstroke.update(group_members.get(root, set()))
            elif attr == "deactivate_depth_test" and root:
                keys_with_no_depth.add(root)
                keys_with_no_depth.update(group_members.get(root, set()))
            elif attr == "fix_in_frame" and root:
                keys_pinned_in_frame.add(root)
                keys_pinned_in_frame.update(group_members.get(root, set()))
            elif attr in ("to_edge", "to_corner"):
                has_pin_in_chain = _chain_has_method(node, "fix_in_frame", parent_map)
                has_make_header = _chain_has_method(node, "make_header", parent_map)
                if root:
                    if not has_pin_in_chain:
                        hud_keys.setdefault(root, node.lineno)
                elif not has_pin_in_chain and not has_make_header and not _chain_assigned_root(node, parent_map):
                    inline_unpinned_hud_lines.append(node.lineno)
            elif root and root in surface_keys:
                if attr == "set_opacity" and node.args:
                    val = _numeric_value(node.args[0])
                    if val is not None and val < 1.0:
                        translucent_surfaces[root] = surface_keys[root]
                elif attr in ("set_color", "set_fill"):
                    if len(node.args) >= 2:
                        val = _numeric_value(node.args[1])
                        if val is not None and val < 1.0:
                            translucent_surfaces[root] = surface_keys[root]
                    for kw in node.keywords:
                        if kw.arg == "opacity":
                            val = _numeric_value(kw.value)
                            if val is not None and val < 1.0:
                                translucent_surfaces[root] = surface_keys[root]

    # Catch inline unassigned Tex/TexText calls (e.g., self.add(Tex(R"x"))) without chained set_backstroke
    for node in ast.walk(method):
        if isinstance(node, ast.Call) and _call_name(node) in ("Tex", "TexText") and id(node) not in assigned_tex_calls:
            if not _chain_has_method(node, "set_backstroke", parent_map):
                add(
                    node.lineno,
                    "MGL-10",
                    "WARN",
                    "Inline TeX mobject has no .set_backstroke(...) call (may lose contrast over curves/grids).",
                    "Use styled_tex(...) from manim_cube_ext or chain .set_backstroke(backstroke_color(), 4).",
                )

    # MGL-10: Assigned Tex/TexText without backstroke
    for var, lineno in bare_tex_vars.items():
        if var not in keys_with_backstroke:
            add(
                lineno,
                "MGL-10",
                "WARN",
                f"TeX mobject '{var}' has no .set_backstroke(...) call (may lose contrast over curves/grids).",
                "Use styled_tex(...) from manim_cube_ext or chain .set_backstroke(backstroke_color(), 4).",
            )

    # Catch inline unassigned SurfaceMesh(...)
    for node in ast.walk(method):
        if isinstance(node, ast.Call) and _call_name(node) == "SurfaceMesh" and id(node) not in assigned_mesh_calls:
            has_nd = _chain_has_method(node, "deactivate_depth_test", parent_map)
            tkey, inline_is_surf, inline_trans = _extract_surface_mesh_target(node)
            inline_meshes.append((node.lineno, has_nd, tkey, inline_is_surf, inline_trans))

    # MGL-12: Per-surface-pair translucent 3D surface + SurfaceMesh depth-test check
    known_opaque_surfaces = set(surface_keys) - set(translucent_surfaces)
    surfaces_paired_with_mesh: set[str] = set()
    has_untargeted_mesh = False
    for m_key, (tkey, inline_is_surf, inline_trans) in mesh_targets.items():
        if tkey is not None:
            surfaces_paired_with_mesh.add(tkey)
        elif not inline_is_surf:
            has_untargeted_mesh = True
    for _, _, tkey, inline_is_surf, inline_trans in inline_meshes:
        if tkey is not None:
            surfaces_paired_with_mesh.add(tkey)
        elif not inline_is_surf:
            has_untargeted_mesh = True

    for s_key, s_line in translucent_surfaces.items():
        if (s_key in surfaces_paired_with_mesh or has_untargeted_mesh) and s_key not in keys_with_no_depth:
            add(
                s_line,
                "MGL-12",
                "WARN",
                f"Translucent 3D surface '{s_key}' paired with SurfaceMesh is missing .deactivate_depth_test() (wgpu depth-hole risk).",
                f"Call {s_key}.deactivate_depth_test() and mesh.deactivate_depth_test().",
            )

    def _mesh_targets_translucent(tkey: str | None, inline_is_surf: bool, inline_trans: bool) -> bool:
        if inline_is_surf:
            return inline_trans
        if tkey is not None:
            if tkey in known_opaque_surfaces:
                return False
            return tkey in translucent_surfaces
        return bool(translucent_surfaces)

    for m_key, m_line in mesh_keys.items():
        tkey, inline_is_surf, inline_trans = mesh_targets.get(m_key, (None, False, False))
        if _mesh_targets_translucent(tkey, inline_is_surf, inline_trans) and m_key not in keys_with_no_depth:
            add(
                m_line,
                "MGL-12",
                "WARN",
                f"SurfaceMesh '{m_key}' over a translucent 3D surface is missing .deactivate_depth_test() (wgpu z-fighting risk).",
                f"Call {m_key}.deactivate_depth_test() alongside the translucent surface.",
            )

    for m_line, has_nd, tkey, inline_is_surf, inline_trans in inline_meshes:
        if _mesh_targets_translucent(tkey, inline_is_surf, inline_trans) and not has_nd:
            add(
                m_line,
                "MGL-12",
                "WARN",
                "Inline SurfaceMesh over a translucent 3D surface is missing .deactivate_depth_test().",
                "Chain .deactivate_depth_test() on both the translucent surface and SurfaceMesh.",
            )

    # MGL-13: Per-object unpinned HUD check in 3D reorient scenes
    if _contains_call(method, "reorient"):
        for h_key, h_line in hud_keys.items():
            if h_key not in keys_pinned_in_frame:
                add(
                    h_line,
                    "MGL-13",
                    "WARN",
                    f"Screen-anchored HUD '{h_key}' (.to_edge/.to_corner) in a 3D reorient scene is missing .fix_in_frame().",
                    f"Pin '{h_key}' with .fix_in_frame().set_z_index(10) (or use make_header).",
                )
        for h_line in inline_unpinned_hud_lines:
            add(
                h_line,
                "MGL-13",
                "WARN",
                "Inline screen-anchored HUD (.to_edge/.to_corner) in a 3D reorient scene is missing .fix_in_frame().",
                "Chain .fix_in_frame().set_z_index(10) on the HUD mobject.",
            )

    # Checks scoped specifically to construct()
    if method.name != "construct":
        return

    # MGL-14a: Missing breathing waits + MGL-15a: Blunt FadeOut+FadeIn on TeX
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

            fo_target = _single_anim_target(play_call, "FadeOut")
            fi_target = _single_anim_target(play_call, "FadeIn")
            if prev_fadeout_tex and fi_target and fi_target in all_tex_keys:
                add(
                    stmt.lineno,
                    "MGL-15",
                    "WARN",
                    f"Blunt FadeOut({prev_fadeout_tex[0]}) followed immediately by FadeIn({fi_target}) on TeX mobjects.",
                    "Morph formulas with TransformMatchingTex, TransformFromCopy, or FadeTransform.",
                )
            prev_fadeout_tex = (fo_target, stmt.lineno) if (fo_target and fo_target in all_tex_keys) else None
        elif _is_self_wait(stmt):
            wait_count += 1
            consecutive_plays = 0
            prev_fadeout_tex = None
        else:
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
            if (
                cname == "add"
                and isinstance(node.func, ast.Attribute)
                and isinstance(node.func.value, ast.Name)
                and node.func.value.id == "self"
            ):
                added_count += len(node.args)
            elif cname in ("FadeIn", "ShowCreation", "Write", "GrowFromCenter"):
                added_count += 1
    has_fate = any(
        _contains_call(method, fn)
        for fn in (
            "set_opacity",
            "fade",
            "FadeOut",
            "Uncreate",
            "remove",
            "remove_all_except",
            "clear",
            "TransformMatchingTex",
            "ReplacementTransform",
            "FadeTransform",
        )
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
