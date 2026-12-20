import unittest

from findings import PROMPTS, REPAIRS, finding
from parsers import MODELS
from verify import compare


class VerificationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ru = MODELS['ru']()

    def test_strategies(self):
        self.assertEqual(PROMPTS.keys(), REPAIRS.keys())
        for pattern in PROMPTS:
            repair = finding(pattern, [], 'test')['repair']
            self.assertTrue(all(repair[k] for k in ('operation', 'instruction', 'preserve')))

    def test_unchanged(self):
        text = 'Промокод ГОРОД действует только 3 дня.'
        report = compare(text, text, self.ru)
        self.assertFalse(report['changed'])
        self.assertEqual(report['changes'], [])
        self.assertTrue(report['manual_review_required'])
        for side in ('before', 'after'):
            analysis = report[side]
            self.assertTrue({'chains', 'segments', 'counts', 'groups', 'graph', 'events', 'associations',
                             'semantic', 'transitions', 'findings', 'warnings'} <= analysis.keys())
            self.assertTrue(analysis['graph']['nodes'])
            self.assertEqual(analysis['truncated'], analysis['semantic']['truncated'])

    def test_rescan(self):
        report = compare('Прокат «Бери и пользуйся» — новый сервис проката вещей в нашем городе!',
                         '«Бери и пользуйся» — новый сервис проката вещей в нашем городе!', self.ru)
        self.assertIn('local_repetition', [f['pattern'] for f in report['before']['findings']])
        self.assertNotIn('local_repetition', [f['pattern'] for f in report['after']['findings']])
        self.assertNotIn('quote', {c['kind'] for c in report['changes']})

    def test_scope_and_modality(self):
        report = compare('Через 3 дня заказ может быть доставлен. Скидка 50% только на первый день аренды.',
                         'Заказ доставят через 3 дня. Скидка 50% на аренду.', self.ru)
        kinds = {c['kind'] for c in report['changes']}
        self.assertTrue({'condition', 'modality'} <= kinds)
        self.assertNotIn('number', kinds)

    def test_literals(self):
        text = 'Срок до 12.05.2026. Промокод **ЛЕТО**. Ссылка https://example.org/a. Введите `run`. Цена 50 ₽.'
        report = compare(text, 'Срок до 12.05.2026. Цена 50 дней.', self.ru)
        kinds = {c['kind'] for c in report['changes']}
        self.assertTrue({'promo', 'link', 'code', 'quantity_context'} <= kinds)

    def test_english_roles_and_negation(self):
        en = MODELS['en']()
        report = compare('Alice paid Bob. Delivery may not start until 2026-03-15.',
                         'Bob paid Alice. Delivery starts on 2026-03-16.', en)
        kinds = {c['kind'] for c in report['changes']}
        self.assertTrue({'date', 'number', 'modality', 'negation', 'condition'} <= kinds)
        self.assertTrue(any(c['kind'] == 'event' and c['value'][0] == 'pay'
                            for c in report['changes']))
