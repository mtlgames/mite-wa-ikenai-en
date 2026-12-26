"""The build writes nothing outside what it means to change. The NDS container moves files when one grows, so whole-ROM
offsets (romdiff.py on the images) say nothing: this compares the built ROM with the dump part by part.

    python -X utf8 tools/romcheck.py            exit 0 when only the allowed parts differ
    python -X utf8 tools/romcheck.py --ranges   print the ARM9 ranges that differ now (to review after an engine change)

- ARM7, both overlay tables and every overlay: identical;
- files: identical, except the English fonts and the packfile archives the text and graphics go into;
- archive entries: identical, except the ones script/*.json names by slot, the redrawn sheets and the staff roll;
  and every redrawn sheet really is different (it was re-imported);
- ARM9: same size, and bytes differ only inside tools/arm9_ranges.txt (romdiff.py);
- icon banner: only the title's text and its CRC;
- no Japanese left in the built ROM's text or ARM9 (drawn text is checked in the emulator, phase 8).
"""
import re
import sys
from pathlib import Path

import ndspy.rom

import batches
import build
import edt
import extract
import gfxsheet
import insert
import romdiff
import staffroll
import textfmt
from packfile import Archive

ROOT = Path(__file__).resolve().parents[1]
RANGES = ROOT / 'tools/arm9_ranges.txt'
FONTS = {'font/font_yoko.NFTR', 'font/font_tate.NFTR', 'font/sjisCode.NFTR'}


def text_entries():
    """{archive: {entry}} that script/*.json writes, from its slot ids."""
    out = {'evt_eventlist': set(), 'mainlist': set()}
    for e in insert.script():
        for slot in e['slots']:
            if m := re.fullmatch(r'(?:ev|ch)(\d+)\.\d+', slot):
                out['evt_eventlist'].add(int(m[1]))
            elif m := re.fullmatch(r'm(\d+)\.\d+', slot):
                out['mainlist'].add(int(m[1]))
            elif not slot.startswith('a9.'):
                raise ValueError(f'unknown slot {slot}')
    return out


def allowed_entries():
    """({archive: {entry}} that may differ, {archive: {entry}} that must)."""
    allowed = text_entries()
    must = {}
    for archive, pictures in gfxsheet.redrawn().items():
        allowed.setdefault(archive, set()).update(pictures)  # the sheets and the screens around them
    for path in (ROOT / 'gfx').glob('*.png'):
        archive, n = path.stem.rsplit('_', 1)
        must.setdefault(archive, set()).add(int(n))
    must.setdefault('mainlist', set()).update(staffroll.write(staffroll.english()))
    for archive, entries in must.items():
        allowed.setdefault(archive, set()).update(entries)
    return allowed, must


def arm9_ranges():
    out = []
    for line in RANGES.read_text(encoding='utf-8').splitlines():
        if span := line.split('#')[0].strip():
            lo, _, hi = span.partition('-')
            out.append(range(int(lo, 16), int(hi or lo, 16) + 1))
    return out


def differing(a, b):
    """Inclusive (first, last) runs of bytes that differ."""
    runs = []
    for i, (x, y) in enumerate(zip(a, b)):
        if x != y:
            if runs and i - runs[-1][1] <= 4:
                runs[-1][1] = i
            else:
                runs.append([i, i])
    return runs


def leftover(rom):
    """Japanese in the built ROM: any kana or kanji in a text block's strings or a choice label, and any run of two or
    more kana (extract.japanese_runs) elsewhere in the archives the game shows and in the ARM9."""
    out = []
    for fid, data in enumerate(rom.files):
        name = rom.filenames.filenameOf(fid) or ''
        arc = name.removeprefix('packfile/').removesuffix('.dat')
        if not name.startswith('packfile/') or arc in extract.UNUSED:
            continue
        for i, entry in enumerate(Archive(data)):
            if entry[:1] == b'R':  # Nitro graphics
                continue
            strings = []
            if edt.is_edt(entry):
                strings = list(edt.labels(entry).values())
                entry = entry[:int.from_bytes(entry[16:20], 'little')]  # code and operands, the labels are above
            elif textfmt.offsets(entry) is not None and \
                    (arc == 'evt_eventlist' or arc == 'mainlist' and i in extract.MAINLIST):
                strings, entry = [textfmt.split_tail(s)[0] for s in textfmt.strings(entry)], b''
            out += [f'{arc} {i}: {textfmt.decode(s)!r}' for s in strings
                    if batches.JAPANESE.search(batches.TOKEN.sub('', textfmt.decode(s)))]
            out += [f'{arc} {i} +{at:#x}' for at in extract.japanese_runs(entry)]
    code = bytes(rom.loadArm9().sections[0].data)
    # 0x2030faa is machine code that happens to decode
    out += [f'arm9 {extract.ARM9_BASE + at:#x}' for at in extract.japanese_runs(code) if at != 0x30faa]
    return out


def main():
    old =ndspy.rom.NintendoDSRom(build.ORIGINAL.read_bytes())
    new = ndspy.rom.NintendoDSRom(build.english())
    if '--ranges' in sys.argv:
        for lo, hi in differing(old.arm9, new.arm9):
            print(f'{lo:05x}-{hi:05x}')
        return
    errors = []
    for part in ('arm7', 'arm9OverlayTable', 'arm7OverlayTable'):
        if getattr(old, part) != getattr(new, part):
            errors.append(f'{part} differs')
    if len(old.files) != len(new.files):
        sys.exit(f'{len(old.files)} files became {len(new.files)}')

    allowed, must = allowed_entries()
    changed_entries = 0
    for i, (a, b) in enumerate(zip(old.files, new.files)):
        name = old.filenames.filenameOf(i) or f'file {i}'
        if a == b or name in FONTS:
            continue
        archive = name.removeprefix('packfile/').removesuffix('.dat')
        if not name.startswith('packfile/') or archive not in allowed:
            errors.append(f'{name} differs')
            continue
        before, after = Archive(a), Archive(b)
        if len(before) != len(after):
            errors.append(f'{name}: {len(before)} entries became {len(after)}')
            continue
        changed = {n for n in range(len(before)) if before[n] != after[n]}
        changed_entries += len(changed)
        if extra := changed - allowed[archive]:
            errors.append(f'{name}: entries {sorted(extra)[:10]} differ and nothing writes them')
        if missed := must.pop(archive, set()) - changed:
            errors.append(f'{name}: redrawn entries {sorted(missed)[:10]} are still the original')
    errors += [f'{archive}: redrawn but the archive is unchanged' for archive in must]

    if len(old.arm9) != len(new.arm9):
        errors.append('the ARM9 changed size')
    else:
        errs, patched = romdiff.check(bytes(old.arm9), bytes(new.arm9), arm9_ranges(), [])
        errors += [f'arm9 {e}' for e in errs]
    a, b = old.iconBanner, new.iconBanner
    if len(a) != len(b) or a[:2] + a[4:0x240] + a[0x840:] != b[:2] + b[4:0x240] + b[0x840:]:
        errors.append('the icon banner differs outside its titles')
    errors += [f'Japanese left: {where}' for where in leftover(new)]

    if errors:
        sys.exit('\n'.join(errors))
    print(f'romcheck ok: {changed_entries} archive entries, {patched} ARM9 bytes')


if __name__ == '__main__':
    main()
