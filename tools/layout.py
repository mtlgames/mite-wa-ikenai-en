"""English script text as the game draws it: pixel widths, line breaks, centring, and the limits of each box.

The script holds plain sentences: a line that is too wide breaks at a space here, so [n] is only for a break that is
wanted. Limits are measured in the game: docs/boxes.tsv, docs/re/engine.md.
"""
import re
from dataclasses import dataclass

import fonts
import textfmt

# characters the script writes that Shift-JIS lacks, or that the engine wants on another code (fonts.WIDE)
ENGLISH = str.maketrans({'\u201c': '「', '\u201d': '」', '\u2014': '―'})
SPLIT = re.compile(r'(\[[^\]]*\])')
PAGE = {'[p]', '[wc]', '[wc2]', '[clr]'}  # each starts the box again at its first line
SKIPS = {'[wc]', '[wc2]', '[clr]'}  # the engine drops the two bytes after these: render() always puts an [n] there
CENTRE = '[c]'  # at the start of a line: centre it (sound effects, room names); not a game code
TITLE_WIDTH = 172 # px of a photo title's text in the photo list


@dataclass(frozen=True)
class Box:
    font: str
    width: int
    lines: int
    centre: bool = False


BOXES = {
    'story': Box('sans', 206, 3),
    'choice': Box('sans', 216, 1),
    'photo_title': Box('serif', 240, 8, centre=True),
    'photo_story': Box('serif', 240, 8),
    'photo_after': Box('serif', 240, 8),
    'whisper': Box('serif', 240, 8, centre=True),
    'map': Box('serif', 240, 8),
    'ending': Box('serif', 240, 6),
    'howto': Box('serif', 240, 8),
    'intro': Box('serif', 240, 8),
}


def encode(text):
    return textfmt.encode(text.translate(ENGLISH))


def token_width(token):
    if token.startswith('[x='):
        return int(token[3:5], 16)
    return {'[sp]': fonts.SPACE, '[sp10]': 10, '[num]': 14}.get(token, 0)


def width(text, font):
    """Pixels a line advances the pen, codes included."""
    glyphs = getattr(fonts, font)()
    total = 0
    for part in SPLIT.split(text):
        if part.startswith('['):
            total += token_width(part)
            continue
        for kind, data, *_ in textfmt.tokens(encode(part)):
            code = int.from_bytes(data, 'big')
            if code not in glyphs:
                raise ValueError(f'the English font has no {data.decode("cp932", "replace")!r}')
            total += glyphs[code][1]
    return total


def greedy(line, font, limit):
    out, now = [], ''
    for word in re.split(r'( +)', line):
        if now and not word.isspace() and width(now + word, font) > limit:
            out.append(now.rstrip(' '))
            now = ''
        now += word
    return out + [now]


def wrap_line(line, box):
    """Balanced wrap: as few lines as the box width gives, at the narrowest width that keeps that count, so no word
    is left alone on the last line."""
    rows = len(greedy(line, box.font, box.width))
    low, high = 1, box.width
    while rows > 1 and low < high:
        middle = (low + high) // 2
        if len(greedy(line, box.font, middle)) > rows:
            low = middle + 1
        else:
            high = middle
    return greedy(line, box.font, high)


def pages(text):
    """[(the code that starts the page or '', its lines)]. The [n] right after a clearing code is not a line: the
    engine skips the two bytes there (docs/re/engine.md)."""
    out, code, page = [], '', ''
    for part in SPLIT.split(text):
        if part in PAGE:
            out.append((code, page))
            code, page = part, ''
        else:
            page += part
    out.append((code, page))
    return [(c, (p.removeprefix('[n]') if c in SKIPS else p).split('[n]')) for c, p in out]


def render(text, box_name):
    """The text with its line breaks and centring, ready to encode."""
    box = BOXES[box_name]
    out = ''
    split = pages(text)
    for n, (code, lines) in enumerate(split):
        last = n == len(split) - 1 and lines in ([''], ['[x00]'])
        lines = [w for line in lines for w in (wrap_line(line, box) if box.lines > 1 else [line])]
        if box.centre:
            lines = [centred(line, box) for line in lines]
        lines = [centred(line.removeprefix(CENTRE), box) if line.startswith(CENTRE) else line for line in lines]
        out += code + ('[n]' if code in SKIPS and not last else '') + '[n]'.join(lines)
    return out


def centred(line, box):
    left = (box.width - width(line, box.font)) // 2
    if left <= 0 or not SPLIT.sub('', line).strip() and '[num]' not in line:
        return line
    return f'[x={left:02x}]{line}'


def problems(text, box_name):
    """What does not fit, as readable lines."""
    box = BOXES[box_name]
    out = []
    try:
        for n, (_, lines) in enumerate(pages(render(text, box_name)), 1):
            if len(lines) > box.lines:
                out.append(f'page {n} has {len(lines)} lines, the box {box.lines}')
            for line in lines:
                if not box.centre and width(line, box.font) > box.width or \
                        box.centre and width(re.sub(r'\[x=..\]', '', line), box.font) > box.width:
                    out.append(f'page {n}: {width(line, box.font)} px of {box.width}: {line!r}')
        if box_name == 'photo_title':
            quoted = re.findall('\u201c(.*?)\u201d', text)
            if len(quoted) != 1 or '[' in quoted[0]:
                out.append('the title needs one pair of \u201c\u201d with no codes inside (the photo list reads it)')
            elif width(quoted[0], box.font) > TITLE_WIDTH:
                out.append(f'title {width(quoted[0], box.font)} px, the photo list has {TITLE_WIDTH}')
        encode(render(text, box_name))
    except ValueError as e:
        out.append(str(e))
    return out


def english(entry):
    """The bytes of an entry's English, without its end marker."""
    text = entry['en']
    if entry['box'] in BOXES:
        text = render(text, entry['box'])
    if entry['jp'].endswith('[x00]') and not text.endswith('[x00]'):
        text += '[x00]'
    return encode(text)
