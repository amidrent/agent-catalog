from collections import defaultdict

import numpy as np

from embeddings import MODEL, REVISION, vectors


# Direct dependencies only: no inferred agents, causes or shared subjects.
def event_frames(graph):
    for node, attr in graph.nodes(data=True):
        if attr['pos'] != 'VERB' or attr['dep'] == 'amod':
            continue
        roles = defaultdict(list)
        for _, child, edge in graph.out_edges(node, data=True):
            if edge['layer'] != 'syntax':
                continue
            dep = edge['relation']
            if dep != 'punct':
                roles[dep].append(child)
        if attr['dep'] in {'acl', 'relcl'} and not roles:
            continue
        yield dict(segment=attr['segment'], predicate=node, dependents=dict(roles))


def associations(terms):
    pairs = defaultdict(list)
    for sid, words in terms.items():
        # One vote per sentence; only neighbors within four content words.
        local = set()
        for i, word in enumerate(words):
            for other in words[i + 1:i + 5]:
                if word != other:
                    local.add(tuple(sorted((word, other))))
        for pair in sorted(local):
            pairs[pair].append(sid)
    return [dict(source=a, target=b, weight=len(ids), segments=ids)
            for (a, b), ids in pairs.items()]


def discourse(rows, terms, matrix):
    # Compare against every earlier segment without retaining a dense N x N matrix.
    links, transitions = [], []
    for i in range(1, len(rows)):
        scores = np.clip(matrix[:i] @ matrix[i], -1, 1)
        before, current = rows[i - 1], rows[i]
        a, b = before['id'], current['id']
        shared = sorted(set(terms[a]).intersection(terms[b]))
        transitions.append(dict(source=a, target=b, cosine=round(float(scores[-1]), 5),
                                paragraph_break=before['paragraph'] != current['paragraph'],
                                shared=shared))
        best = int(scores.argmax())
        links.append(dict(source=rows[best]['id'], target=b, cosine=round(float(scores[best]), 5)))
    return links, transitions


def document_layers(rows, graph):
    terms = defaultdict(list)
    for _, node in graph.nodes(data=True):
        if node['lemma'] and any(c.isalpha() for c in node['text']) and node['pos'] in {'NOUN', 'PROPN', 'VERB', 'ADJ', 'ADV'}:
            terms[node['segment']].append(node['lemma'].casefold())
    matrix, truncated = vectors(rows)
    links, transitions = discourse(rows, terms, matrix)
    return dict(events=list(event_frames(graph)), associations=associations(terms),
                semantic=dict(model=MODEL, revision=REVISION, truncated=truncated, nearest=links),
                transitions=transitions)


def reading_chains(rows, graph, layers):
    """Readable projection of the measured links. Keep offsets for ambiguous words."""
    nodes = graph.nodes
    children = defaultdict(list)
    lexical = defaultdict(set)
    roots = {}
    for i, node in nodes(data=True):
        if node['dep'] == 'root':
            roots[node['segment']] = i
    for a, b, edge in graph.edges(data=True):
        if edge['layer'] == 'syntax':
            children[a].append(b)
        elif edge['layer'] == 'lexical':
            key = (nodes[a]['lemma'].casefold(), nodes[a]['pos'])
            lexical[key].update((a, b))

    def word(i):
        return f"{nodes[i]['text']}@{i}"

    def paths(root):
        # Split at branches so each edge appears once, including deep trees.
        pending = [root]
        while pending:
            start = pending.pop()
            for i in children[start]:
                parts = [word(start)]
                while True:
                    parts.append(f" —{nodes[i]['dep']}→ {word(i)}")
                    if len(children[i]) != 1:
                        break
                    i = children[i][0]
                yield ''.join(parts)
                if children[i]:
                    pending.append(i)

    events = defaultdict(list)
    for frame in layers['events']:
        roles = {role: [word(i) for i in ids] for role, ids in frame['dependents'].items()}
        events[frame['segment']].append(dict(predicate=word(frame['predicate']), roles=roles))

    links = {e['target']: e for e in layers['semantic']['nearest']}
    transitions = {e['target']: e for e in layers['transitions']}
    segments = []
    for row in rows:
        sid = row['id']
        segment = dict(id=sid, kind=row['kind'], quote=row['quote'], warnings=row['warnings'],
                       events=events[sid])
        if sid in roots:
            root = roots[sid]
            segment.update(root=word(root), syntax=list(paths(root)))
        if sid in links:
            segment.update(nearest=links[sid], transition=transitions[sid])
        segments.append(segment)
    repeats = [dict(lemma=lemma, pos=pos,
                    mentions=[dict(segment=nodes[i]['segment'], word=word(i)) for i in sorted(ids)])
               for (lemma, pos), ids in lexical.items()]
    return dict(segments=segments, lexical=repeats, associations=layers['associations'],
                truncated=layers['semantic']['truncated'])
