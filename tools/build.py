"""Build build/mitehaikenai_en.nds from the dump in rom/ and the English in script/.

    python -X utf8 tools/build.py

Text without English stays Japanese (drawn horizontally: the engine patches always go in).
"""
import hashlib
import re
from pathlib import Path

import ndspy.rom
from ndspy import _common

import engine
import fonts
import gfxsheet
import insert
import layout
import ndsrom
import staffroll
import textfmt
from check_rom import check as check_rom
from extract import ARM9_BASE
from packfile import write_packfile

ROOT = Path(__file__).resolve().parents[1]
ORIGINAL = ROOT / 'rom/Mite wa Ikenai.nds'
OUTPUT = ROOT / 'build/mitehaikenai_en.nds'
TITLE = 'Mite wa Ikenai\nDimple'  # the DS menu's text for the game
TIME_UP, NEXT, CURSE, LOCKED = 0x2045dc0, 0x2045e14, 0x2045f3c, 0x2046168


def build(changes=None, recompress=False, edit=None):
    """The ROM image with {archive name: {entry index: new decompressed bytes}} applied to packfile/*.dat.

    recompress=True unpacks and repacks every archive and every LZ10 entry, edited or not (the identity test).
    edit(rom) may change the ndspy ROM (fonts, ARM9) before it is saved.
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
    if edit:
        edit(rom)
    return ndsrom.save(rom, orig)


def banner(data, title):
    """The ROM's icon banner with title in all six language slots (0x240, 128 UTF-16 units each) and a new CRC."""
    text = title.encode('utf-16-le')
    if len(text) > 0xfe:
        raise ValueError('the banner title does not fit')
    out = data[:0x240] + text.ljust(0x100, b'\0') * 6 + data[0x840:]
    return out[:2] + _common.crc16(out[0x20:0x840]).to_bytes(2, 'little') + out[4:]


def english(entries=None):
    """The translated ROM image; entries replaces script/*.json (the marker build)."""
    entries = insert.script() if entries is None else entries
    rom = ndspy.rom.NintendoDSRom(ORIGINAL.read_bytes())
    changes, _ = insert.insert(rom, 'en', entries)
    for archive, pictures in [*gfxsheet.redrawn().items(), ('mainlist', staffroll.write(staffroll.english()))]:
        if clash := set(pictures) & set(changes.setdefault(archive, {})):
            raise ValueError(f'{archive} {sorted(clash)}: both text and graphics')
        changes[archive].update(pictures)
    system = {int(slot[3:], 16): e['en'] for e in entries if e['box'] == 'system' for slot in e['slots']}
    curse = re.fullmatch(r'(.*)\[col=02\](.*)\[col=0f\](.*)', system[CURSE])
    if not curse:
        raise ValueError('a9.2045f3c needs one [col=02]red[col=0f] part')

    used = {int.from_bytes(data, 'big') for text in insert.slot_bytes(entries, 'en').values()
            for kind, data, *_ in textfmt.tokens(text) if kind == 'char'}

    def edit(new):
        for path, data in fonts.build(new, used).items():
            new.setFileByName(path, data)
        code = bytearray(new.arm9)
        locked = layout.encode(system[LOCKED]) + b'\0'
        if len(locked) > insert.arm9_room(code, LOCKED):
            raise ValueError('the locked title does not fit its slot')
        code[LOCKED - ARM9_BASE:LOCKED - ARM9_BASE + len(locked)] = locked
        new.arm9 = bytes(code)
        new.iconBanner = banner(new.iconBanner, TITLE)
        engine.apply(new, {'time_up': system[TIME_UP], 'next': system[NEXT], 'curse': curse.groups()})

    return build(changes, edit=edit)


def main():
    out = english()
    OUTPUT.parent.mkdir(exist_ok=True)
    OUTPUT.write_bytes(out)
    print(f'{OUTPUT.relative_to(ROOT).as_posix()} {len(out)} bytes, sha1 {hashlib.sha1(out).hexdigest()}')


if __name__ == '__main__':
    main()
