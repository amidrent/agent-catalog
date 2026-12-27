"""Recompute timing priors from the local archive. Emit aggregates, never subtitles."""
import json
from pathlib import Path
import re
from statistics import median, quantiles


def ms(t):
    h, m, s, f = map(int, re.split('[:,]', t))
    return ((3600*h + 60*m + s)*1000 + f)


def measure(root):
    rows = [json.loads(line) for line in (root / 'manifest_full_1080p.jsonl').read_text().splitlines()]
    if len(rows) != 156 or len({r['video_id'] for r in rows}) != 156:
        raise ValueError('expected the 156-video snapshot')
    durations, gaps, rates = [], [], []
    invalid = 0
    for row in rows:
        if not row['has_en_srt']:
            continue
        path = root / 'subs-1080p' / (Path(row['filename']).stem + '.en.srt')
        words = 0
        last = None
        # Some cues contain paragraph breaks; split at numbered timestamps, not empty lines.
        source = path.read_text(encoding='utf-8-sig')
        blocks = re.split(r'(?m)^\d+\n(?=\d\d:\d\d:\d\d,\d{3} --> )', source)[1:]
        if not blocks or len(blocks) != source.count(' --> '):
            raise ValueError('malformed subtitle index')
        for block in blocks:
            timing, *caption = block.splitlines()
            start, end = map(ms, timing.split(' --> '))
            if end <= start:
                invalid += 1
                last = None
                continue
            if last is not None and start > last:
                gaps.append(start-last)
            last = end
            durations.append(end-start)
            words += len(' '.join(caption).split())
        rates.append(60*words/row['duration_s'])
    if len(rates) != 155:
        raise ValueError('caption coverage changed')
    return dict(videos=len(rows), seconds=sum(r['duration_s'] for r in rows), srt=len(rates),
                usable=len(durations), nonpositive=invalid, median_ms=median(durations),
                positive_gaps=len(gaps), median_positive_gap_ms=median(gaps),
                net_wpm_deciles=[round(x, 1) for x in quantiles(rates, n=10)])


if __name__ == '__main__':
    print(json.dumps(measure(Path.home() / '.local/share/3b1b-research-corpus'), indent=2))
