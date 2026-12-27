"""Compile production beats to one frame clock. No scene code is executed."""
import argparse
import ast
from dataclasses import dataclass
from fractions import Fraction
from itertools import groupby
import json
import math
from pathlib import Path
import re

FPS = 30


def require(ok, message):
    if not ok:
        raise ValueError(message)


def text(value):
    return isinstance(value, str) and value.strip() and value.isprintable()


def frames(value):
    return type(value) is int and value >= 0


@dataclass(frozen=True)
class Beat:
    scene: str
    chapter: str
    start: int
    raw: dict

    @property
    def settle(self):
        return self.start + self.raw['play']

    @property
    def end(self):
        return self.settle + self.raw['wait']

    @property
    def cue(self):
        return tuple(self.start + f for f in self.raw['cue'])


def schedule(sheet):
    require(type(sheet['version']) is int and sheet['version'] == 1 and
            sheet['fps'] == FPS and frames(sheet['fps']), 'expected schema 1, 30 fps')
    require(text(sheet['question']) and text(sheet['ending']), 'missing question or ending')
    scenes = sheet['scenes']
    require(isinstance(scenes, list) and len(scenes) >= 2, 'need multiple scenes')
    beats = []
    seen = set()
    for scene in scenes:
        name, title = scene['scene'], scene['chapter']
        require(re.fullmatch('[A-Za-z][A-Za-z0-9_]*', name) and name not in seen, 'invalid or duplicate scene')
        seen.add(name)
        require(text(title) and not set(title) & set('=;#\\'), f'{name}: unsafe chapter title')
        require(isinstance(scene['beats'], list) and scene['beats'], f'{name}: empty scene')
        for b in scene['beats']:
            require(all(text(b[k]) for k in ('before', 'after', 'metaphor', 'claim', 'vo')),
                    f'{name}: missing beat description')
            require(type(b['expected']) in (int, float) and math.isfinite(b['expected']), 'invalid claim')
            require(b['before'] != b['after'], f'{name}: stalled beat')
            require(isinstance(b['camera'], list) and len(b['camera']) == 2 and all(map(text, b['camera'])),
                    f'{name}: need camera in/out')
            if beats:
                prev = beats[-1].raw
                require((prev['after'], prev['camera'][1]) == (b['before'], b['camera'][0]),
                        f'{name}: broken state or camera match')
            beat = Beat(name, title, beats[-1].end if beats else 0, b)
            require(frames(b['play']) and b['play'] >= 2 and frames(b['wait']) and 15 <= b['wait'] <= 45,
                    f'{name}: need action and 0.5–1.5 s hold')
            a, z = b['cue']
            require(frames(a) and frames(z) and a < z <= b['play'] + b['wait'] and a < b['play'],
                    f'{name}: cue outside beat')
            require(len(b['vo'].split()) * 60 * FPS <= 220 * (z - a), f'{name}: rushed VO')
            prev_end = beats[-1].cue[1] if beats else 0
            require(beat.cue[0] - prev_end <= 45, f'{name}: dead air')
            beats.append(beat)
    acts = [b.raw['act'] for b in beats]
    require(acts[0] == 'hook' and acts[-1] == 'end' and acts.count('peak') == 1,
            'need hook, one peak, end')
    peak = acts.index('peak')
    require(all(a == 'construct' for a in acts[1:peak]) and
            all(a == 'resolve' for a in acts[peak+1:-1]), 'wrong act order')
    require(frames(sheet['frames']) and beats[-1].end == sheet['frames'], 'total budget drift')
    require(beats[-1].end - beats[-1].cue[1] <= 45, 'trailing dead air')
    return beats


def timing(call):
    where = f'line {call.lineno}: use explicit literal play(run_time=...) or wait(seconds)'
    if call.func.attr == 'play':
        values = [kw.value for kw in call.keywords if kw.arg == 'run_time']
        require(call.args and all(kw.arg for kw in call.keywords), where)
    else:
        values = call.args
        require(not call.keywords, where)
    require(len(values) == 1 and isinstance(values[0], ast.Constant) and
            type(values[0].value) in (int, float), where)
    return call.func.attr, Fraction(str(values[0].value)) * FPS


def verify_source(beats, source):
    tree = ast.parse(source)
    for name in dict.fromkeys(b.scene for b in beats):
        classes = [n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == name]
        require(len(classes) == 1, f'{name}: need one scene class')
        methods = [n for n in classes[0].body if isinstance(n, ast.FunctionDef) and n.name == 'construct']
        require(len(methods) == 1, f'{name}: need one construct')
        direct = {n.value for n in methods[0].body if isinstance(n, ast.Expr)}
        calls = []
        for node in ast.walk(classes[0]):
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and node.func.attr in ('play', 'wait'):
                require(node in direct and isinstance(node.func.value, ast.Name) and node.func.value.id == 'self',
                        f'{name}: indirect timing at line {node.lineno}')
                calls.append(node)
        actual = [timing(c) for c in sorted(calls, key=lambda c: (c.lineno, c.col_offset))]
        expected = [(op, b.raw[op]) for b in beats if b.scene == name for op in ('play', 'wait')]
        require(expected == actual, f'{name}: play/wait drift: expected {expected}, got {actual}')


def timestamp(frame):
    seconds, ms = divmod(round(frame * 1000 / FPS), 1000)
    return f'{seconds // 3600:02}:{seconds // 60 % 60:02}:{seconds % 60:02},{ms:03}'


def subtitles(beats):
    return ''.join(f"{i}\n{timestamp(b.cue[0])} --> {timestamp(b.cue[1])}\n{b.raw['vo']}\n\n"
                   for i, b in enumerate(beats, 1))


def verify_srt(beats, content):
    require(content.strip().replace('\r\n', '\n') == subtitles(beats).strip(), 'SRT text or timestamp drift')


def chapters(beats):
    for _, group in groupby(beats, key=lambda b: b.scene):
        scene = list(group)
        yield scene[0].chapter, scene[0].start, scene[-1].end


def load(sheet, source):
    beats = schedule(json.loads(sheet.read_text(encoding='utf-8')))
    verify_source(beats, source.read_text(encoding='utf-8'))
    return beats


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('sheet', type=Path)
    parser.add_argument('source', type=Path)
    parser.add_argument('--check-srt', type=Path)
    args = parser.parse_args()
    plan = load(args.sheet, args.source)
    if args.check_srt:
        verify_srt(plan, args.check_srt.read_text(encoding='utf-8-sig'))
    print(subtitles(plan), end='')
