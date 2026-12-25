"""Prove the debug tool (phase 2) on a ROM: every scene from a cold boot, edited saves, the string viewer.

    python -X utf8 tools/debug/check.py [ROM]        # default: the original dump

1. boot once so the game writes a save, and make the edited cases from it (save.py);
2. scene_states.py regen: every scene in scenes.tsv reached, with a state and proof shot in work/states, and each
   edited save loads into the game (its flags survive the title menu);
3. view.py: one string id of every text group shown in its own box (shots in work/qa/view).
"""
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.append(str(ROOT / 'tools'))
from skill import SKILL  # noqa: E402

VIEW_IDS = ['evt_eventlist:1965:2', 'edt:1354:0', 'edt:570:0', 'mainlist:44:54', 'mainlist:45:54',
            'mainlist:46:54', 'mainlist:47:54', 'mainlist:48:10', 'mainlist:49:0', 'mainlist:50:5', 'mainlist:51:3']


def start(*args):
    print('>', ' '.join(args[:3]), flush=True)
    # stdin=DEVNULL: a harness may start this without a valid stdin handle, which breaks Popen here and in emu.py
    return subprocess.Popen([sys.executable, '-X', 'utf8', *args], cwd=ROOT, stdin=subprocess.DEVNULL)


def finish(process):
    if process.wait():
        sys.exit(f'debug check failed: {Path(process.args[3]).name} exit {process.returncode}')


def run(*args):
    finish(start(*args))


def main():
    rom = sys.argv[1] if len(sys.argv) > 1 else 'rom/Mite wa Ikenai.nds'
    saves = ROOT / 'work/saves'
    shutil.rmtree(saves, ignore_errors=True)
    boot = ROOT / 'work/qa/basesave'
    run(f'{SKILL}/scripts/emu.py', rom, '--out', str(boot), '--frames', '600')
    saves.mkdir(parents=True)
    run('tools/debug/save.py', '--cases', str(boot / f'{Path(rom).stem}.dsv'), str(saves))
    # side by side: the two share emu.py's slot limit, which keeps the machine's emulator count in bounds
    jobs = [start(f'{SKILL}/scripts/scene_states.py', 'regen', 'tools/debug/scenes.tsv', '--rom', rom,
                  '--warp', 'tools/debug/warp.lua', '--out', 'work/states', '--jobs', '10',
                  '--sav-cases', 'work/saves/*.dsv', '--sav-route', '700 -;6 t90,42;600 -',
                  '--sav-flag', '0x2046bbd=1'),
            start('tools/debug/view.py', rom, *VIEW_IDS)]
    for job in jobs:
        finish(job)
    print('debug check ok')


if __name__ == '__main__':
    main()
