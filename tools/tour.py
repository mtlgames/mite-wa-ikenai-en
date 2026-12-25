"""Warp to scenes of a build side by side and make one contact sheet (tools/debug/warp.lua, docs/debug.md).

    python -X utf8 tools/tour.py build/marker.nds --out work/qa/marker SCENE[:FRAMES] ..
    python -X utf8 tools/tour.py build/marker.nds --out work/qa/marker --all       every row of tools/debug/scenes.tsv

FRAMES defaults to the scene's row in scenes.tsv, else 900. Each scene's last frame is OUT/<scene>.png. Exit 1 when a
scene was not reached, froze or crashed.
"""
import argparse
import re
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from skill import SKILL

ROOT = Path(__file__).resolve().parents[1]


def frames():
    rows = [line.split('\t') for line in (ROOT / 'tools/debug/scenes.tsv').read_text(encoding='utf-8').splitlines()
            if line and not line.startswith('#')]
    return {name: int(budget) for name, _, budget in rows}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('rom')
    ap.add_argument('scenes', nargs='*')
    ap.add_argument('--out', required=True)
    ap.add_argument('--all', action='store_true')
    ap.add_argument('--cols', type=int, default=6)
    args = ap.parse_args()
    known = frames()
    jobs = {}
    for item in [*(known if args.all else ()), *args.scenes]:
        name, _, budget = item.partition(':')
        jobs[item.replace(':', '_')] = name, int(budget or known.get(name, 900))
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)

    def run(job):
        label, (scene, budget) = job
        work = out / 'runs' / label
        cmd = [sys.executable, '-X', 'utf8', str(Path(SKILL) / 'scripts/emu.py'), args.rom, '--out', str(work),
               '--script', 'tools/debug/warp.lua', '--var', f"SCENE='{scene}'", '--frames', str(budget), '--smoke']
        done = subprocess.run(cmd, capture_output=True, text=True, encoding='utf-8', errors='replace', cwd=ROOT,
                              stdin=subprocess.DEVNULL)  # a harness may give no valid stdin handle
        log = work / 'log.txt'
        reached = log.exists() and re.search(r'^REACHED ', log.read_text(errors='replace'), re.M)
        if (work / 'final.png').exists():
            shutil.copy(work / 'final.png', out / f'{label}.png')
        return label, bool(reached) and done.returncode == 0, (done.stdout + done.stderr).strip().splitlines()[-1:]

    # emu.py has its own machine-wide slot limit: this only keeps the queue short
    with ThreadPoolExecutor(8) as pool:
        results = list(pool.map(run, jobs.items()))
    bad = [(label, why) for label, ok, why in results if not ok]
    for label, why in bad:
        print(f'FAIL {label}: {" ".join(why)}')
    shots = [str(out / f'{label}.png') for label, _, _ in results if (out / f'{label}.png').exists()]
    subprocess.run([sys.executable, '-X', 'utf8', str(Path(SKILL) / 'scripts/sheet.py'), *shots, '--div', '1',
                    '--cols', str(args.cols), '--max', '12', '--out', str(out / 'sheet.png')], cwd=ROOT,
                   stdin=subprocess.DEVNULL)
    print(f'{len(results) - len(bad)} of {len(results)} scenes ok')
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()
