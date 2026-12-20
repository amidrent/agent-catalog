import json
import unittest

from parsers import MODELS, Word
from patterns import dependency_tree, structures
from scan import analyze


def sample(heads, relation='conj', pos='VERB'):
    return [Word(i, head, i * 2, i * 2 + 1, 'x', 'x', pos,
                 relation if head else 'root', {'Case': 'Gen'})
            for i, head in enumerate(heads, 1)]


class StructuralTests(unittest.TestCase):
    def test_flat_and_chained(self):
        for heads in [[0, 1, 1], [0, 1, 2]]:
            tree, issues = dependency_tree(sample(heads))
            self.assertFalse(issues)
            self.assertIn(('coordination', [1, 2, 3]), list(structures(tree)))

    def test_path_not_siblings(self):
        for heads, expected in [([0, 1, 2], True), ([0, 1, 1], False)]:
            tree, issues = dependency_tree(sample(heads, 'nmod', 'NOUN'))
            self.assertFalse(issues)
            self.assertEqual(('genitive', [1, 2, 3]) in list(structures(tree)), expected)

    def test_invalid_trees(self):
        for heads, warning in [([0, 3, 2], 'cycle'), ([0, 0], 'root_count'),
                               ([2, 1], 'root_count'), ([0, 9], 'missing_head')]:
            self.assertIn(warning, dependency_tree(sample(heads))[1])

    def test_quarantine(self):
        class Broken:
            lang = engine = model = version = 'test'

            def __call__(self, block):
                yield sample([0, 3, 2])
        result = analyze('  x x x', Broken())
        self.assertEqual(result['segments'][0]['warnings'], ['cycle'])
        self.assertEqual(result['graph']['nodes'], [])
        self.assertEqual(result['counts'], {})
        segment = result['chains']['segments'][0]
        self.assertEqual(segment['warnings'], ['cycle'])
        self.assertNotIn('syntax', segment)

    def test_layout(self):
        from layout import blocks
        text = '# Тарифы\r\n> Цитата\r\n```py\r\nprint(42)\r\n```\r\n— Первый;\r\n— Второй.'
        parts = list(blocks(text))
        self.assertEqual([kind for _, kind, _ in parts], ['heading', 'quote', 'item', 'item'])
        for start, _, part in parts:
            self.assertEqual(text[start:start + len(part)], part)

    def test_formatted_post(self):
        text = ('🛠 **Дрель нужна на полчаса, а хранить её потом годами?**\r\n\r\n'
                'Вот что можно взять на сутки:\r\n🔸 Палатку — 600 ₽\r\n'
                '🔸 Моющий пылесос — 800 ₽\r\n\r\n🎁 Скидка 30% по промокоду **СОСЕДИ**.')
        result = analyze(text, MODELS['ru']())
        rows = result['segments']
        self.assertEqual(sum(r['kind'] == 'item' for r in rows), 2)
        self.assertTrue(all(any(c.isalnum() for c in r['clean']) for r in rows))
        self.assertFalse(any('*' in r['clean'] for r in rows))
        for row in rows:
            for item in [row, *row['hits']]:
                self.assertEqual(item['quote'], text[item['start']:item['end']])
        for pair in result['associations']:
            for key in ('source', 'target'):
                self.assertTrue(any(c.isalpha() for c in pair[key]))
        self.assertNotIn(text.index('Моющий'), [e['predicate'] for e in result['events']])
        self.assertFalse(any(g['rule'] == 'endings' for g in result['groups']))

    def test_transfer(self):
        nlp = MODELS['ru']()
        for text, target in [
            ('Сама мелет зёрна, варит кофе и наполняет кухню ароматом.',
             ['мелет', 'варит', 'наполняет']),
            ('Робот собирает детали, проверяет узлы и упаковывает изделия.',
             ['собирает', 'проверяет', 'упаковывает'])]:
            result = analyze(text, nlp)
            nodes = {n['id']: n for n in result['graph']['nodes']}
            rows = [hit for hit in result['segments'][0]['hits'] if hit['rule'] == 'coordination']
            self.assertIn(target, [[nodes[i]['text'] for i in hit['tokens']] for hit in rows])

    def test_review_cards(self):
        text = ('**Прокат «Бери и пользуйся» — новый сервис проката вещей в нашем городе!**\n\n'
                'Книги о море, фильмы о космосе и лекции о науке доступны бесплатно.\n\n'
                'Книги о море и фильмы о космосе доступны бесплатно.')
        cards = analyze(text, MODELS['ru']())['findings']
        for card in cards:
            self.assertTrue(card['review'] and card['exception'])
            self.assertEqual(card['occurrences'], len(card['evidence']))
            for span in card['evidence']:
                self.assertEqual(span['quote'], text[span['start']:span['end']])
        by_rule = {c['pattern']: c for c in cards}
        self.assertEqual(by_rule['local_repetition']['structure'], 'прокат')
        self.assertEqual(by_rule['quoted_predicate']['evidence'][0]['quote'], '«Бери и пользуйся»')
        series = [c for c in cards if c['pattern'] == 'parallel_item_modifiers']
        self.assertEqual(len(series), 1)
        self.assertEqual([s['quote'] for s in series[0]['evidence']],
                         ['Книги о море', 'фильмы о космосе', 'лекции о науке'])

    def test_document_layers(self):
        nlp = MODELS['ru']()
        text = 'Редактор проверил статью.\n\nРека замёрзла. Редактор проверил статью.'
        result = analyze(text, nlp)
        self.assertEqual(result['schema'], 3)
        nodes = {n['id']: n['text'] for n in result['graph']['nodes']}
        event = result['events'][0]
        self.assertEqual(nodes[event['predicate']], 'проверил')
        self.assertEqual(nodes[event['dependents']['obj'][0]], 'статью')
        self.assertTrue(any(pair['segments'] == [1, 3] and pair['weight'] == 2
                            for pair in result['associations']))
        nearest = result['semantic']['nearest'][-1]
        self.assertEqual((nearest['source'], nearest['target']), (1, 3))
        self.assertAlmostEqual(nearest['cosine'], 1.0, places=4)
        self.assertEqual([edge['paragraph_break'] for edge in result['transitions']],
                         [True, False])

        chains = result['chains']
        first, _, third = chains['segments']
        self.assertEqual(first['quote'], 'Редактор проверил статью.')
        self.assertEqual(first['events'][0]['roles']['obj'], ['статью@18'])
        self.assertEqual(third['nearest'], nearest)
        self.assertEqual(third['transition'], result['transitions'][-1])
        self.assertEqual(chains['associations'], result['associations'])
        editor = next(c for c in chains['lexical'] if c['lemma'] == 'редактор')
        self.assertEqual([m['segment'] for m in editor['mentions']], [1, 3])

    def test_single_long_segment(self):
        from embeddings import vectors
        matrix, truncated = vectors([{'id': 7, 'quote': 'word ' * 160}])
        self.assertEqual(matrix.shape, (1, 384))
        self.assertEqual(truncated, [7])

    def test_models(self):
        for lang, sentence in [('ru', 'Редактор проверил 12 страниц.'),
                               ('en', 'The editor checked 12 pages.')]:
            with self.subTest(lang=lang):
                nlp = MODELS[lang]()
                text = sentence + '\r\n\r\n' + sentence
                result = json.loads(json.dumps(analyze(text, nlp)))
                self.assertEqual(result['segments'][1]['line'], 3)
                self.assertEqual(result['counts']['quantity'], 2)
                self.assertIn({'rule': 'parallel', 'ids': [1, 2]}, result['groups'])
                graph = result['graph']
                chains = result['chains']
                paths = [p for r in chains['segments'] for p in r['syntax']]
                self.assertEqual(sum(p.count('→') for p in paths),
                                 sum(e['layer'] == 'syntax' for e in graph['edges']))
                self.assertEqual(sum(len(c['mentions']) - 1 for c in chains['lexical']),
                                 sum(e['layer'] == 'lexical' for e in graph['edges']))
                nodes = {n['id']: n for n in graph['nodes']}
                for edge in graph['edges']:
                    self.assertIn(edge['source'], nodes)
                    self.assertIn(edge['target'], nodes)
                self.assertEqual({e['layer'] for e in graph['edges']}, {'syntax', 'lexical'})
                for row in result['segments']:
                    for item in [row, *row['hits']]:
                        self.assertEqual(text[item['start']:item['end']], item['quote'])
                with self.assertRaises(ValueError):
                    analyze('  ', nlp)
