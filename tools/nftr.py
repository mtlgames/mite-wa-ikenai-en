"""Read, edit and write the game's NFTR fonts (1 bpp cells, 3-byte CWDH rows).

    python -X utf8 tools/nftr.py sheet font_tate OUT.png        ASCII and a few kana, zoomed (from the dump)
    python -X utf8 tools/nftr.py sheet font_tate OUT.png --rom build/mitehaikenai_en.nds

The game advances the pen by the CWDH advance and ignores the left bearing, so glyphs sit at the left edge of their
cell. The font shares a 0x40000-byte heap with 36 bytes per character on screen: subset() makes the room.
"""
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class Font:
    def __init__(self, data):
        self.data = bytearray(data)
        if data[:4] != b'RTFN':
            raise ValueError('not an NFTR font')
        finf = struct.unpack_from('<H', data, 0x0c)[0]
        # FINF: type, line feed, default glyph u16, default width (3), encoding, then pointers past block headers
        glyph, width, cmap = struct.unpack_from('<III', data, finf + 0x10)
        self.finf = finf
        self.width, self.height, self.size = struct.unpack_from('<BBH', data, glyph)
        self.baseline, self.max_width, self.bpp = data[glyph + 4], data[glyph + 5], data[glyph + 6]
        self.rotation = data[glyph + 7]
        if self.bpp != 1:
            raise ValueError(f'{self.bpp} bpp font')
        self.glyphs = glyph + 8
        self.count = (struct.unpack_from('<I', data, glyph - 4)[0] - 16) // self.size
        first, last, following = struct.unpack_from('<HHI', data, width)
        if first or following:
            raise ValueError('more than one CWDH block')
        self.widths = width + 8
        self.last = last
        self.codes = {}
        while cmap:
            begin, end, kind, _, following = struct.unpack_from('<HHHHI', data, cmap)
            at = cmap + 12
            if kind == 0:
                start = struct.unpack_from('<H', data, at)[0]
                pairs = [(c, start + c - begin) for c in range(begin, end + 1)]
            elif kind == 1:
                pairs = list(zip(range(begin, end + 1), struct.unpack_from(f'<{end - begin + 1}H', data, at)))
            else:
                n = struct.unpack_from('<H', data, at)[0]
                pairs = [struct.unpack_from('<HH', data, at + 2 + 4 * k) for k in range(n)]
            for code, index in pairs:
                if index != 0xffff:
                    self.codes.setdefault(code, index)
            cmap = following

    def index(self, code):
        """Glyph index of a character code (int) or of one character (its cp932 code)."""
        if isinstance(code, str):
            code = int.from_bytes(code.encode('cp932'), 'big')
        return self.codes[code]

    def get(self, code):
        """(rows of 0/1, (left, width, advance))."""
        i = self.index(code)
        at = self.glyphs + i * self.size
        bits = int.from_bytes(self.data[at:at + self.size], 'big')
        total = self.size * 8
        rows = [[bits >> (total - 1 - (y * self.width + x)) & 1 for x in range(self.width)]
                for y in range(self.height)]
        w = self.widths + 3 * i
        return rows, struct.unpack_from('<bBb', self.data, w)

    def set(self, code, rows, advance):
        """Draw a glyph from rows (lists of 0/1, at most the cell) with its ink at the left; set its advance."""
        if len(rows) > self.height or any(len(r) > self.width for r in rows):
            raise ValueError(f'{code!r}: glyph larger than the {self.width}x{self.height} cell')
        bits, total = 0, self.size * 8
        for y, row in enumerate(rows):
            for x, on in enumerate(row):
                if on:
                    bits |= 1 << (total - 1 - (y * self.width + x))
        i = self.index(code)
        at = self.glyphs + i * self.size
        self.data[at:at + self.size] = bits.to_bytes(self.size, 'big')
        ink = max((x + 1 for r in rows for x, on in enumerate(r) if on), default=0)
        struct.pack_into('<bBb', self.data, self.widths + 3 * i, 0, ink, advance)

    def advance(self, code):
        return self.get(code)[1][2]

    def subset(self, codes):
        """The font file with these character codes only: one code/glyph pair map instead of the tables."""
        codes = sorted(set(codes) & set(self.codes))
        if not codes or codes[0] != 0x20:
            raise ValueError('glyph 0 is what a missing character draws: the subset needs the space')
        cells, widths, pairs = b'', b'', b''
        for n, code in enumerate(codes):
            i = self.codes[code]
            cells += self.data[self.glyphs + i * self.size:self.glyphs + (i + 1) * self.size]
            widths += self.data[self.widths + 3 * i:self.widths + 3 * i + 3]
            pairs += struct.pack('<HH', code, n)

        def block(magic, body):
            body += bytes(-len(body) % 4)
            return magic + struct.pack('<I', len(body) + 8) + body

        info = bytearray(self.data[self.finf:self.finf + 0x1c])
        glyph = block(b'PLGC', bytes(self.data[self.glyphs - 8:self.glyphs]) + cells)
        width = block(b'HDWC', struct.pack('<HHI', 0, len(codes) - 1, 0) + widths)
        cmap = block(b'PAMC', struct.pack('<HHHHIH', 0, 0xffff, 2, 0, 0, len(codes)) + pairs)
        at = 0x10 + len(info)
        struct.pack_into('<III', info, 0x10, at + 8, at + len(glyph) + 8, at + len(glyph) + len(width) + 8)
        struct.pack_into('<H', info, 0x0a, 0)
        body = bytes(info) + glyph + width + cmap
        return bytes(self.data[:8]) + struct.pack('<IHH', 0x10 + len(body), 0x10, 4) + body


def sheet(font, text, out, zoom=3, cols=32):
    from PIL import Image
    cw, ch = font.width + 2, font.height + 2
    im = Image.new('RGB', (cols * cw, (len(text) + cols - 1) // cols * ch), (40, 0, 40))
    for n, c in enumerate(text):
        try:
            rows, (_, _, adv) = font.get(c)
        except KeyError:
            continue
        ox, oy = n % cols * cw, n // cols * ch
        for y, row in enumerate(rows):
            for x, on in enumerate(row):
                im.putpixel((ox + x, oy + y), (255, 255, 255) if on else (0, 0, 90) if x < adv else (0, 0, 0))
    im.resize((im.width * zoom, im.height * zoom), 0).save(out)


def main(argv):
    import ndspy.rom
    if len(argv) < 3 or argv[0] != 'sheet':
        raise SystemExit(__doc__)
    path = argv[argv.index('--rom') + 1] if '--rom' in argv else ROOT / 'rom/Mite wa Ikenai.nds'
    font = Font(ndspy.rom.NintendoDSRom.fromFile(path).getFileByName(f'font/{argv[1]}.NFTR'))
    print(f'{argv[1]}: cell {font.width}x{font.height}, {font.count} glyphs, rotation {font.rotation}')
    text = ''.join(map(chr, range(0x20, 0x7f))) + ' ０１２３４５６７８９〇一二三「」“”‘’…―～♪・。、！？あア亜'
    sheet(font, text, argv[2])


if __name__ == '__main__':
    main(sys.argv[1:])
