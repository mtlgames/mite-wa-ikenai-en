"""String viewer: show any string id in the game's own box, from a cold boot.

    python -X utf8 tools/debug/view.py ROM ID [ID ..] [--out work/qa/view] [--frames 600]

ID: <archive>:<entry>:<n>, the n-th string of that text block (evt_eventlist, or mainlist entries 44-51), or
edt:<entry>:<n>, the n-th choice label of that event script (shown with its neighbour as a 2- or 3-button choice).
Each id is its own run; its proof shot is <out>/<id>/final.png. Exit 1 if any run failed or drew no substitute.
"""
import argparse
import struct
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import ndspy.rom

sys.path.append(str(Path(__file__).resolve().parents[1]))
import packfile  # noqa: E402
import textfmt  # noqa: E402
from skill import SKILL  # noqa: E402

# the scene whose box draws a block: event text all uses the story's message box
SCENE = {44: 'photo_title', 45: 'photo_story', 46: 'photo_whisper', 47: 'photo_solved', 48: 'place0',
         49: 'photo_congrats', 50: 'photo_tutorial', 51: 'story_intro'}


def lua_string(data):
    return '"' + ''.join(f'\\{b}' for b in data) + '"'


def plan(rom, ident):
    """(scene, --var for warp.lua, the log word proving the substitute was drawn)."""
    archive, entry, n = ident.split(':')
    entry, n = int(entry), int(n)
    name = 'evt_eventlist' if archive == 'edt' else archive
    block = packfile.read_packfile(rom.getFileByName(f'packfile/{name}.dat'))[entry]
    if archive == 'edt':
        start = struct.unpack_from('<5I', block, 4)[3]
        labels = [s for s in bytes(block[start:]).split(b'\0') if s]
        first = max(0, min(n, len(labels) - 2))
        group = labels[first:first + 3]
        return 'choice58', 'CHOICE={' + ', '.join(map(lua_string, group)) + '}', 'CHOICE'
    text = textfmt.strings(block)[n].rstrip(b'\0')
    scene = 'ev6' if archive == 'evt_eventlist' else SCENE[entry]
    once = ', once=true' if scene == 'photo_congrats' else ''
    return scene, 'TEXT={' + lua_string(text) + once + '}', 'TEXT'


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('rom')
    ap.add_argument('ids', nargs='+')
    ap.add_argument('--out', default='work/qa/view')
    ap.add_argument('--frames', type=int, default=900)
    args = ap.parse_args()
    rom = ndspy.rom.NintendoDSRom.fromFile(args.rom)
    emu = str(Path(SKILL) / 'scripts/emu.py')

    def run(ident):
        scene, var, proof = plan(rom, ident)
        out = Path(args.out) / ident.replace(':', '_')
        cmd = [sys.executable, '-X', 'utf8', emu, args.rom, '--out', str(out), '--script', 'tools/debug/warp.lua',
               '--var', f"SCENE='{scene}'", '--var', var, '--debugger', '--frames', str(args.frames), '--smoke']
        code = subprocess.run(cmd, capture_output=True, stdin=subprocess.DEVNULL).returncode
        drawn = (out / 'log.txt').exists() and any(
            line.startswith(proof + ' ') for line in (out / 'log.txt').read_text().splitlines())
        print(f'{ident}: {"ok" if code == 0 and drawn else "FAIL"} {out / "final.png"}', flush=True)
        return code == 0 and drawn

    with ThreadPoolExecutor(6) as pool:
        ok = list(pool.map(run, args.ids))
    sys.exit(0 if all(ok) else 1)


if __name__ == '__main__':
    main()
