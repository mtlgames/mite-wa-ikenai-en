"""Save editor: change fields of a game-written save and write a raw .sav (docs/debug.md, save layout).

    python -X utf8 tools/debug/save.py BASE OUT.sav [--photo N] [--solved A-B] [--tutorial-seen] [--intro-seen]
    python -X utf8 tools/debug/save.py --cases BASE OUTDIR     # the stress set the debug check boots

BASE is a DeSmuME .dsv or raw .sav the game wrote (start every edit from one, never zeros). The save is the
0x134-byte struct the game keeps at 0x2046bb4, behind a magic word and a checksum, in 512 bytes of EEPROM.
"""
import argparse
import struct
from pathlib import Path

MAGIC = 0x90E882A2
SIZE = 512
STRUCT = 0x134
CHECKSUM = 4         # u8 (bytes 5-7 stay 0), see checksum(); a wrong one shows "the backup data is broken"
FLAGS = 8           # u32[]: bit 0 photo mode entered, 1 map screens off, 8 photo tutorial seen; bit 0x76+n photo n solved
STORY_FLAGS = 0x24   # u32: bit 14 story introduction seen
PHOTO = 0x68         # u32: the current photo (0-99; 100 once all are done)


def load(path):
    """(the 512 save bytes, DeSmuME's .dsv footer or b'')."""
    raw = Path(path).read_bytes()
    body, mark, tail = raw.partition(b'|<--Snip')
    data = bytearray(body[:SIZE].ljust(SIZE, b'\xff'))
    if struct.unpack_from('<I', data)[0] != MAGIC:
        raise SystemExit(f'{path}: not a save of this game (no magic word)')
    return data, mark + tail


def set_bit(data, n):
    data[FLAGS + n // 8] |= 1 << (n % 8)


def edit(data, photo=None, solved=(), tutorial_seen=False, intro_seen=False):
    out = bytearray(data)
    if photo is not None:
        struct.pack_into('<I', out, PHOTO, photo)
        set_bit(out, 0)
    for n in solved:
        set_bit(out, 0x76 + n)
    if tutorial_seen:
        set_bit(out, 8)
    if intro_seen:
        out[STORY_FLAGS + 1] |= 0x40
    out[CHECKSUM] = checksum(out)
    return out


def checksum(data):
    """The game's 8-bit checksum (0x2038140) of bytes 5..STRUCT: byte 5, then little-endian halfwords, with the
    carries folded back in, inverted."""
    total = data[5] + sum(struct.unpack_from(f'<{(STRUCT - 6) // 2}H', data, 6))
    for _ in range(2):
        total = (total & 0xFFFF) + (total >> 16)
    total = (total & 0xFF) + (total >> 8 & 0xFF)
    total += total >> 8
    return ~total & 0xFF


CASES = {
    'tutorial_seen': {'tutorial_seen': True},
    'last_photo': {'photo': 99, 'solved': range(99), 'tutorial_seen': True},
    'all_solved': {'photo': 99, 'solved': range(100), 'tutorial_seen': True, 'intro_seen': True},
}


def story(data, step):
    """The story reached `step` (0x2024d3c: the step is the run of set bits from 8, capped by the photos solved;
    bit 0x267+n marks step n entered)."""
    out = edit(data, solved=range(100), tutorial_seen=True, intro_seen=True)
    for n in range(step - 1):
        set_bit(out, 8 + n)
        set_bit(out, 0x267 + n)
    out[CHECKSUM] = checksum(out)
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('base')
    ap.add_argument('out')
    ap.add_argument('--cases', action='store_true')
    ap.add_argument('--photo', type=int)
    ap.add_argument('--solved', help='A-B, photos to mark solved')
    ap.add_argument('--tutorial-seen', action='store_true')
    ap.add_argument('--intro-seen', action='store_true')
    ap.add_argument('--story', type=int, metavar='STEP', help='story at the start of this step (1-101)')
    args = ap.parse_args()
    data, footer = load(args.base)
    if args.story:
        data = story(data, args.story)
    if args.cases:
        Path(args.out).mkdir(parents=True, exist_ok=True)
        for name, fields in CASES.items():
            (Path(args.out) / f'{name}.dsv').write_bytes(edit(data, **fields) + footer)
        return
    a, b = map(int, args.solved.split('-')) if args.solved else (0, -1)
    out = edit(data, args.photo, range(a, b + 1), args.tutorial_seen, args.intro_seen)
    Path(args.out).write_bytes(out + footer)


if __name__ == '__main__':
    main()
