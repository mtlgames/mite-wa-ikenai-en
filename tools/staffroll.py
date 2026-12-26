"""The staff roll: mainlist 144-148, small bitmaps (blood and drawn text) placed on one tall picture.

    python -X utf8 tools/staffroll.py [--en]    writes work/gfx/staffroll_<n>.png (the roll in columns, each text
                                                bitmap numbered); --en: as the build draws it

144: u32 count, u32 colours, then each bitmap's size in bytes. 145: the 15 colours. 146: the pixels, one byte each,
0 = clear. 147: x, y, width, height (u32) of each. 148: its first and last row + 1 (u32).
The code (staffCredit.c, 0x201e1xx) copies the tables to the heap and draws the bitmaps that touch the screen.
"""
import struct
import sys
from pathlib import Path

import numpy as np

import fonts
import gfxsheet

ROOT = Path(__file__).resolve().parents[1]
HEAD, COLOURS, PIXELS, RECTS, ROWS = 144, 145, 146, 147, 148


def read(archive=None):
    """[(x, y, picture as a 2-D array)] in the game's order."""
    a = archive or gfxsheet.archive('mainlist')
    count, _ = struct.unpack_from('<II', a[HEAD])
    sizes = struct.unpack_from(f'<{count}I', a[HEAD], 8)
    out, at = [], 0
    for i, size in enumerate(sizes):
        x, y, w, h = struct.unpack_from('<IIII', a[RECTS], i * 16)
        assert size == w * h and struct.unpack_from('<II', a[ROWS], i * 8) == (y, y + h - 1), i
        out.append((x, y, np.frombuffer(a[PIXELS], np.uint8, size, at).reshape(h, w)))
        at += size
    assert at == len(a[PIXELS])
    return out


def write(items):
    """{entry: data} for the roll made of items; the colours stay."""
    a = gfxsheet.archive('mainlist')
    head = struct.pack('<II', len(items), struct.unpack_from('<II', a[HEAD])[1])
    head += b''.join(struct.pack('<I', p.size) for _, _, p in items)
    return {HEAD: head, PIXELS: b''.join(p.tobytes() for _, _, p in items),
            RECTS: b''.join(struct.pack('<IIII', x, y, p.shape[1], p.shape[0]) for x, y, p in items),
            ROWS: b''.join(struct.pack('<II', y, y + p.shape[0] - 1) for _, y, p in items)}


# bitmap number: English. The names' characters were matched against the game's own brush font; readings are the usual
# Hepburn ones (docs/decisions.md D19).
ROLES = {1: 'Producer', 5: 'Product Manager', 10: 'Director', 14: 'Planners', 23: 'Programmers', 32: 'Graphic Designers',
         40: 'Visual Work', 44: 'Sound Designer', 48: 'Narration', 51: 'Debuggers', 63: 'Special Thanks',
         213: "Voices You Mustn't Hear", 221: 'Sales', 226: 'Planning & Development', 230: 'Production & Publishing'}
NAMES = {2: 'Junichi Kimura', 7: 'Takumi Sakamoto', 11: 'Kazunori Sakai', 16: 'Ryuta Taniya', 18: 'Tetsuo Motoyama',
         19: 'Masamichi Hashimoto', 20: 'Yukio Nanami', 24: 'Hiroyuki Ichikawa', 25: 'Kaoru Shimada',
         27: 'Keitaro Yamamoto', 28: 'Haibin Gong', 29: 'Soji Watahashi', 33: 'Akiko Miura', 35: 'Tamami Aoyama',
         36: 'Junya Hayashi', 37: 'Ai Keira', 41: 'Eri Nishimura', 45: 'Chihiro Arisaka', 49: 'Ryoei',
         53: 'Yusuke Nabeshima', 54: 'Koichi Ishibashi', 56: 'Hokuto Ushijima', 57: 'Kyohei Nakagawa',
         58: 'Tatsuki Fukami', 59: 'Kazuya Fukuda', 60: 'Seiichi Masaki', 64: 'Nana Natsume', 66: 'Giant Shirota',
         67: 'Weekly Famitsu Editorial Team', 69: 'Faith, Inc.', 70: 'Kenichi Kato', 71: 'Yusuke Muranaka',
         73: 'BABYsue Design System', 74: 'Real Grace', 75: 'Tsuyoshi Setoguchi', 77: 'Theta Mizonokuchi',
         78: 'Manager Utsumi', 82: 'Yuji Matsutake', 83: 'Yusuke Sato', 84: 'Koichi Kageyama', 85: 'Eisai Hirata',
         87: 'Masaya Kiriyama', 88: 'Shunsaku Usui', 90: 'Sayaka Honda', 91: 'Akihisa Koyama', 92: 'Noriko Murayama',
         96: 'Nintendo Co., Ltd.', 214: 'Aiko', 215: 'Taekuzu Misu', 216: 'Wataru Kawauchi', 217: 'Misaki Takizawa',
         218: 'Kaori Kisugi', 222: 'Toshihiro Onuki', 227: 'Studio Trico Co., Ltd.', 231: 'Dimple Co., Ltd.'}
# The submitters in the roll's order: prefecture letter + initials. (Many differ from the photo titles in the original.)
SUBMITTERS = '''
FSY OAT SMM FKS ADO KMY YTE IRO KRW HAN CKY SKN ENM NYS TDW GKF YSY GWS HKM OMI TKA OHY KSC YKU TST HHW KTM NYH KKZ HAS
SMA SNA HAW YHN NSK FUH TKR MTO TMK KFM TJS KKK KMH AKU TKG YTU AYN NRM HYE ISI KJA SIS TKE KKI HSW YHC SKW NJS HKI CYK
SSI NAB KSK STA TNW SSS KEW YKI TSE KTY TGS SKA AUO HIH HKU KRU SRS OHF HSY FUM NKU TTE MYO WEK HAI KYH AYB AYH YTI TTA
TUK TKE TUA TTA TAY TRT TKM TSA'''.split()
ROLE, NAME = 13, 14  # colour numbers
HEIGHT = 19
MIDDLE, COLUMNS, GAP = 128, (67, 189), 16


def line(text, colour):
    """One line of the top screen's font, HEIGHT rows: the game leaves out a bitmap's last rows, so they are blank."""
    glyphs = fonts.serif()
    out, x = np.zeros((HEIGHT, 400), np.uint8), 0
    for c in text:
        rows, advance = glyphs[ord(c)]
        for y, row in enumerate(rows):
            for dx, on in enumerate(row):
                if on:
                    out[y, x + dx] = colour
        x += advance
    xs = np.nonzero(out)[1]
    return out[:, xs.min():xs.max() + 1]


def english():
    """The roll's bitmaps with every text in English, in the same order and at the same height."""
    items = read()
    text = {i: (t, ROLE) for i, t in ROLES.items()} | {i: (t, NAME) for i, t in NAMES.items()}
    lists = [i for i, (_, _, p) in enumerate(items) if 99 < i < 209 and p.shape == (16, 64)]
    if len(lists) != len(SUBMITTERS):
        raise ValueError(f'{len(lists)} submitter lines, {len(SUBMITTERS)} in English')
    text |= {i: (f'{s[1]}.{s[2]}., {s[0]} Prefecture', NAME) for i, s in zip(lists, SUBMITTERS)}
    drawn = {i: line(*t) for i, t in text.items()}
    left = {}
    for i, p in drawn.items():
        x, y, _ = items[i]
        if i in lists:
            left[i] = COLUMNS[x > 100] - p.shape[1] // 2
            continue
        row = sorted((j for j in drawn if j not in lists and items[j][1] == y), key=lambda j: items[j][0])
        width = sum(drawn[j].shape[1] for j in row) + GAP * (len(row) - 1)
        before = sum(drawn[j].shape[1] + GAP for j in row[:row.index(i)])
        left[i] = MIDDLE - width // 2 + before
    left[71] = left[70]  # a second name of the same company, under the first
    out = [(left[i], y - (4 if i in ROLES else 0), drawn[i]) if i in drawn else (x, y, p.copy())
           for i, (x, y, p) in enumerate(items)]
    for i in drawn:  # bitmaps are drawn whole, clear pixels too: where a text meets a spot, both show text over spot
        for j in set(range(len(out))) - set(drawn):
            (x, y, p), (u, v, q) = out[i], out[j]
            x0, x1 = max(x, u), min(x + p.shape[1], u + q.shape[1])
            y0, y1 = max(y, v), min(y + p.shape[0], v + q.shape[0])
            if x0 < x1 and y0 < y1:
                a, b = p[y0 - y:y1 - y, x0 - x:x1 - x], q[y0 - v:y1 - v, x0 - u:x1 - u]
                a[:] = b[:] = np.where(np.isin(a, (ROLE, NAME)), a, b)
    return out


def colours():
    raw = struct.unpack('<15H', gfxsheet.archive('mainlist')[COLOURS])
    return np.array([(0, 0, 0)] + [tuple((c >> s & 31) * 255 // 31 for s in (0, 5, 10)) for c in raw], np.uint8)


def picture(items):
    height = max(y + p.shape[0] for _, y, p in items)
    px = np.zeros((height, 256 + 64), np.uint8)
    for x, y, p in items:
        view = px[y:y + p.shape[0], x:x + p.shape[1]]
        view[p > 0] = p[p > 0]
    return px


def main():
    from PIL import Image, ImageDraw
    items = english() if '--en' in sys.argv else read()
    px = picture(items)
    im = Image.fromarray(colours()[px])
    draw = ImageDraw.Draw(im)
    for i, (x, y, p) in enumerate(items):
        if p.shape[1] > 40 or p.shape[0] < 16:
            draw.text((258, y), f'{i} {p.shape[1]}x{p.shape[0]}', fill=(255, 255, 0))
    column = 700
    for n, top in enumerate(range(0, im.height, column * 4)):
        sheet = Image.new('RGB', (330 * 4, column))
        for k in range(4):
            sheet.paste(im.crop((0, top + k * column, 320, top + (k + 1) * column)), (330 * k, 0))
        sheet.save(ROOT / f'work/gfx/staffroll_{n}.png')
        print(ROOT / f'work/gfx/staffroll_{n}.png')
    print(len(items), 'bitmaps, height', im.height)


if __name__ == '__main__':
    sys.exit(main())
