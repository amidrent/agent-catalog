"""Compare a candidate against its original. No rewrite or automatic approval."""
import argparse
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

from findings import QUOTES
from parsers import MODELS
from scan import analyze


# Check source spans too: the prose parser may skip code, URLs or markup.
LITERALS = {
    'quote': QUOTES,
    'link': re.compile(r'https?://[^\s<>\])]+|(?<!\w)@[\w.]+', re.I),
    'code': re.compile(r'```[\s\S]*?```|~~~[\s\S]*?~~~|`[^`\n]+`'),
    'date': re.compile(r'\b\d{1,4}[-./]\d{1,2}[-./]\d{1,4}\b'),
    'number': re.compile(r'[+−-]?\d+(?:[.,]\d+)*'),
    'promo': re.compile(r'\b(?:промокод\w*|promo\s*code|coupon\s*code)\b[\s:«"*—-]*([\w-]+)', re.I),
    'negation': re.compile(r"\b(?:не|ни|нет|без|никогда|not|never|no|without)\b|n['’]t\b", re.I),
    'modality': re.compile(r'\b(?:мог\w*|мож\w*|долж\w*|возможно|вероятно|обязан\w*|may|might|could|can|must|should|will|possibly)\b', re.I),
    'condition': re.compile(r'\b(?:если|только|при|кроме|до|после|пока|перв\w*|кажд\w*|if|unless|only|except|until|after|before|first|each)\b', re.I),
}


def anchors(text, report):
    # Multisets: retaining one mention does not cancel the loss of another.
    result = defaultdict(list)
    for kind, regex in LITERALS.items():
        for match in regex.finditer(text):
            value = match[1] if kind == 'promo' else match[0]
            if kind in {'condition', 'modality', 'negation'}:
                value = value.casefold()
            result[kind, value].append(match.start())
    nodes = {n['id']: n for n in report['graph']['nodes']}
    by_segment = defaultdict(list)
    for i, n in sorted(nodes.items()):
        by_segment[n['segment']].append(i)
        if n['pos'] == 'PROPN':
            result['name', n['text']].append(i)
    for ids in by_segment.values():
        for j, i in enumerate(ids):
            token = nodes[i]
            if token['pos'] == 'NUM' or token['text'].isdecimal():
                # Preserve local context for price swaps and changed units.
                context = ' '.join(nodes[k]['text'] for k in ids[max(0, j-2):j+3])
                result['quantity_context', context].append(i)
    for frame in report['events']:
        i = frame['predicate']
        verb = nodes[i]
        roles = []
        for dep, children in frame['dependents'].items():
            if dep in {'nsubj', 'nsubj:pass', 'nsubjpass', 'obj', 'dobj', 'iobj',
                       'obl', 'aux', 'neg', 'advcl', 'mark', 'xcomp'}:
                for child in children:
                    roles.append((dep, nodes[child]['lemma'] or nodes[child]['text']))
        morphology = verb['morph']
        signature = (verb['lemma'] or verb['text'],
                     tuple(morphology.get(k, '') for k in ('Aspect', 'Tense', 'Mood', 'Voice')),
                     tuple(sorted(roles)))
        result['event', signature].append(i)
    return result


def compare(original, candidate, nlp):
    before = analyze(original, nlp)
    after = analyze(candidate, nlp)
    left, right = anchors(original, before), anchors(candidate, after)
    changes = []
    for kind, value in dict.fromkeys([*left, *right]):
        a, b = left[kind, value], right[kind, value]
        if len(a) != len(b):
            changes.append(dict(kind=kind, value=value, before_offsets=a, after_offsets=b))

    def full_report(report):
        return dict(**report, truncated=report['semantic']['truncated'],
                    warnings=[dict(segment=r['id'], issues=r['warnings'])
                              for r in report['segments'] if r['warnings']])

    return dict(language=nlp.lang, changed=original != candidate, changes=changes,
                before=full_report(before), after=full_report(after), manual_review_required=True)


def inputs(paths):
    if not paths:
        pair = json.loads(sys.stdin.buffer.read().decode('utf-8-sig'))
        if not isinstance(pair, dict) or not all(isinstance(pair.get(k), str)
                                                for k in ('original', 'candidate')):
            raise ValueError('Expected JSON strings: original and candidate')
        return pair['original'], pair['candidate']
    if len(paths) != 2 or paths.count('-') > 1:
        raise ValueError('Supply two paths (at most one stdin -), or JSON via stdin')
    return tuple((sys.stdin.buffer.read() if p == '-' else Path(p).read_bytes()).decode('utf-8-sig')
                 for p in paths)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--lang', choices=MODELS, required=True)
    parser.add_argument('paths', nargs='*')
    args = parser.parse_args()
    try:
        original, candidate = inputs(args.paths)
        result = compare(original, candidate, MODELS[args.lang]())
    except (ValueError, OSError, ImportError) as exc:
        parser.error(str(exc))
    sys.stdout.buffer.write((json.dumps(result, ensure_ascii=False, indent=0) + '\n').encode('utf-8'))


if __name__ == '__main__':
    main()
