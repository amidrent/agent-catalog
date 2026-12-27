"""Clock regressions: system pytest needs neither Manim nor image packages."""
import json
from pathlib import Path
import sys

import pytest

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / 'library/media/manimgl-3b1b/scripts'))
import beat_sheet as clock


@pytest.fixture
def sheet():
    return json.loads((HERE / 'roof.json').read_text())


def test_timeline(sheet):
    beats = clock.schedule(sheet)
    clock.verify_source(beats, (HERE / 'film.py').read_text())
    assert [b.cue for b in beats] == [(6, 99), (126, 193), (216, 315), (336, 433)]
    assert list(clock.chapters(beats)) == [('A sliding roof', 0, 120), ('Borrow a corner', 120, 330),
                                           ('Count the cells', 330, 450)]
    srt = clock.subtitles(beats)
    clock.verify_srt(beats, srt.replace('\n', '\r\n'))
    for change in (srt.replace('06,433', '06,434'), srt.replace('three', 'four')):
        with pytest.raises(ValueError, match='SRT'):
            clock.verify_srt(beats, change)


@pytest.mark.parametrize('old,new', [
    ('run_time=3', 'run_time=2.99'), ('run_time=3', 'run_time=seconds'),
    (', run_time=3', ''), ('self.wait(1)', 'self.wait()'),
    ('self.wait(1)', 'if True: self.wait(1)'),
    ('self.wait(1)', 'self.wait(1); self.wait(1)'),
])
def test_bad_source(sheet, old, new):
    with pytest.raises(ValueError):
        clock.verify_source(clock.schedule(sheet), (HERE / 'film.py').read_text().replace(old, new, 1))


def test_offsetting_errors_still_fail(sheet):
    # Same total and scene length, wrong time of the reveal.
    beats = sheet['scenes'][1]['beats']
    beats[0]['play'] += 1
    beats[1]['play'] -= 1
    with pytest.raises(ValueError, match='play/wait drift'):
        clock.verify_source(clock.schedule(sheet), (HERE / 'film.py').read_text())


@pytest.mark.parametrize('change,reason', [
    ({'act': 'peak'}, 'peak'), ({'before': 'elsewhere'}, 'camera match'),
    ({'camera': ['back', 'back']}, 'camera match'), ({'claim': ' '}, 'description'),
    ({'expected': float('nan')}, 'claim'), ({'cue': [6, 91]}, 'outside'),
    ({'cue': [1, 10]}, 'rushed'), ({'vo': 'Wait.', 'cue': [36, 55]}, 'dead air'),
    ({'wait': True}, 'hold'), ({'play': 60.1}, 'action'),
])
def test_bad_beat(sheet, change, reason):
    sheet['scenes'][1]['beats'][0].update(change)
    with pytest.raises(ValueError, match=reason):
        clock.schedule(sheet)


def test_budget_and_chapter(sheet):
    sheet['frames'] += 1
    with pytest.raises(ValueError, match='budget'):
        clock.schedule(sheet)
    sheet['scenes'][1]['chapter'] = 'Bad\n[CHAPTER]'
    with pytest.raises(ValueError, match='chapter'):
        clock.schedule(sheet)
