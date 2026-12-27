"""Conform trusted local Manim takes, a timed WAV and SRT to a new delivery folder."""
import argparse
import json
from pathlib import Path
import sys
import tempfile
import wave

if __name__ == '__main__':
    sys.dont_write_bytecode = True

from beat_sheet import FPS, chapters, load, require, verify_srt
from film_qa import LOUDNESS, RATE, SAMPLES, audit, ffmpeg, probe, video_size


def stitch(beats, takes, voice, srt, output):
    verify_srt(beats, srt.read_text(encoding='utf-8-sig'))
    with wave.open(str(voice), 'rb') as wav:
        require((wav.getnchannels(), wav.getframerate(), wav.getsampwidth(), wav.getnframes()) ==
                (1, RATE, 2, beats[-1].end * SAMPLES), 'expected exact 48 kHz mono s16 WAV')
    meta = [';FFMETADATA1']
    args = []
    sizes = set()
    for name, (title, start, end) in zip(dict.fromkeys(b.scene for b in beats), chapters(beats), strict=True):
        path = takes / (name + '.mp4')
        sizes.add(video_size(probe(path), end-start))
        args.extend(['-i', path])
        meta.extend(['[CHAPTER]', f'TIMEBASE=1/{FPS}', f'START={start}', f'END={end}', f'title={title}'])
    require(len(sizes) == 1, 'mixed take dimensions')
    n = len(args) // 2
    concat = ''.join(f'[{i}:v:0]' for i in range(n)) + f'concat=n={n}:v=1:a=0[v]'
    require(not output.exists(), 'use a fresh output directory')
    with tempfile.TemporaryDirectory(dir=output.parent) as temp:
        stage = Path(temp)
        metadata = stage / 'chapters.ffmeta'
        metadata.write_text('\n'.join(meta) + '\n', encoding='utf-8')
        movie = stage / 'film.mp4'
        ffmpeg(*args, '-i', voice, '-f', 'srt', '-i', srt, '-f', 'ffmetadata', '-i', metadata,
               '-filter_complex', concat, '-map', '[v]', '-map', f'{n}:a:0', '-map', f'{n+1}:s:0',
               '-map_chapters', str(n+2), '-c:v', 'libx264', '-crf', '16', '-pix_fmt', 'yuv420p',
               '-af', LOUDNESS, '-ar', str(RATE), '-c:a', 'aac', '-b:a', '160k', '-c:s', 'mov_text',
               '-movflags', '+faststart', movie)
        report = audit(beats, movie, stage / 'contact.png')
        (stage / 'qa.json').write_text(json.dumps(report, indent=2) + '\n')
        stage.rename(output)
    return report


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ('sheet', 'source', 'takes', 'voice', 'srt', 'output'):
        parser.add_argument(key, type=Path)
    args = parser.parse_args()
    plan = load(args.sheet, args.source)
    print(json.dumps(stitch(plan, args.takes, args.voice, args.srt, args.output), indent=2))
