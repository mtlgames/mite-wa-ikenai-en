"""The whole-screen tour (phase 8): every menu, system window, room and drawn word, as sheets beside the original.

    python -X utf8 tools/qa_tour.py                 both ROMs, about two minutes
    python -X utf8 tools/qa_tour.py --only en       the English build alone

Per ROM: every scene of tools/debug/scenes.tsv, the boot screens, the staff roll from top to bottom, all pages of the photo
lists, the edited saves of the debug tool, and each page of the tutorials (tools/cover.py's run of them). Frames go to work/qa/frames/<en|jp>/<name>.png,
sheets to work/qa/tour/scenes/ and, under the same names, work/qa/tour_jp/scenes/. Exit 1 when a run failed or the
two ROMs' frames do not pair up.
"""
import argparse
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from skill import SKILL

ROOT = Path(__file__).resolve().parents[1]
ROMS = {'en': 'build/mitehaikenai_en.nds', 'jp': 'rom/Mite wa Ikenai.nds'}
OUTPUT = {'en': 'work/qa/tour/scenes', 'jp': 'work/qa/tour_jp/scenes'}
EMU = f'{SKILL}/scripts/emu.py'
NEXT_PAGE = '6 t232,100;74 -'
TEXT_SCENES = ('tutorial', 'photo_tutorial', 'story_intro')
# name: (scene or None, route or None, frames to shoot)
RUNS = {
    'boot': (None, '900 -', (90, 240, 900)),
    'roll': ('credits', '9800 -', range(700, 9800, 700)),
    'list': ('photolist', '500 -;' + ';'.join([NEXT_PAGE] * 20), range(570, 500 + 80 * 20, 80)),
    'bonus': ('bonuslist', '500 -;' + NEXT_PAGE, (490, 570)),
}

SAVES = ('all_solved', 'last_photo', 'tutorial_seen')  # tools/debug/save.py's cases, made by tools/debug/check.py


def run(command):
    done = subprocess.run([sys.executable, '-X', 'utf8', *map(str, command)], cwd=ROOT, capture_output=True, text=True,
                          encoding='utf-8', errors='replace', stdin=subprocess.DEVNULL)
    return done.returncode, (done.stdout + done.stderr)[-600:]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--only', choices=ROMS)
    args = ap.parse_args()
    languages = [args.only] if args.only else list(ROMS)
    jobs = {}
    for lang in languages:
        rom, base = ROMS[lang], ROOT / 'work/qa/frames_run' / lang
        shutil.rmtree(base, ignore_errors=True)
        jobs[lang, 'scenes'] = ['tools/tour.py', rom, '--all', '--out', base / 'scenes']
        jobs[lang, 'text'] = ['tools/cover.py', rom, '--out', base / 'text', *TEXT_SCENES]
        for name, (scene, route, shots) in RUNS.items():
            warp = ['--script', 'tools/debug/warp.lua', '--var', f"SCENE='{scene}'"] if scene else []
            jobs[lang, name] = [EMU, rom, '--out', base / name, *warp, '--route-str', route,
                                '--shots', ','.join(map(str, shots))]
        for save in SAVES:  # the title menu of that save, then its first item: the next photo, or the end of them all
            jobs[lang, save] = [EMU, rom, '--out', base / save, '--sav', f'work/saves/{save}.dsv', '--route-str',
                                '700 -;6 t90,42;600 -', '--shots', '690,1000,1300']
    with ThreadPoolExecutor(len(jobs)) as pool:  # emu.py holds the machine-wide limit
        results = dict(zip(jobs, pool.map(run, jobs.values())))
    bad = [f'{lang} {name}: {text}' for (lang, name), (code, text) in results.items() if code]

    names = {}
    for lang in languages:
        base, frames = ROOT / 'work/qa/frames_run' / lang, ROOT / 'work/qa/frames' / lang
        shutil.rmtree(frames, ignore_errors=True)
        frames.mkdir(parents=True)
        found = [(p.stem, p) for p in (base / 'scenes').glob('*.png') if not p.name.startswith('sheet')]
        found += [(f'{name}_{p.stem}', p) for name in (*RUNS, *SAVES) for p in (base / name).glob('f0*.png')]
        found += [(f'{name}_{p.stem}', p) for name in TEXT_SCENES for p in (base / 'text' / name).glob('p*.png')]
        for name, path in found:
            shutil.copy(path, frames / f'{name}.png')
        names[lang] = {name for name, _ in found}
    if len(names) == 2 and names['en'] != names['jp']:
        bad.append(f'frames without a twin: {sorted(names["en"] ^ names["jp"])}')
    for lang in languages:
        code, text = run(['tools/qa_sheets.py', '--scenes', f'work/qa/frames/{lang}', OUTPUT[lang]])
        print(text.strip())
        if code:
            bad.append(text)
    print('\n'.join(bad) or f'{sum(map(len, names.values()))} frames')
    sys.exit(bool(bad))


if __name__ == '__main__':
    main()
