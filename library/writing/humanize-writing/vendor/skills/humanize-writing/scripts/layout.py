import re
import unicodedata

# A source-preserving view for prose, not a full Markdown renderer.
BULLET = re.compile(r'^\s*(?:[-+*•▪◦‣—–]|\d+[.)]|[\U0001f300-\U0001faff]\ufe0f?)\s+')
PRICE = re.compile(r'\s[—–-]\s*\d[\d .,]*\s*[^\w\s]?$')
FENCE = re.compile(r'^\s*(`{3,}|~{3,})')
INLINE = re.compile(r'`[^`\n]+`|(?<!\w)(\*\*|__|~~|\*|_)(?=\S)(.+?)(?<=\S)\1(?!\w)')


def plain(text):
    def mask(m):
        mark = m[1]
        if not mark:
            return ' ' * len(m[0])
        return ' ' * len(mark) + m[2] + ' ' * len(mark)
    text = INLINE.sub(mask, text)
    return ''.join(' ' if unicodedata.category(c) == 'So' or c in '\ufe0f\u200d' else c
                   for c in text)


def blocks(text):
    # Keep soft line breaks inside prose but never join separate list entries.
    lines = text.splitlines(keepends=True)
    offset = 0
    pending = []
    fence = None
    for index, line in enumerate(lines + ['']):
        stripped = line.strip()
        marker = FENCE.match(line)
        bullet = BULLET.match(line)
        kind = 'prose'
        skip = not stripped or bool(fence or marker)
        if marker and not fence:
            fence = marker[1]
        elif fence and stripped.startswith(fence) and not stripped.strip(fence[0]):
            fence = None
        if re.match(r'^#{1,6}\s+', stripped):
            kind = 'heading'
        elif stripped.startswith('>'):
            kind = 'quote'
        elif stripped.count('|') >= 2:
            kind = 'table'
        elif bullet or PRICE.search(stripped):
            kind = 'item'
            if bullet and not bullet[0].strip()[0].isascii() and not PRICE.search(stripped):
                # A standalone emoji often introduces prose rather than a list.
                adjacent = (lines[max(0, index-1):index] + lines[index+1:index+2])
                if not any(BULLET.match(other) for other in adjacent):
                    kind = 'prose'
        if pending and (skip or kind != 'prose'):
            yield begin, 'prose', plain(''.join(pending))
            pending.clear()
        if not skip:
            if kind == 'prose':
                if not pending:
                    begin = offset
                pending.append(line)
            else:
                prefix = bullet if kind == 'item' else re.match(r'^\s*(?:#{1,6}|>+)\s*', line)
                start = prefix.end() if prefix else 0
                yield offset + start, kind, plain(line[start:])
        offset += len(line)
