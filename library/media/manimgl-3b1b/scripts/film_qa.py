"""Decoded delivery checks for dark-stage explainers with one white label."""
from fractions import Fraction
import json
from pathlib import Path
import subprocess

import numpy as np
from PIL import Image

from beat_sheet import FPS, chapters, require, verify_srt

RATE = 48000
SAMPLES = RATE // FPS
LOUDNESS = 'loudnorm=I=-16:LRA=7:TP=-2:print_format=json'


def ffmpeg(*args):
    return subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-xerror', *args],
                          stdout=subprocess.PIPE, check=True).stdout


def loudness(path):
    cmd = ['ffmpeg', '-nostdin', '-hide_banner', '-xerror', '-i', path, '-map', '0:a:0',
           '-af', LOUDNESS, '-f', 'null', '-']
    log = subprocess.run(cmd, stderr=subprocess.PIPE, check=True, text=True).stderr
    data = json.loads(log[log.rindex('{'):])
    return float(data['input_i']), float(data['input_tp'])


def probe(path):
    return json.loads(subprocess.check_output(['ffprobe', '-v', 'error', '-show_streams',
                                              '-show_chapters', '-of', 'json', path]))


def stream(info, kind):
    matches = [s for s in info['streams'] if s['codec_type'] == kind]
    require(len(matches) == 1, f'expected one {kind} stream')
    return matches[0]


def video_size(info, frames):
    v = stream(info, 'video')
    require(int(v['nb_frames']) == frames and Fraction(v['avg_frame_rate']) == FPS and
            Fraction(v['r_frame_rate']) == FPS and float(v['start_time']) == 0 and
            abs(float(v['duration']) * FPS - frames) < 0.01, 'video frame budget or rate mismatch')
    return v['width'], v['height']


def check_audio(beats, pcm):
    """Per-video-frame RMS; tolerate one frame of AAC tail and short natural breaths."""
    n = beats[-1].end
    require(0 <= len(pcm) - n * SAMPLES < SAMPLES, 'audio length drift')
    samples = pcm[:n*SAMPLES].reshape(n, SAMPLES).astype(float)
    active = np.sqrt(np.mean(samples**2, axis=1)) > 32768 * 10**(-45/20)
    speech = np.flatnonzero(active)
    require(np.diff(np.r_[-1, speech, n]).max() <= 46, 'audio dead air > 1.5 s')
    allowed = np.zeros(n, dtype=bool)
    for beat in beats:
        start, end = beat.cue
        allowed[max(0, start-1):end+1] = True
        voice = np.flatnonzero(active[start:end])
        require(len(voice) >= 0.35 * (end-start) and voice[0] <= 12 and
                end-start-1-voice[-1] <= 12, f'{beat.scene}: silent or misaligned VO')
    require(not np.any(active & ~allowed), 'speech outside cue')
    return int(np.diff(np.r_[-1, speech, n]).max() - 1)


def bounds(mask):
    y, x = np.nonzero(mask)
    return int(x.min()), int(y.min()), int(x.max())+1, int(y.max())+1


def layout(rgb):
    """Segment rendered pixels, not storyboard predictions. Boxes are half-open."""
    h, w, _ = rgb.shape
    hi, lo = rgb.max(axis=2), rgb.min(axis=2)
    ink = hi >= 80
    require(ink.any(), 'blank frame')
    x, y, right, bottom = bounds(ink)
    require(x and y and right < w and bottom < h, 'edge clipping')
    require(min(x/w, y/h, 1-right/w, 1-bottom/h) >= 0.04, 'unsafe margin')
    label = (lo >= 180) & (hi - lo < 35)
    art = (hi - lo >= 55) & (hi >= 100)
    require(art.sum() >= w*h*0.005, 'missing colored artwork')
    require(label.sum() >= w*h*0.0002, 'missing or faint label')
    a, b, c, d = bounds(label)
    require(d-b >= h*0.03, 'label too small')
    left, top, r, bot = bounds(art)
    require(max(a-r, left-c, b-bot, top-d) >= h*0.015, 'label/art collision')
    return {'label': [a, b, c, d], 'art': [left, top, r, bot], 'color_pixels': int(art.sum())}


def contact(beats, path, size, sheet):
    """Measure each tile before downsampling; decode one beat at a time."""
    w, h = size
    report = []
    canvas = Image.new('RGB', (3*480, len(beats)*round(h*480/w)))
    for row, beat in enumerate(beats):
        indices = (beat.start, (beat.start + beat.settle)//2, (beat.settle + beat.end)//2)
        select = '+'.join(f'eq(n\\,{i-beat.start})' for i in indices)
        # Seek just before the first frame (ffmpeg rounds -ss to microseconds).
        seek = max(0, beat.start/FPS - 0.001)
        data = ffmpeg('-ss', str(seek), '-i', path, '-vf', 'select='+select, '-fps_mode', 'passthrough',
                      '-frames:v', '3', '-pix_fmt', 'rgb24', '-f', 'rawvideo', '-')
        frames = np.frombuffer(data, np.uint8).reshape(3, h, w, 3)
        for col, image in enumerate(frames):
            try:
                boxes = layout(image)
            except ValueError as exc:
                raise ValueError(f'{beat.scene} frame {indices[col]}: {exc}') from exc
            tile = Image.fromarray(image).resize((480, round(h*480/w)))
            canvas.paste(tile, (480*col, row*tile.height))
        delta = np.abs(frames[0].astype(float) - frames[-1]).mean()
        require(delta > 0.25, f'{beat.scene}: frozen action')
        report.append({'frame': indices[-1], **boxes})
    canvas.save(sheet)
    return report


def audit(beats, path: Path, sheet: Path):
    info = probe(path)
    size = video_size(info, beats[-1].end)
    a = stream(info, 'audio')
    require(int(a['sample_rate']) == RATE and a['channels'] == 1 and
            float(a['start_time']) == 0 and abs(float(a['duration']) * FPS - beats[-1].end) < 1,
            'audio format or stream drift')
    for actual, (title, start, end) in zip(info['chapters'], chapters(beats), strict=True):
        require(actual['tags']['title'] == title and
                abs(float(actual['start_time']) - start/FPS) <= 0.001 and
                abs(float(actual['end_time']) - end/FPS) <= 0.001, 'chapter drift')
    stream(info, 'subtitle')
    verify_srt(beats, ffmpeg('-i', path, '-map', '0:s:0', '-f', 'srt', '-').decode())
    integrated, peak = loudness(path)
    require(abs(integrated + 16) <= 1 and peak <= -1, f'LUFS/true peak: {integrated}, {peak}')
    pcm = ffmpeg('-i', path, '-map', '0:a:0', '-f', 's16le', '-')
    gap = check_audio(beats, np.frombuffer(pcm, '<i2'))
    return {'size': size, 'frames': beats[-1].end, 'lufs': integrated, 'dBTP': peak,
            'max_silence_frames': gap, 'settled': contact(beats, path, size, sheet)}
