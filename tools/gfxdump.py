"""Render the game's 2D graphics to PNG for the graphics-text survey: screens (NCSR), cells (NCER) or raw tiles.

    python -X utf8 tools/gfxdump.py [--out work/gfx/dump]

Reads rom/ through dat.py's packfile format. Writes <out>/<archive>_<tile index>.png and index.tsv
(png, tile entry, palette entry, screen/cell entry), plus contact sheets sheet_<archive>_<n>.png.
"""
import argparse
import struct
from pathlib import Path

import ndspy.rom
from PIL import Image, ImageDraw

from packfile import read_packfile

ROOT = Path(__file__).resolve().parents[1]
OBJ_SIZES = [[(8, 8), (16, 16), (32, 32), (64, 64)], [(16, 8), (32, 8), (32, 16), (64, 32)],
             [(8, 16), (8, 32), (16, 32), (32, 64)]]


def palette(b):
    size, off = struct.unpack_from('<II', b, 0x20)
    data = b[0x18 + off:0x18 + off + size] or b[0x28:]
    cols = []
    for i in range(len(data) // 2):
        v = struct.unpack_from('<H', data, i * 2)[0]
        cols.append(tuple((v >> s & 31) * 255 // 31 for s in (0, 5, 10)))
    return cols


def tiles(b):
    h, w, depth = struct.unpack_from('<HHI', b, 0x18)
    linear = struct.unpack_from('<I', b, 0x24)[0] & 0xff
    size, off = struct.unpack_from('<II', b, 0x28)
    data = b[0x18 + off:0x18 + off + size]
    bpp8 = depth == 4
    px = list(data) if bpp8 else [n for c in data for n in (c & 15, c >> 4)]
    if linear and w not in (0, 0xffff):  # bitmap rows: cut into 8x8 tiles so screens and cells can address them
        stride = w * 8
        px = [px[(ty * 8 + y) * stride + tx * 8 + x]
              for ty in range(len(px) // stride // 8) for tx in range(w) for y in range(8) for x in range(8)]
    return dict(px=px, bpp8=bpp8, linear=bool(linear), w=w, h=h)


def paint(img, x, y, idx, pal, bank):
    if idx:
        c = pal[(bank * 16 + idx) % len(pal)] if pal else (idx * 16,) * 3
        if 0 <= x < img.width and 0 <= y < img.height:
            img.putpixel((x, y), c)


def draw_tile(img, g, n, ox, oy, pal, bank=0, hf=False, vf=False):
    px = g['px'][n * 64:n * 64 + 64]
    for i, idx in enumerate(px):
        x, y = i % 8, i // 8
        paint(img, ox + (7 - x if hf else x), oy + (7 - y if vf else y), idx, pal, 0 if g['bpp8'] else bank)


def bg(colour, w, h):
    return Image.new('RGB', (w, h), colour)


def render_screen(g, pal, s):
    w, h = struct.unpack_from('<HH', s, 0x18)
    size = struct.unpack_from('<I', s, 0x20)[0]
    data = s[0x24:0x24 + size]
    img = bg((40, 0, 40), w, h)
    cols = w // 8
    for i in range(len(data) // 2):
        v = struct.unpack_from('<H', data, i * 2)[0]
        if w > 256:  # 32x32 screen blocks side by side
            block, r = divmod(i, 1024)
            x, y = (block % (w // 256)) * 32 + r % 32, (block // (w // 256)) * 32 + r // 32
        else:
            x, y = i % cols, i // cols
        draw_tile(img, g, v & 0x3ff, x * 8, y * 8, pal, v >> 12, bool(v & 0x400), bool(v & 0x800))
    return img


def render_cells(g, pal, c):
    n, attr, off = struct.unpack_from('<HHI', c, 0x18)
    mapping = struct.unpack_from('<I', c, 0x20)[0]
    esize = 16 if attr & 1 else 8
    base = 0x18 + off
    oam0 = base + n * esize
    cells = []
    for k in range(n):
        na, _, o = struct.unpack_from('<HHI', c, base + k * esize)
        objs = []
        for j in range(na):
            a0, a1, a2 = struct.unpack_from('<HHH', c, oam0 + o + j * 6)
            shape, size = a0 >> 14, a1 >> 14
            ow, oh = OBJ_SIZES[shape % 3][size]
            y = (a0 & 0xff) - (256 if a0 & 0x80 else 0)
            x = (a1 & 0x1ff) - (512 if a1 & 0x100 else 0)
            bpp8 = bool(a0 & 0x2000)
            tile = (a2 & 0x3ff)
            objs.append((x, y, ow, oh, tile, a2 >> 12, bool(a1 & 0x1000), bool(a1 & 0x2000), bpp8))
        if objs:
            x0 = min(o[0] for o in objs)
            y0 = min(o[1] for o in objs)
            x1 = max(o[0] + o[2] for o in objs)
            y1 = max(o[1] + o[3] for o in objs)
            img = bg((0, 60, 60), x1 - x0, y1 - y0)
            for x, y, ow, oh, tile, bank, hf, vf, bpp8 in reversed(objs):
                sub = Image.new('RGB', (ow, oh), (0, 60, 60))
                start = (tile << mapping) if mapping < 4 else tile
                if g['bpp8']:
                    start //= 2
                for ty in range(oh // 8):
                    for tx in range(ow // 8):
                        t = start + (ty * (ow // 8) + tx if mapping < 4 else ty * 32 + tx)
                        draw_tile(sub, g, t, tx * 8, ty * 8, pal, bank)
                if hf:
                    sub = sub.transpose(Image.FLIP_LEFT_RIGHT)
                if vf:
                    sub = sub.transpose(Image.FLIP_TOP_BOTTOM)
                img.paste(sub, (x - x0, y - y0))
            cells.append(img)
    if not cells:
        return None
    width = 512
    x = y = rowh = 0
    pos = []
    for im in cells:
        if x + im.width > width and x:
            x, y, rowh = 0, y + rowh + 2, 0
        pos.append((x, y))
        x += im.width + 2
        rowh = max(rowh, im.height)
    out = bg((90, 90, 90), max(width, max(i.width for i in cells)), y + rowh)
    for im, p in zip(cells, pos):
        out.paste(im, p)
    return out


def render_raw(g, pal):
    total = len(g['px']) // 64
    cols = g['w'] if g['w'] not in (0, 0xffff) else 32
    img = bg((40, 0, 40), cols * 8, max(8, (total + cols - 1) // cols * 8))
    for t in range(total):
        draw_tile(img, g, t, t % cols * 8, t // cols * 8, pal)
    return img


def kind(b):
    return {b'RGCN': 'G', b'RLCN': 'P', b'RCSN': 'S', b'RECN': 'C'}.get(b[:4])


def nearest(entries, i, k, reach=6):
    for d in range(1, reach):
        for j in (i + d, i - d):
            if 0 <= j < len(entries) and kind(entries[j]) == k:
                return j
    return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', default=str(ROOT / 'work/gfx/dump'))
    a = ap.parse_args()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    rom = ndspy.rom.NintendoDSRom.fromFile(ROOT / 'rom/Mite wa Ikenai.nds')
    index = []
    for fid, data in enumerate(rom.files):
        name = rom.filenames.filenameOf(fid)
        if not name.endswith('.dat'):
            continue
        arc = Path(name).stem
        entries = read_packfile(data)
        done = []
        for i, b in enumerate(entries):
            if kind(b) != 'G':
                continue
            g = tiles(b)
            p = nearest(entries, i, 'P')
            pal = palette(entries[p]) if p is not None else []
            # a screen or cell file belongs to the tiles just before it (G [P] S / G C A P)
            link = None
            for j in range(i + 1, min(i + 4, len(entries))):
                k = kind(entries[j])
                if k == 'G':
                    break
                if k in ('S', 'C'):
                    link = j
                    break
            try:
                if link is None:
                    img = render_raw(g, pal)
                elif kind(entries[link]) == 'S':
                    img = render_screen(g, pal, entries[link])
                else:
                    img = render_cells(g, pal, entries[link]) or render_raw(g, pal)
            except Exception as e:  # report and keep going: the index shows what was skipped
                index.append((f'{arc} {i}', 'ERROR', repr(e)))
                continue
            fn = f'{arc}_{i:04d}.png'
            img.save(out / fn)
            index.append((fn, str(i), str(p), str(link)))
            done.append((fn, img))
        sheet(out, arc, done)
    (out / 'index.tsv').write_text('\n'.join('\t'.join(r) for r in index) + '\n', encoding='utf-8')
    print(len(index), 'images,', sum(r[1] == 'ERROR' for r in index), 'errors')


def sheet(out, arc, done):
    """Contact sheets, four 256-wide columns, pages at most 1600 px tall."""
    cols, cw, limit = 4, 258, 1600
    heights, page, items = [0] * cols, 0, []

    def flush():
        nonlocal page, items, heights
        if items:
            im = Image.new('RGB', (cols * cw, max(heights)), (128, 128, 128))
            d = ImageDraw.Draw(im)
            for x, y, label, thumb in items:
                d.text((x + 1, y), label, fill=(255, 255, 0))
                im.paste(thumb, (x, y + 11))
            im.save(out / f'sheet_{arc}_{page}.png')
            page += 1
        items, heights = [], [0] * cols

    for fn, img in done:
        thumb = img
        if thumb.width > 256:
            thumb = img.resize((256, max(1, img.height * 256 // img.width)))
        if thumb.height > 400:
            thumb = thumb.crop((0, 0, thumb.width, 400))
        c = heights.index(min(heights))
        if heights[c] + thumb.height + 13 > limit:
            flush()
            c = 0
        items.append((c * cw, heights[c], fn.rsplit('_', 1)[1][:-4], thumb))
        heights[c] += thumb.height + 13
    flush()


if __name__ == '__main__':
    main()
