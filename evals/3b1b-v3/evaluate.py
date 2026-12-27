"""Live acceptance: render (or reuse explicit takes), speak, conform, decode, mutate."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import wave

import numpy as np

from geometry import BASE, LEAN, BODY, SLIDE, WEDGE

HERE = Path(__file__).resolve().parent
SCRIPTS = HERE.parents[1] / 'library/media/manimgl-3b1b/scripts'
sys.path.insert(0, str(SCRIPTS))
from beat_sheet import load, require, subtitles
from film_pipeline import stitch
from film_qa import RATE, SAMPLES, check_audio, ffmpeg, layout


def speak(beats, path):
    track = bytearray(beats[-1].end * SAMPLES * 2)
    for b in beats:
        # Use a file, never interpolate narration into a filter expression.
        with tempfile.TemporaryDirectory() as scratch:
            text = Path(scratch) / 'cue.txt'
            text.write_text(b.raw['vo'], encoding='utf-8')
            audio = ffmpeg('-f', 'lavfi', '-i', f'flite=voice=slt:textfile={text}',
                           '-ar', str(RATE), '-ac', '1', '-f', 's16le', '-')
        start, end = [x*SAMPLES*2 for x in b.cue]
        require(0 <= end-start-len(audio) < SAMPLES*2, f'{b.scene}: re-time narration')
        track[start:start+len(audio)] = audio
    with wave.open(str(path), 'wb') as out:
        out.setparams((1, 2, RATE, 0, 'NONE', 'NONE'))
        out.writeframes(track)
    return np.frombuffer(track, '<i2')


def area(points):
    return sum(x*v - y*u for (x, y), (u, v) in zip(points, points[1:] + points[:1])) / 2


def verify_math(beats, report):
    # Oracle A: directed shoelace on the scene's inputs and an exact seam match.
    moved = [(x+SLIDE, y) for x, y in WEDGE]
    require(area(BASE) == area(LEAN) == 18 and area(WEDGE) == 3, 'wrong source geometry')
    require(WEDGE[1:] == [BODY[0], BODY[-1]] and [moved[0], moved[-1]] == BODY[1:3], 'bad seam')
    claims = {'shear': area(LEAN), 'partition': area(BODY)+area(WEDGE),
              'translate': area(BODY)+area(moved), 'grid': 6*3}
    require([b.raw['claim'] for b in beats] == list(claims), 'claim binding')
    # Oracle B: foreground pixel count from final H.264, calibrated by frame height.
    # Thin strokes and the black grid change coverage slightly; never rescale to fit.
    scale = report['size'][1] / 8
    areas = []
    for beat, view in zip(beats, report['settled'], strict=True):
        target = beat.raw['expected']
        require(claims[beat.raw['claim']] == target == 18, 'false assertion')
        raster = view['color_pixels'] / scale**2
        require(abs(raster - 18) < 0.85, f'wrong raster area {raster}')
        areas.append(round(raster, 3))
    return areas


def rejects(fn, reason):
    try:
        fn()
    except ValueError as e:
        require(reason in str(e), f'wrong rejection: {e}')
        return
    raise AssertionError(f'missed {reason}')


def decoded(movie, report, view):
    w, h = report['size']
    raw = ffmpeg('-i', movie, '-vf', f"select=eq(n\\,{view['frame']})", '-frames:v', '1',
                 '-pix_fmt', 'rgb24', '-f', 'rawvideo', '-')
    return np.frombuffer(raw, np.uint8).reshape(h, w, 3)


def verify_grid(frame, view):
    # Count internal rulings, not just the total amount of colored ink.
    x, y, r, bottom = view['art']
    dark = frame[y+3:bottom-3, x+3:r-3].max(axis=2) < 65
    unit = frame.shape[0] / 8
    for axis, cells in enumerate((6, 3)):
        stripes = np.flatnonzero(dark.mean(axis=axis) > 0.8)
        starts = stripes[np.r_[True, np.diff(stripes) > 1]] if stripes.size else []
        require(len(starts) == cells-1 and np.allclose(starts, np.arange(1, cells)*unit, atol=4),
                'wrong rendered grid')


def mutations(beats, report, pcm, movie):
    # Inject real pixel defects into the first decoded hold; never trust exit code alone.
    first = report['settled'][0]
    frame = decoded(movie, report, first)
    x, y, r, bottom = first['label']
    for inset, reason in [(0, 'clipping'), (5, 'margin')]:
        defect = frame.copy()
        defect[inset:inset+20, 100:200] = 255
        rejects(lambda: layout(defect), reason)
    defect = frame.copy()
    defect[y:bottom, x:r] = 0
    rejects(lambda: layout(defect), 'faint')
    defect[y:y+5, x:r] = 255
    rejects(lambda: layout(defect), 'small')
    defect = frame.copy()
    defect[y:bottom, x-20:x-5] = [5, 155, 215]
    rejects(lambda: layout(defect), 'collision')
    rejects(lambda: check_audio(beats, np.zeros_like(pcm)), 'dead air')
    rejects(lambda: check_audio(beats, np.roll(pcm, SAMPLES*15)), 'VO')
    fake = dict(report, settled=[dict(first, color_pixels=500)] + report['settled'][1:])
    rejects(lambda: verify_math(beats, fake), 'raster')
    rejects(lambda: verify_grid(frame, first), 'grid')


def evaluate(work, takes):
    work.mkdir(parents=True, exist_ok=False)
    film = HERE / 'film.py'
    beats = load(HERE / 'roof.json', film)
    subprocess.run([sys.executable, '-B', SCRIPTS / 'lint_manimgl_scene.py', film, '--strict'], check=True)
    if takes is None:
        require(os.uname().nodename == 'cloud-worker', 'render only on cloud-worker')
        cube = Path.home() / 'manim-cube'
        project = tempfile.mkdtemp(prefix='eval-3b1b-v3-', dir=cube / 'out')
        takes = Path(project)
        for name in dict.fromkeys(b.scene for b in beats):
            subprocess.run([cube / 'bin/render-and-sync.sh', takes.name, film, name,
                            '--med', '--theme', '3b1b', '--no-sync', '--json'], check=True,
                           env=dict(os.environ, PYTHONDONTWRITEBYTECODE='1'))
    voice, srt, out = work / 'voice.wav', work / 'voice.srt', work / 'master'
    pcm = speak(beats, voice)
    srt.write_text(subtitles(beats), encoding='utf-8')
    report = stitch(beats, takes, voice, srt, out)
    print(json.dumps(report, indent=2))
    print('Area oracles: exact 18; measured:', verify_math(beats, report))
    last = report['settled'][-1]
    verify_grid(decoded(out / 'film.mp4', report, last), last)
    mutations(beats, report, pcm, out / 'film.mp4')
    print('PASS: 9/9 AV and math mutations rejected')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('work', type=Path, help='new output directory')
    parser.add_argument('--takes', type=Path, help='explicitly reuse pre-rendered Manim takes')
    args = parser.parse_args()
    evaluate(args.work, args.takes)
