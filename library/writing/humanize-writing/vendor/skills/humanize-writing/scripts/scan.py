import argparse
import json
import re
import sys
from bisect import bisect_right
from collections import Counter
from pathlib import Path

import networkx as nx
from findings import findings
from layout import blocks
from layers import document_layers, reading_chains
from parsers import MODELS
from patterns import dependency_tree, groups, structures


def analyze(text, nlp):
    graph = nx.MultiDiGraph()
    rows = []
    counts = Counter()
    last_lemma = {}
    starts = [0] + [m.end() for m in re.finditer(r'\r\n?|\n', text)]
    for paragraph, (offset, kind, block) in enumerate(blocks(text), 1):
        if not any(c.isalnum() for c in block):
            continue
        previous = 0
        for sent in nlp(block):
            for w in sent:
                if (w.start is None or w.end is None or w.start < previous
                        or not w.start < w.end <= len(block) or block[w.start:w.end] != w.text):
                    raise ValueError(f'Invalid token span in paragraph {paragraph}')
                previous = w.end
            words = [w for w in sent if w.pos not in {'SPACE', 'PUNCT'}]
            if not any(c.isalnum() for w in words for c in w.text):
                continue
            sid = len(rows) + 1
            first, end = offset + sent[0].start, offset + sent[-1].end
            line = bisect_right(starts, first)
            tree, issues = dependency_tree(sent)
            hits = []
            row = dict(id=sid, kind=kind, clean=' '.join(block[sent[0].start:sent[-1].end].split()), paragraph=paragraph, line=line,
                       column=first - starts[line - 1] + 1, start=first, end=end,
                       quote=text[first:end], words=len(words), warnings=issues,
                       words_key=tuple(w.text.casefold() for w in words), shape=None, hits=hits)
            rows.append(row)
            if issues:
                continue
            ids = {w.id: offset + w.start for w in sent}
            row['shape'] = tuple((w.pos, w.dep, w.head - w.id if w.head else 0)
                                 for w in sent if w.pos != 'SPACE')
            for rule, indices in structures(tree):
                a = min(ids[i] for i in indices)
                b = offset + max(tree.nodes[i]['word'].end for i in indices)
                hits.append(dict(rule=rule, tokens=[ids[i] for i in indices],
                                 start=a, end=b, quote=text[a:b]))
                counts[rule] += 1
            for w in sent:
                node = ids[w.id]
                graph.add_node(node, segment=sid, text=w.text, lemma=w.lemma,
                               pos=w.pos, morph=w.morph, dep=w.dep)
                if w.head:
                    graph.add_edge(ids[w.head], node, layer='syntax',
                                   relation=w.dep, origin=nlp.engine)
                if w.lemma and any(c.isalpha() for c in w.text) and w.pos in {'NOUN', 'PROPN', 'VERB', 'ADJ', 'ADV'}:
                    key = (w.lemma.casefold(), w.pos)
                    if key in last_lemma:
                        graph.add_edge(last_lemma[key], node, layer='lexical',
                                       relation='same_lemma', origin='lemma_pos_match')
                    last_lemma[key] = node
    if not rows:
        raise ValueError('No text to review')
    clusters = list(groups(rows, graph))
    for row in rows:
        del row['shape'], row['words_key']
    layers = document_layers(rows, graph)
    return dict(schema=3, language=nlp.lang, engine=nlp.engine, model=nlp.model,
                version=nlp.version, chains=reading_chains(rows, graph, layers),
                segments=rows, counts=dict(counts),
                groups=clusters, findings=list(findings(text, rows, graph, clusters)),
                graph=nx.node_link_data(graph, edges='edges'),
                **layers)


def main():
    parser = argparse.ArgumentParser(description='Local RU/EN dependency graph (JSON)')
    parser.add_argument('--lang', choices=MODELS, required=True)
    parser.add_argument('--compact', action='store_true',
                        help='Review cards and limitations without raw graph or vectors')
    parser.add_argument('path', nargs='?', default='-', help='UTF-8 file or - for stdin')
    args = parser.parse_args()
    try:
        data = sys.stdin.buffer.read() if args.path == '-' else Path(args.path).read_bytes()
        text = data.decode('utf-8-sig')
        nlp = MODELS[args.lang]()
        report = analyze(text, nlp)
        if args.compact:
            report = dict(schema=report['schema'], language=report['language'],
                          engine=report['engine'], compact=True, findings=report['findings'],
                          warnings=[dict(segment=r['id'], issues=r['warnings'])
                                    for r in report['segments'] if r['warnings']],
                          truncated=report['semantic']['truncated'])
    except (OSError, ValueError, ImportError) as exc:
        parser.error(str(exc))
    sys.stdout.buffer.write((json.dumps(report, ensure_ascii=False, indent=None if args.compact else 0) + '\n').encode('utf-8'))


if __name__ == '__main__':
    main()
