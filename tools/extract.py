"""Extract the game's text to script/*.json.

    python -X utf8 tools/extract.py            write the script files that are missing (never over English)
    python -X utf8 tools/extract.py --force    write them all again, dropping any English in them

One entry per distinct string of a group: {"id", "box", "jp", "en", "slots"}. slots lists every place the string
goes (the id is the first). jp is the string without its end marker (textfmt.split_tail), which the insert keeps.
Ids: ev0007.02 (evt_eventlist entry 7, string 2), ch0058.00 (EDT entry 58, label at word 0), m45.001 (mainlist
entry 45, string 1), a9.2045dbc (ARM9 address).
"""
import json
import re
import sys
from pathlib import Path

import ndspy.rom

import edt
import textfmt
from check_rom import check as check_rom
from packfile import Archive

ROOT = Path(__file__).resolve().parents[1]
ORIGINAL = ROOT / 'rom/Mite wa Ikenai.nds'
SCRIPT = ROOT / 'script'
ARM9_BASE = 0x2000000
# mainlist text blocks: entry -> box group
MAINLIST = {44: 'photo_title', 45: 'photo_story', 46: 'whisper', 47: 'photo_after', 48: 'map', 49: 'ending',
            50: 'howto', 51: 'intro'}
# NUL-terminated strings drawn by code, at these ARM9 addresses (each referenced by one literal)
ARM9_STRINGS = (0x2045dc0,0x2045e14, 0x2045f3c, 0x2046044, 0x2046168)
# archives holding Japanese that the game never shows (docs/re/text.md): not extracted
UNUSED = {'kanlist': 'no kanlist path in the ARM9', 'evt_event_test_list': "the developer's test events"}
# drawn nowhere: the text block of an event that says nothing
DUMMY = {'ダミーデータです': 'This is dummy data.'}
FILES = ('story', 'choices', 'menu', 'system')
JAPANESE = re.compile(rb'(?:\x82[\x9f-\xf1]|\x83[\x40-\x96]|[\x88-\x9f\xe0-\xea][\x40-\x7e\x80-\xfc]'
                      rb'|\x81[\x40-\x49\x5b\x75-\x78]){3,}')


def japanese_runs(data):
    """Offsets of runs of Japanese characters with two or more kana in them (the middle dot, punctuation that English
    keeps, is not one): prose or a label, not a stray byte pair."""
    for m in JAPANESE.finditer(data):
        if sum('\u3040' <= c <= '\u30ff' and c != '\u30fb' for c in m.group().decode('cp932', 'ignore')) >= 2:
            yield m.start()


def load_rom():
    check_rom()  # exits on a missing or wrong dump
    return ndspy.rom.NintendoDSRom.fromFile(ORIGINAL)


def archive(rom, name):
    return Archive(rom.getFileByName(f'packfile/{name}.dat'))


def arm9_string(code, address):
    start = address - ARM9_BASE
    return bytes(code[start:code.index(0, start)])


def found(rom):
    """{file: [(slot id, box, string bytes without its end marker)]}, in the game's order."""
    out = {name: [] for name in FILES}
    for i, entry in enumerate(archive(rom, 'evt_eventlist')):
        if edt.is_edt(entry):
            out['choices'] += [(f'ch{i:04d}.{at:02d}', 'choice', label) for at, label in edt.labels(entry).items()]
        elif textfmt.offsets(entry) is not None:
            out['story'] += [(f'ev{i:04d}.{n:02d}', 'story', textfmt.split_tail(s)[0])
                             for n, s in enumerate(textfmt.strings(entry))]
    mainlist = archive(rom, 'mainlist')
    for i, box in MAINLIST.items():
        out['menu'] += [(f'm{i}.{n:03d}', box, textfmt.split_tail(s)[0])
                        for n, s in enumerate(textfmt.strings(mainlist[i]))]
    code = rom.loadArm9().sections[0].data
    out['system'] = [(f'a9.{a:07x}', 'system', arm9_string(code, a)) for a in ARM9_STRINGS]
    return out


def entries(rows):
    """One script entry per distinct (box, string)."""
    seen = {}
    for slot, box, raw in rows:
        jp = textfmt.decode(raw)
        entry = seen.get((box, jp))
        if entry:
            entry['slots'].append(slot)
        else:
            seen[box, jp] = {'id': slot, 'box': box, 'jp': jp, 'en': DUMMY.get(jp, ''), 'slots': [slot]}
    return list(seen.values())


def main(argv):
    rom = load_rom()
    SCRIPT.mkdir(exist_ok=True)
    for name, rows in found(rom).items():
        path = SCRIPT / f'{name}.json'
        if path.exists() and '--force' not in argv:
            print(f'kept {path.name}')
            continue
        doc = entries(rows)
        path.write_text(json.dumps(doc, ensure_ascii=False, indent=1) + '\n', encoding='utf-8', newline='\n')
        print(f'{path.name}: {len(doc)} entries, {len(rows)} strings')


if __name__ == '__main__':
    main(sys.argv[1:])
