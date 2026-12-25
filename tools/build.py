"""Build build/mitehaikenai_en.nds from the dump in rom/.

    python -X utf8 tools/build.py

No edits are made yet (phase 3): the output is byte-identical to the dump (tests/test_identity.py).
"""
import hashlib
from pathlib import Path

import ndspy.rom

import ndsrom
from check_rom import check as check_rom
from packfile import write_packfile

ROOT = Path(__file__).resolve().parents[1]
ORIGINAL = ROOT / 'rom/Mite wa Ikenai.nds'
OUTPUT = ROOT / 'build/mitehaikenai_en.nds'


def build(changes=None, recompress=False):
    """The ROM image with {archive name: {entry index: new decompressed bytes}} applied to packfile/*.dat.

    recompress=True unpacks and repacks every archive and every LZ10 entry, edited or not (the identity test).
    """
    check_rom()  # exits on a missing or wrong dump
    changes = changes or {}
    orig = ORIGINAL.read_bytes()
    rom = ndspy.rom.NintendoDSRom(orig)
    archives = [name.removeprefix('packfile/').removesuffix('.dat')
                for name in map(rom.filenames.filenameOf, range(len(rom.files)))
                if name.startswith('packfile/')]
    unknown = set(changes) - set(archives)
    if unknown:
        raise KeyError(f'no archive {sorted(unknown)}')
    for arc in archives if recompress else changes:
        path = f'packfile/{arc}.dat'
        rom.setFileByName(path, write_packfile(rom.getFileByName(path), changes.get(arc), recompress))
    return ndsrom.save(rom, orig)


def main():
    out = build()
    OUTPUT.parent.mkdir(exist_ok=True)
    OUTPUT.write_bytes(out)
    print(f'{OUTPUT.relative_to(ROOT).as_posix()} {len(out)} bytes, sha1 {hashlib.sha1(out).hexdigest()}')


if __name__ == '__main__':
    main()
