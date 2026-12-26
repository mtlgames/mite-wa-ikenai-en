"""Review sheets from a coverage run (tools/cover.py) and a scene tour (tools/tour.py), for qa_gate.py and vqa.py.

    python -X utf8 tools/qa_sheets.py work/qa/cover work/qa/tour/text                      labelled pages of text
    python -X utf8 tools/qa_sheets.py --scenes work/qa/scenes work/qa/tour/scenes          whole frames, two a sheet

Text: the message box and choices as crops, the top screen's pages whole, both twice their size and in script order, each
under its string id and page number. Pictures that are the same are shown once.
"""
import argparse
import hashlib
import io
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from PIL import Image, ImageDraw

LOWER = 192
BOX = (0, LOWER + 126, 256, LOWER + 192)  # the message box
CHOICE = (0, LOWER + 20, 256, LOWER + 125)
TOP = (0, 0, 256, 192)
CAPTION = 12
# kind: crop, columns, rows
LAYOUT = {'box': (BOX, 3, 8), 'choice': (CHOICE, 3, 4), 'top': (TOP, 3, 3)}


def pages(cover):
    """{kind: [(caption, png)]} in script order, equal pictures once."""
    rows = []
    for line in (cover / 'pages.tsv').read_text(encoding='utf-8').splitlines():
        scene, shot, ident, page = line.split('\t')
        if shot:
            rows.append((ident, int(page), scene, cover / scene / f'{shot}.png'))
    out, seen = {k: [] for k in LAYOUT}, set()
    for ident, page, scene, path in sorted(rows):
        kind = 'box' if ident.startswith('ev') else 'choice' if ident.startswith('ch') else 'top'
        with Image.open(path) as im:
            tile = im.convert('RGB').crop(LAYOUT[kind][0])
        digest = hashlib.sha1(tile.tobytes()).digest()
        if digest not in seen:
            seen.add(digest)
            out[kind].append((f'{ident}  page {page}  ({scene})', path))
    return out


def sheet(job):
    path, tiles, crop, cols, zoom = job
    w, h = zoom * (crop[2] - crop[0]), zoom * (crop[3] - crop[1])
    rows = -(-len(tiles) // cols)
    out = Image.new('RGB', (cols * (w + 6), rows * (h + CAPTION + 6)), (70, 70, 110))
    draw = ImageDraw.Draw(out)
    for k, (caption, shot) in enumerate(tiles):
        x, y = k % cols * (w + 6), k // cols * (h + CAPTION + 6)
        with Image.open(shot) as im:
            tile = im.convert('RGB').crop(crop)
        out.paste(tile.resize((w, h), Image.NEAREST), (x, y + CAPTION))
        draw.text((x + 2, y), caption, fill=(255, 255, 0))
    data = io.BytesIO()
    out.save(data, 'PNG')
    changed = not path.exists() or path.read_bytes() != data.getvalue()
    path.write_bytes(data.getvalue())  # always: qa_gate.py tells by the time which build a sheet shows
    return changed


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('src')
    ap.add_argument('out')
    ap.add_argument('--scenes', action='store_true', help="SRC is a tour.py folder of <scene>.png frames")
    args = ap.parse_args()
    src, out = Path(args.src), Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    jobs = []
    if args.scenes:
        shots = sorted(p for p in src.glob('*.png') if not p.name.startswith('sheet'))
        for k in range(0, len(shots), 2):  # two: a reviewer sees the sheet beside the original's
            group = shots[k:k + 2]
            jobs.append((out / f'scene_{k // 2:03d}.png', [(p.stem, p) for p in group], (0, 0, 256, 384), 2, 2))
    else:
        for kind, tiles in pages(src).items():
            crop, cols, rows = LAYOUT[kind]
            size = cols * rows
            jobs += [(out / f'{kind}_{k // size:03d}.png', tiles[k:k + size], crop, cols, 2)
                     for k in range(0, len(tiles), size)]
    with ProcessPoolExecutor(8) as pool:
        changed = sum(pool.map(sheet, jobs))
    stale = set(out.glob('*.png')) - {job[0] for job in jobs}
    for path in stale:  # sheets of an earlier run with more pages
        path.unlink()
    print(f'{len(jobs)} sheets in {out}, {changed} changed')


if __name__ == '__main__':
    main()
