"""A tile file (RGCN) as one indexed picture, and back: the graphics text is redrawn on these sheets.

    python -X utf8 tools/gfxsheet.py [ID ..]      e.g. mainlist_0053; writes work/gfx/sheets/<id>.png (default: all rows
                                                  of docs/re/graphics.md's redraw table)

A sheet has the file's own width in tiles; screens and cells keep pointing at the same tiles, so a redraw never
touches them. Palette of a 4 bpp sheet: the bank most of its cells or screen entries use (BANKS overrides it).
"""
import re
import struct
import sys
from functools import cache
from pathlib import Path

import ndspy.rom
import numpy as np
from PIL import Image

import gfxdump
from packfile import Archive

ROOT = Path(__file__).resolve().parents[1]
ROM = ROOT / 'rom/Mite wa Ikenai.nds'
SHEETS = ROOT / 'work/gfx/sheets'
SURVEY = ROOT / 'docs/re/graphics.md'
BANKS = {'mainlist_0053': 15}  # sheet id: palette bank, where the first one is wrong
# Text laid over a dialog: sheet id: its screen, the entry *before* the tiles. The screen fills the space around the
# text with tiles that are blank only in the Japanese.
OVERLAYS = {'mainlist_0064': 63, 'mainlist_0067': 66, 'mainlist_0070': 69,
            'mainlist_0113': 112, 'mainlist_0116': 115, 'mainlist_0119': 118}


@cache
def archive(name):
    rom = ndspy.rom.NintendoDSRom.fromFile(ROM)
    return Archive(rom.getFileByName(f'packfile/{name}.dat'))


def entry(sheet):
    name, n = sheet.rsplit('_', 1)
    return archive(name)[int(n)]


def shape(data):
    """(width in tiles, 8 bpp?, linear?, offset and size of the pixels)."""
    w = struct.unpack_from('<H', data, 0x1a)[0]
    g = gfxdump.tiles(data)
    size, off = struct.unpack_from('<II', data, 0x28)
    return 32 if w in (0, 0xffff) else w, g['bpp8'], g['linear'] and w not in (0, 0xffff), 0x18 + off, size


def sheet_height(data):
    """Pixels, rounded up to whole tile rows."""
    w, bpp8, _, _, size = shape(data)
    return -(-size * (1 if bpp8 else 2) // (w * 64)) * 8


def to_image(data, colours, bank=0):
    """The sheet as a P-mode image; colours: gfxdump.palette()'s list."""
    w, bpp8, linear, at, size = shape(data)
    raw = data[at:at + size]
    px = bytes(raw) if bpp8 else bytes(n for c in raw for n in (c & 15, c >> 4))
    width = w * 8
    height = sheet_height(data)
    px += bytes(width * height - len(px))  # the last tile row may be short
    if not linear:
        px = np.frombuffer(px, np.uint8).reshape(height // 8, w, 8, 8).swapaxes(1, 2).tobytes()
    im = Image.frombytes('P', (width, height), px[:width * height])
    first = 0 if bpp8 else bank * 16
    im.putpalette([v for c in colours[first:first + (256 if bpp8 else 16)] for v in c])
    return im


def from_image(data, im):
    """data with its pixels replaced by the P-mode sheet im; size, header and layout stay."""
    w, bpp8, linear, at, size = shape(data)
    width = w * 8
    height = sheet_height(data)
    if im.mode != 'P' or im.size != (width, height):
        raise ValueError(f'sheet is {im.mode} {im.size}, the file needs P {(width, height)}')
    px = im.tobytes()
    if max(px) > (255 if bpp8 else 15):
        raise ValueError('colour index above 15 on a 4 bpp sheet')
    if not linear:
        px = np.frombuffer(px, np.uint8).reshape(height // 8, 8, w, 8).swapaxes(1, 2).tobytes()
    raw = (px if bpp8 else bytes(a | b << 4 for a, b in zip(px[::2], px[1::2])))[:size]
    return data[:at] + raw + data[at + len(raw):]


def index():
    """{sheet id: (palette entry, screen or cell entry or None)} from gfxdump's index."""
    out = {}
    for line in (ROOT / 'work/gfx/dump/index.tsv').read_text(encoding='utf-8').splitlines():
        png, _, pal, scr = line.split('\t')
        out[png[:-4]] = (int(pal) if pal.isdigit() else None, int(scr) if scr.isdigit() else None)
    return out


def survey():
    """The sheet ids of the survey's redraw table."""
    ids = []
    table = SURVEY.read_text(encoding='utf-8').split('## Must be redrawn')[1].split('\n## ')[0]
    for name, numbers in re.findall(r'^\| (mainlist|evt_imglist) ([\d, ]+) \|', table, re.M):
        ids += [f'{name}_{int(n):04d}' for n in numbers.split(',')]
    return ids


def overlay_screen(screen, data):
    """screen (RCSN, 32x32) with every cell outside the text's own place on it pointing at a tile blank in data.

    A row of tiles belongs where the screen shows its longest unbroken run; the other cells are filling.
    """
    w, bpp8, _, at, size = shape(data)
    tile = 64 if bpp8 else 32
    inked = {i for i in range(size // tile) if any(data[at + i * tile:at + (i + 1) * tile])}
    blank = next(i for i in range(size // tile) if i not in inked)
    cells = np.frombuffer(screen, '<u2', 1024, 0x24).copy()
    number = (cells & 0x3ff).tolist()
    runs = {}  # row of tiles: its longest run of cells
    start = 0
    for i in range(1, 1025):
        if i == 1024 or i % 32 == 0 or number[i] != number[i - 1] + 1 or number[i] % w == 0:
            row = number[start] // w
            if i - start > len(runs.get(row, ())):
                runs[row] = range(start, i)
            start = i
    home = [i for run in runs.values() for i in run]
    if lost := inked - {number[i] for i in home}:
        raise ValueError(f'text in tiles the screen does not show: {sorted(lost)}')
    filling = np.ones(1024, bool)
    filling[home] = False
    cells[filling] = cells[filling] & 0xfc00 | blank
    return screen[:0x24] + cells.tobytes() + screen[0x24 + 2048:]


@cache
def redrawn():
    """{archive: {entry: data}} of every picture in gfx/ and the screens around them, for the build."""
    out = {}
    for path in sorted((ROOT / 'gfx').glob('*.png')):
        name, n = path.stem.rsplit('_', 1)
        data = from_image(entry(path.stem), Image.open(path))
        out.setdefault(name, {})[int(n)] = data
        if screen := OVERLAYS.get(path.stem):
            out[name][screen] = overlay_screen(archive(name)[screen], data)
    return out


def export(sheet):
    name = sheet.rsplit('_', 1)[0]
    pal = index()[sheet][0]
    im = to_image(entry(sheet), gfxdump.palette(archive(name)[pal]), BANKS.get(sheet, 0))
    SHEETS.mkdir(parents=True, exist_ok=True)
    im.save(SHEETS / f'{sheet}.png')
    return im


if __name__ == '__main__':
    for s in sys.argv[1:] or survey():
        print(s, export(s).size)
