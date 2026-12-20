from collections import defaultdict

import networkx as nx


def dependency_tree(words):
    tree = nx.DiGraph()
    issues = set()
    for w in words:
        if w.id in tree or w.id == 0:
            issues.add('invalid_id')
        tree.add_node(w.id, word=w)
    if sum(w.head == 0 for w in words) != 1:
        issues.add('root_count')
    for w in words:
        if (w.dep == 'root') != (w.head == 0):
            issues.add('root_label')
        if w.head != 0:
            if w.head not in tree:
                issues.add('missing_head')
            else:
                tree.add_edge(w.head, w.id)
    if not nx.is_directed_acyclic_graph(tree):
        issues.add('cycle')
    return tree, sorted(issues)


def structures(tree):
    # Only validated syntax trees; lexical links must not affect traversal.
    coord, gen = nx.Graph(), nx.DiGraph()
    words = nx.get_node_attributes(tree, 'word')
    nouns = {'NOUN', 'PROPN'}
    for head, child in tree.edges:
        w = words[child]
        if w.dep == 'conj':
            coord.add_edge(head, child)
        if (w.dep == 'nmod' and w.pos in nouns and words[head].pos in nouns
                and w.morph.get('Case') == 'Gen'):
            gen.add_edge(head, child)
    for component in nx.connected_components(coord):
        yield 'coordination', sorted(component, key=lambda i: words[i].start)
    for leaf in gen:
        if not gen.out_degree(leaf):
            path = [leaf]
            while gen.in_degree(path[-1]):
                path.append(next(gen.predecessors(path[-1])))
            if len(path) >= 3:
                yield 'genitive', path[::-1]
    for w in words.values():
        if w.pos == 'NUM' or w.number:
            yield 'quantity', [w.id]


def groups(rows, graph):
    buckets = defaultdict(list)
    endings = {}
    short = []
    for row in rows:
        i = row['id']
        prose = row['kind'] == 'prose'
        if prose and not row['clean'].endswith(':'):
            endings[row['paragraph']] = row
        if prose:
            for hit in row['hits']:
                if hit['rule'] != 'coordination':
                    continue
                head = graph.nodes[hit['tokens'][0]]
                shape = tuple(graph.nodes[t]['pos'] for t in hit['tokens'])
                if head['lemma'] and head['pos'] in {'ADJ', 'VERB', 'NOUN'}:
                    bucket = buckets['partial_parallel', (head['lemma'], shape)]
                    if not bucket or bucket[-1] != i:
                        bucket.append(i)
        buckets['repeat', row['words_key']].append(i)
        if row['words'] >= 3:
            buckets['opening', row['words_key'][:2]].append(i)
            if row['shape'] is not None:
                buckets['parallel', row['shape']].append(i)
        if prose and row['words'] <= 3:
            short.append(i)
        else:
            if len(short) >= 3:
                yield dict(rule='staccato', ids=short)
            short = []
    if len(short) >= 3:
        yield dict(rule='staccato', ids=short)
    for (rule, _), ids in buckets.items():
        if len(ids) >= (3 if rule == 'opening' else 2):
            yield dict(rule=rule, ids=ids)
    # Inspect the final pair only when both end distinct prose paragraphs.
    if len(endings) >= 2:
        a, b = list(endings.values())[-2:]
        if (b is rows[-1] and b['paragraph'] == a['paragraph'] + 1
                and all(r['clean'].endswith(('.', '!', '?', '…')) for r in (a, b))
                and (b['clean'].endswith(('!', '?')) or any(
                    h['rule'] == 'quantity' for h in a['hits']))):
            yield dict(rule='endings', ids=[a['id'], b['id']])
