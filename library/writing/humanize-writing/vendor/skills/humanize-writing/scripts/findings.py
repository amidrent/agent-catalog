"""Review prompts backed by spans of the original document, not verdicts."""
import re
from collections import defaultdict


PROMPTS = {
    'parallel_item_modifiers': ('Проверь, что добавляет каждое пояснение к предмету.',
                                'Единый формат помогает сравнивать позиции.'),
    'local_repetition': ('Проверь, не повторяет ли определение уже названное понятие.',
                         'Термин может обозначать разные роли или нужен для точности.'),
    'partial_parallel': ('Сравни аргументы в одинаково построенных рядах.',
                         'Повтор формы может подчёркивать различие.'),
    'endings': ('Проверь, не конкурируют ли две концовки за внимание.',
                'Факт и призыв могут дополнять друг друга.'),
    'repeat': ('Проверь, добавляет ли повтор новую функцию.',
               'Повтор может быть напоминанием или рефреном.'),
    'parallel': ('Сравни содержание фраз с одинаковым синтаксисом.',
                 'Одинаковые шаги инструкции могут облегчать чтение.'),
    'opening': ('Проверь повторяющиеся начала предложений.',
                'Анафора может быть намеренной.'),
    'staccato': ('Проверь, не мешает ли дробление пониманию.',
                 'Короткие фразы уместны в командах и диалоге.'),
    'quoted_predicate': ('Отдели глаголы в кавычках от действий участников.',
                         'Это может быть название или цитата, а не событие рассказа.'),
}

QUOTES = re.compile(r'«[^«»]+»|“[^“”]+”|„[^„“]+“|"[^"\n]+"')
NOMINAL = {'NOUN', 'PROPN'}


# Suggestions for the editor only. Evidence spans are not replacement ranges.
REPAIRS = {
    'parallel_item_modifiers': ('trim_modifiers', 'Сократи только очевидные пояснения.',
                                'Различия предметов, назначение и ограничения.'),
    'local_repetition': ('remove_redundancy', 'Убери повторное обозначение, если ссылка ясна.',
                         'Термины, имена, однозначность.'),
    'partial_parallel': ('merge_arguments', 'Объедини только общую часть аргументов.',
                         'Контрасты, основания, исключения.'),
    'endings': ('focus_ending', 'Оставь функциональный финал; перенеси уникальные детали.',
                'Вывод, условия, призыв и голос автора.'),
    'repeat': ('merge_claims', 'Объедини дублирующие утверждения.',
               'Оговорки, область действия, намеренный рефрен.'),
    'parallel': ('restructure', 'Сгруппируй связанные мысли, если шаблон мешает.',
                 'Порядок шагов, сравнимость и связи.'),
    'opening': ('share_context', 'Вынеси общий зачин за пределы ряда, если он избыточен.',
                'Границы условий и намеренный акцент.'),
    'staccato': ('join_fragments', 'Соедини искусственно дробные части одной мысли.',
                 'Ритм, реплики и самостоятельные команды.'),
    'quoted_predicate': ('protect_quote', 'Не редактируй цитату или название как действие.',
                         'Дословный текст и атрибуция.'),
}


def finding(pattern, evidence, structure):
    review, exception = PROMPTS[pattern]
    operation, instruction, preserve = REPAIRS[pattern]
    return dict(repair=dict(operation=operation, instruction=instruction, preserve=preserve),
                pattern=pattern, occurrences=len(evidence), structure=structure,
                evidence=evidence, review=review, exception=exception)


def modifiers(nodes, children, heads):
    # UD: noun -> nmod -> case. English spaCy: noun -> prep -> pobj.
    for head in heads:
        if nodes[head]['pos'] not in NOMINAL:
            continue
        for child in children[head]:
            dep = nodes[child]['dep']
            if dep not in {'nmod', 'prep'}:
                continue
            for leaf in children[child]:
                if dep == 'nmod' and nodes[leaf]['dep'] == 'case':
                    prep, obj = leaf, child
                elif dep == 'prep' and nodes[leaf]['dep'] == 'pobj':
                    prep, obj = child, leaf
                else:
                    continue
                if (head < prep < obj and nodes[prep]['pos'] == 'ADP'
                        and nodes[obj]['pos'] in NOMINAL):
                    yield head, prep, obj


def findings(text, rows, graph, clusters):
    nodes = graph.nodes
    children = defaultdict(list)
    by_segment = defaultdict(list)
    for source, target, edge in graph.edges(data=True):
        if edge['layer'] == 'syntax':
            children[source].append(target)
    for token, node in nodes(data=True):
        by_segment[node['segment']].append(token)

    def span(sid, start, end):
        return dict(segment=sid, start=start, end=end, quote=text[start:end])

    for row in rows:
        sid = row['id']
        if row['warnings'] or row['kind'] in {'quote', 'table'}:
            continue
        tokens = sorted(by_segment[sid])
        quoted = set()
        for match in QUOTES.finditer(row['quote']):
            a, b = row['start'] + match.start(), row['start'] + match.end()
            inside = [i for i in tokens if a <= i < b]
            quoted.update(inside)
            if any(nodes[i]['pos'] == 'VERB' for i in inside):
                yield finding('quoted_predicate', [span(sid, a, b)], 'VERB inside quotation')

        repeated = defaultdict(list)
        for index, i in enumerate(tokens):
            node = nodes[i]
            if i not in quoted and node['pos'] in NOMINAL and node['lemma'] and any(
                    c.isalpha() for c in node['text']):
                repeated[node['lemma'].casefold()].append((index, i))
        for lemma, uses in repeated.items():
            nearby = set()
            for (x, a), (y, b) in zip(uses, uses[1:]):
                if y - x <= 12:
                    nearby.update((a, b))
            if nearby:
                yield finding('local_repetition', [span(sid, i, i + len(nodes[i]['text']))
                                                   for i in sorted(nearby)], lemma)

        for hit in row['hits']:
            if hit['rule'] != 'coordination':
                continue
            series = defaultdict(dict)
            for head, prep, obj in modifiers(nodes, children, hit['tokens']):
                if quoted.intersection((head, prep, obj)):
                    continue
                key = nodes[prep]['text'].casefold()
                series[key][head] = span(sid, head, obj + len(nodes[obj]['text']))
            for key, items in series.items():
                if len(items) >= 3:
                    yield finding('parallel_item_modifiers', list(items.values()),
                                  f'NOUN/PROPN → {key} → NOUN/PROPN')

    for group in clusters:
        members = [rows[i - 1] for i in group['ids']]
        if any(r['warnings'] or r['kind'] != 'prose' for r in members):
            continue
        evidence = [span(r['id'], r['start'], r['end']) for r in members]
        yield finding(group['rule'], evidence, group['rule'])
