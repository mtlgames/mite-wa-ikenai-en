"""Build build/marker.nds: every string is its own id plus filler that fills its box to the measured limit.

    python -X utf8 tools/marker.py                 the marker ROM
    python -X utf8 tools/marker.py --torture       build/torture.nds: every glyph of the font in every box
    python -X utf8 tools/marker.py --stress        build/stress.nds: story and photo pages repeated to 2.5x the
                                                   Japanese bytes (buffers sized for the Japanese)

The ending and the four lines drawn by code keep the script's own English (their layout is fixed by tools/engine.py).
Each JP control code but the line breaks and spaces stays, in its page.
"""
import argparse
import re
from itertools import cycle

import build
import insert
import layout
import textfmt

FILLER = ('The quick brown fox jumps over the lazy dog. Pack my box with five dozen liquor jugs! '
          'Who saw Mr. Wax? \u201cQuiz\u201d WAVE MMM (1,234.56) it\'s gone\u2026 ').split()
DROP = re.compile(r'\[(?:n|sp|sp10|nop|x=..)\]')
TORTURE = [''.join(chr(c) for c in range(a, min(a + 24, 0x7f)) if chr(c) not in '[') for a in range(0x21, 0x7f, 24)]
TORTURE[-1] += '  \u201cAB\u201d \u2018c\u2019\u2026d\u2014e'  # two spaces, then the characters outside ASCII


def fill(start, box):
    """start, then filler words to the end of the box's last line, then thin letters to its last pixels."""
    def fits(text):
        return not any(layout.problems(text, box))
    if not fits(start):
        raise ValueError(f'{box}: even {start!r} does not fit')
    text = start
    for word in cycle(FILLER):
        if not fits(f'{text} {word}'):
            break
        text += f' {word}'
    for letter in ' il':
        while letter != ' ' and fits(text + letter):
            text += letter
        if letter == ' ' and fits(f'{text} i'):
            text += ' i'
    return text


def marked(entry):
    box, jp = entry['box'], DROP.sub('', entry['jp']).replace('\u3000', '')
    if box in ('ending', 'system'):
        return entry['en']
    if box == 'photo_title':
        name = f'{entry["id"]} '
        while layout.width(name + 'W', 'serif') <= layout.TITLE_WIDTH:
            name += 'W'
        return f'[n]Photo No. [num][n][n]\u201c{name}\u201d[n][n]Submitted by[n]{fill_line("A.T., Osaka", box)}'
    out = ''
    for n, (code, lines) in enumerate(layout.pages(jp), 1):
        page = ''.join(lines)
        codes = layout.SPLIT.findall(page)
        if not layout.SPLIT.sub('', page).strip():  # a page of codes only
            out += code + page
            continue
        lead = re.match(r'(?:\[[^\]]*\])*', page)[0]
        rest = ''.join(codes)[len(lead):]
        rest, end = (rest[:-5], '[x00]') if rest.endswith('[x00]') else (rest, '')
        out += code + lead + cached_fill(f'{entry["id"]}#{n}', box) + rest + end
    return out


def fill_line(start, box):
    limit = layout.BOXES[box].width
    while layout.width(start + 'i', layout.BOXES[box].font) <= limit:
        start += 'i'
    return start


_fills = {}


def cached_fill(start, box):
    """fill() once per box and id width: only the id differs between two strings of the same width."""
    size = layout.width(start, layout.BOXES[box].font)
    if (box, size) not in _fills:
        _fills[box, size] = fill(start, box)[len(start):]
    return start + _fills[box, size]


def torture(entry):
    box = layout.BOXES.get(entry['box'])
    if box is None or entry['box'] == 'ending':
        return entry['en']
    if entry['box'] == 'photo_title':
        return '[n]Photo No. [num][n]\u201cABCDEFGHIJKLMNOPQ\u201d[n]' + '[n]'.join(TORTURE)
    if box.lines == 1:
        return TORTURE[sum(map(ord, entry['id'])) % len(TORTURE)]
    lines = [TORTURE[k:k + box.lines] for k in range(0, len(TORTURE), box.lines)]
    pause = ''.join(re.findall(r'\[y\]', entry['jp']))
    return '[p]'.join('[n]'.join(p) for p in lines) + pause


def stress(entry):
    """The marker's pages, repeated until the string has 2.5 times the Japanese bytes."""
    text = marked(entry)
    if entry['box'] not in ('story', 'photo_story', 'map') or not entry['jp']:
        return text
    want = len(textfmt.encode(entry['jp'])) * 5 // 2
    page = '[p]' + cached_fill(f'{entry["id"]}#x', entry['box'])
    end = '[x00]' if text.endswith('[x00]') else ''
    text = text.removesuffix('[x00]')
    while len(layout.encode(text)) < want:
        text += page
    return text + end


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    mode = ap.add_mutually_exclusive_group()
    mode.add_argument('--torture', action='store_true')
    mode.add_argument('--stress', action='store_true')
    args = ap.parse_args()
    name, make = ('torture', torture) if args.torture else ('stress', stress) if args.stress else ('marker', marked)
    entries = [{**e, 'en': make(e)} for e in insert.script()]
    bad = [f'{e["id"]}: {p}' for e in entries if e['box'] in layout.BOXES and name == 'marker'
           for p in layout.problems(e['en'], e['box'])]
    if bad:
        raise SystemExit('\n'.join(bad[:20]))
    out = build.ROOT / f'build/{name}.nds'
    out.parent.mkdir(exist_ok=True)
    out.write_bytes(build.english(entries))
    print(out.relative_to(build.ROOT).as_posix())


if __name__ == '__main__':
    main()
