"""The width gate (phase 5): every text box proven in the game, and every English line inside it.

    python -X utf8 tools/boxcheck.py            about a minute
    python -X utf8 tools/boxcheck.py --no-emu   the lint half only (after the shots exist)

1. Builds the marker, torture and stress ROMs (tools/marker.py) and warps to one scene per box, plus the largest
   event blocks at 2.5 times their Japanese size.
2. Renders the string each box should show from the font tables and wants those pixels, white, at the box's place in
   the emulator's frame (work/qa/shots/box_<group>.png). The strings fill the box to its last pixels, so this proves
   the measured limits in tools/layout.py.
3. Runs tools/layout.py's limits over the script's English, and the skill's boxes.py over docs/boxes.tsv.
"""
import re
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import fonts
import insert
import layout
import marker
import textfmt
from skill import SKILL

ROOT = Path(__file__).resolve().parents[1]
SHOTS = ROOT / 'work/qa/shots'
OUT = ROOT / 'work/qa/boxcheck'
LOWER = 192  # the lower screen starts here in a frame
TOP = (8, 10)

# group: scene, frames, [(entry id or text, pen x, y)]
BOXES = {
    'story': ('ev8', 600, [('ev0009.02', 25, LOWER + 135)]),
    'choice_2': ('choice58', 900, [('ch0058.00', 20, LOWER + 45), ('ch0058.02', 20, LOWER + 75)]),
    'choice_3': ('edt:570:0', 900, [('ch0570.00', 20, LOWER + 30), ('ch0570.05', 20, LOWER + 60),
                                    ('ch0570.09', 20, LOWER + 90)]),
    'photo_title': ('photo_title', 200, [('m44.000', *TOP)]),
    'photo_list': ('photolist', 600, [(f'title:m44.{n:03d}', 80, LOWER + 36 + 24 * n) for n in range(5)]),
    'photo_story': ('photo_story', 1500, [('m45.000', *TOP)]),
    'photo_after': ('photo_solved', 1500, [('m47.000', *TOP)]),
    'whisper': ('photo_whisper', 900, [('m46.000', *TOP)]),
    'map': ('place0', 1500, [('m48.000', *TOP)]),
    'howto': ('tutorial', 900, [('m50.001', *TOP)]),
    'intro': ('story_intro', 900, [('m51.000', *TOP)]),
    'ending': ('photo_congrats', 530, [('m49.000', *TOP)]),
    'curse': ('photo_congrats', 1020, [('m49.004', TOP[0], TOP[1] + 90)]),
    'next': ('photo_end', 900, [('a9.2045e14', *TOP), ('m44.000', *TOP)]),
    'time_up': ('time_up', 300, [('a9.2045dc0', None, 64)]),
}
STRESS = {'ev206': 900, 'ev388': 900, 'ev974': 900, 'ev1984': 900, 'photo_story': 2000, 'place5': 2000}
TORTURE = {'ev8': ('ev0009.02', 600, 25, LOWER + 135), 'place0': ('m48.000', 1000, *TOP)}


def pixels(text, font, x, y):
    """[(x, y)] of the ink of a string's first page, as the game draws it."""
    glyphs = getattr(fonts, font)()
    pitch = 18 if font == 'serif' else 17
    out, left = [], x
    data = layout.encode(re.split(r'\[(?:p|wc2?|clr)\]', text.replace('[x00]', ''))[0].replace('[num]', '1'))
    for kind, *rest in textfmt.tokens(data):
        if kind == 'code':
            code, arg = rest
            if code == 0x04:
                x, y = left, y + pitch
            else:
                x += {0x01: arg[0] if arg else 0, 0x02: fonts.SPACE, 0x03: 10}.get(code, 0)
            continue
        rows, advance = glyphs[int.from_bytes(rest[0], 'big')]
        out += [(x + dx, y + dy) for dy, row in enumerate(rows) for dx, on in enumerate(row) if on]
        x += advance
    return out


def run(command):
    # stdin=DEVNULL: a harness may start this without a valid stdin handle, which breaks Popen here and in emu.py
    done = subprocess.run([sys.executable, '-X', 'utf8', *map(str, command)], cwd=ROOT, capture_output=True, text=True,
                          encoding='utf-8', errors='replace', stdin=subprocess.DEVNULL)
    return done.returncode, (done.stdout + done.stderr).strip()


def warp(job):
    rom, label, scene, frames = job
    out = OUT / label
    shutil.rmtree(out, ignore_errors=True)  # a shot of an earlier run must not pass
    if scene.startswith('edt:'):
        code, text = run(['tools/debug/view.py', rom, scene, '--out', out, '--frames', frames])
        shot = out / scene.replace(':', '_') / 'final.png'
        return label, shot if code == 0 else None, text[-200:]
    code, text = run([Path(SKILL) / 'scripts/emu.py', rom, '--out', out, '--script', 'tools/debug/warp.lua', '--var',
                      f"SCENE='{scene}'", '--frames', frames, '--smoke'])
    log = out / 'log.txt'
    reached = log.exists() and '\nREACHED ' in '\n' + log.read_text(errors='replace')
    return label, out / 'final.png' if code == 0 and reached else None, text[-200:]


def missing(shot, expected, colours=((255, 255, 255),)):
    """Ink pixels of the expected text that the frame does not show."""
    from PIL import Image
    frame = Image.open(shot).convert('RGB')
    return [p for p in expected if p[0] >= 256 or p[1] >= 384 or frame.getpixel(p) not in colours]


def in_game():
    for path in (SHOTS, OUT):
        path.mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(3) as pool:
        for code, text in pool.map(run, (['tools/marker.py'], ['tools/marker.py', '--torture'],
                                         ['tools/marker.py', '--stress'])):
            if code:
                raise SystemExit(text)
    jobs = [('build/marker.nds', g, scene, frames) for g, (scene, frames, _) in BOXES.items()]
    jobs += [('build/stress.nds', f'stress_{s}', s, n) for s, n in STRESS.items()]
    jobs += [('build/torture.nds', f'torture_{s}', s, row[1]) for s, row in TORTURE.items()]
    with ThreadPoolExecutor(8) as pool:  # emu.py holds the machine-wide limit
        shots = {label: (shot, why) for label, shot, why in pool.map(warp, jobs)}

    script = insert.script()
    slots = {slot: e for e in script for slot in e['slots']}
    bad = [f'{label}: no shot: {why}' for label, (shot, why) in shots.items() if shot is None]

    def compare(label, name, x, y, make, colours=((255, 255, 255),)):
        entry = slots[name.removeprefix('title:')]
        text = make(entry)
        if name.startswith('title:'):
            text = re.search('\u201c(.*?)\u201d', text)[1]
        elif entry['box'] in layout.BOXES:
            text = layout.render(text, entry['box'])
        font = 'sans' if entry['box'] in ('story', 'choice') else 'serif'
        x = (256 - layout.width(text, font)) // 2 if x is None else x
        ink = pixels(text, font, x, y)
        lost = missing(shots[label][0], ink, colours)
        if not ink or lost:
            bad.append(f'{label}: {name}: {len(lost)} of {len(ink)} ink pixels missing, first {lost[:3]}')

    for group, (_, _, texts) in BOXES.items():
        if shots[group][0] is None:
            continue
        shutil.copy(shots[group][0], SHOTS / f'box_{group}.png')
        for name, x, y in texts:
            compare(group, name, x, y, marker.marked,
                    ((255, 255, 255), (255, 0, 0)) if group == 'curse' else ((255, 255, 255),))
    for scene, (name, _, x, y) in TORTURE.items():
        if shots[f'torture_{scene}'][0]:
            compare(f'torture_{scene}', name, x, y, marker.torture)
    return bad


def group_rows(script):
    """boxes.py's TEXT.tsv: every string once per box it is drawn in."""
    three = choices_of_three()
    for e in script:
        for slot in e['slots'][:1]:
            groups = {'choice': ['choice_2'], 'photo_title': ['photo_title', 'photo_list', 'next'],
                      'system': {'a9.2045dc0': ['time_up'], 'a9.2045e14': ['next'], 'a9.2045f3c': ['curse'],
                                 'a9.2046168': ['photo_list']}.get(slot)}.get(e['box'], [e['box']])
            if e['box'] == 'choice' and three & set(e['slots']):
                groups = ['choice_2', 'choice_3']
            for n, group in enumerate(groups):
                yield f'{e["id"]}#{n + 1}' if n else e['id'], group, plain(e['jp']), plain(e['en'])


def choices_of_three():
    import edt
    from extract import archive, load_rom
    out = set()
    for i, data in enumerate(archive(load_rom(), 'evt_eventlist')):
        if edt.is_edt(data) and len(edt.labels(data)) >= 3:
            out |= {f'ch{i:04d}.{at:02d}' for at in edt.labels(data)}
    return out


def plain(text):
    return layout.SPLIT.sub('', re.sub(r'\[(?:n|p|clr|wc2?)\]', r'\\n', text)).replace('\t', ' ')


def main(argv):
    bad = [] if '--no-emu' in argv else in_game()
    script = insert.script()
    for e in script:
        if e['en'] and e['box'] in layout.BOXES:
            bad += [f'{e["id"]}: {p}' for p in layout.problems(e['en'], e['box'])]
    OUT.mkdir(parents=True, exist_ok=True)
    table = OUT / 'text.tsv'
    table.write_text(''.join('\t'.join(row) + '\n' for row in group_rows(script)), encoding='utf-8', newline='\n')
    code, text = run([Path(SKILL) / 'scripts/boxes.py', table, 'docs/boxes.tsv'])
    print(text)
    if code:
        bad.append('boxes.py failed')
    print('\n'.join(bad) or f'{len(BOXES)} boxes proven, {sum(bool(e["en"]) for e in script)} English strings fit')
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main(sys.argv[1:])
