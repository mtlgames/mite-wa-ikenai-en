"""The English fonts: the game's NFTR files with proportional Latin glyphs from fonts/*.bdf (docs/fonts.md).

    python -X utf8 tools/fonts.py OUT.png      a proof sheet of both fonts

SERIF (Times 14) is the top screen and the photo lists; it replaces font_yoko and also the vertical font_tate, since
the English top screen is horizontal (tools/engine.py). SANS (Helvetica 10) is the message box and the choices.
"""
import sys
from functools import cache
from pathlib import Path

from nftr import Font

ROOT = Path(__file__).resolve().parents[1]
SPACE = 4  # px: engine.py makes the game's space handler use the same
# characters the script may use besides ASCII: Shift-JIS code -> Unicode glyph of the BDF. The quotes sit on the
# corner brackets' codes, because the photo list prints a title by looking for 「 and 」 (0x2022024).
WIDE = {0x8175: '\u201c', 0x8176: '\u201d', 0x8163: '\u2026', 0x815c: '\u2014', 0x8165: '\u2018', 0x8166: '\u2019',
        0x8145: '\u00b7'}
DIGITS = {0x824f + n: str(n) for n in range(10)}  # full-width digits: what the number code [num] draws


class Bdf:
    def __init__(self, path):
        self.glyphs = {}
        code = None
        rows = None
        for line in path.read_text(encoding='latin-1').splitlines():
            key, *rest = line.split() or ['']
            if key == 'ENCODING':
                code = int(rest[0])
            elif key == 'DWIDTH':
                advance = int(rest[0])
            elif key == 'BBX':
                box = tuple(map(int, rest))
            elif key == 'BITMAP':
                rows = []
            elif key == 'ENDCHAR':
                self.glyphs[code] = advance, box, rows
                rows = None
            elif rows is not None:
                rows.append((int(key, 16), 4 * len(key)))

    def cell(self, char, baseline, height):
        """(rows of 0/1 with the ink where the pen puts it, advance): the game ignores left bearings."""
        advance, (w, h, x, y), rows = self.glyphs[ord(char)]
        left = max(x, 0)
        advance += left - x
        top = baseline - y - h
        if rows and (top < 0 or top + h > height):
            raise ValueError(f'{char!r} needs rows {top}..{top + h} of {height}')
        out = [[0] * (left + w) for _ in range(height)]
        for n, (bits, size) in enumerate(rows):
            for k in range(w):
                out[top + n][left + k] = bits >> (size - 1 - k) & 1
        ink = max((k + 1 for r in out for k, on in enumerate(r) if on), default=0)
        return out, max(advance, ink)  # the page clear wipes each glyph's advance only


def glyphs(name, baseline, height, drawn_as):
    """{character code: (rows, advance)} of one English font. drawn_as swaps characters for another glyph."""
    bdf = Bdf(ROOT / f'fonts/{name}.bdf')
    chars = {**{c: chr(c) for c in range(0x21, 0x7f)}, **WIDE, **DIGITS}
    out = {code: bdf.cell(drawn_as.get(char, char), baseline, height) for code, char in chars.items()}
    out[0x20] = [[0] * SPACE], SPACE
    return out


@cache
def serif():
    return glyphs('timR14', 12, 16, {"'": '\u2019'})


@cache
def sans():
    # Helvetica 10's curly quotes are smudges: straight ones
    return glyphs('helvR10', 9, 11, {'\u201c': '"', '\u201d': '"', '\u2018': "'", '\u2019': "'"})


def edited(data, new, others):
    font = Font(data)
    for code, (rows, advance) in new.items():
        font.set(code, rows, advance)
    return font.subset({*new, *others})


def build(rom, others=()):
    """{path in the ROM: font file} with the English glyphs and the game's own for the character codes in others."""
    yoko = edited(rom.getFileByName('font/font_yoko.NFTR'), serif(), others)
    return {'font/font_yoko.NFTR': yoko, 'font/font_tate.NFTR': yoko,
            'font/sjisCode.NFTR': edited(rom.getFileByName('font/sjisCode.NFTR'), sans(), others)}


def main(argv):
    from PIL import Image
    if len(argv) != 1:
        raise SystemExit(__doc__)
    im = Image.new('RGB', (260, 200))
    lines = [bytes(range(a, min(a + 32, 0x7f))) for a in range(0x20, 0x7f, 32)]
    lines += [b'\x81\x75Quotes\x81\x76 it\'s\x81\x63 wait\x81\x5cno \x82\x4f\x82\x50\x82\x58 0123456789']
    y = 2
    for font in (serif(), sans()):
        for line in lines:
            x, i = 2, 0
            while i < len(line):
                size = 2 if line[i] >= 0x81 else 1
                rows, advance = font[int.from_bytes(line[i:i + size], 'big')]
                for dy, row in enumerate(rows):
                    for dx, on in enumerate(row):
                        if on and x + dx < im.width:
                            im.putpixel((x + dx, y + dy), (255, 255, 255))
                x += advance
                i += size
            y += 20
        y += 8
    im.resize((im.width * 4, im.height * 4), 0).save(argv[0])


if __name__ == '__main__':
    main(sys.argv[1:])
