"""Put the script's strings back into the game's containers: the inverse of extract.py.

insert(rom, 'jp') reproduces the original containers (tests/test_extract.py). With 'en', an entry without English
keeps its Japanese.
"""
import json

import edt
import layout
import textfmt
from extract import ARM9_BASE, ARM9_STRINGS, FILES, MAINLIST, SCRIPT, archive, arm9_string


def script(root=SCRIPT):
    return [e for name in FILES for e in json.loads((root / f'{name}.json').read_text(encoding='utf-8'))]


def slot_bytes(entries, field):
    """{slot id: bytes without the end marker}."""
    out = {}
    for e in entries:
        data = layout.english(e) if field == 'en' and e['en'] else textfmt.encode(e['jp'])
        for slot in e['slots']:
            if slot in out:
                raise ValueError(f'slot {slot} is in two entries')
            out[slot] = data
    return out


def insert(rom, field='en', entries=None):
    """(changes for build.build, {ARM9 address: new string bytes}) holding the script's text."""
    new = slot_bytes(script() if entries is None else entries, field)
    used = set()

    def take(slot):
        used.add(slot)
        return new[slot]

    def rebuild(prefix, digits, block):
        parts = [take(f'{prefix}.{n:0{digits}d}') + textfmt.split_tail(s)[1]
                 for n, s in enumerate(textfmt.strings(block))]
        return textfmt.build_block(parts)

    changes = {'evt_eventlist': {}, 'mainlist': {}}
    for i, data in enumerate(archive(rom, 'evt_eventlist')):
        if edt.is_edt(data):
            labels = {at: take(f'ch{i:04d}.{at:02d}') for at in edt.labels(data)}
            if labels:
                changes['evt_eventlist'][i] = edt.set_labels(data, labels)
        elif textfmt.offsets(data) is not None:
            changes['evt_eventlist'][i] = rebuild(f'ev{i:04d}', 2, data)
    mainlist = archive(rom, 'mainlist')
    for i in MAINLIST:
        changes['mainlist'][i] = rebuild(f'm{i}', 3, mainlist[i])
    code = rom.loadArm9().sections[0].data
    arm9 = {}
    for a in ARM9_STRINGS:
        data = take(f'a9.{a:07x}') + textfmt.split_tail(arm9_string(code, a))[1]
        arm9[a] = data
    if set(new) - used:
        raise KeyError(f'script slots the game does not have: {sorted(set(new) - used)[:8]}')
    return changes, arm9


def arm9_room(code, address):
    """Bytes a string at this address may take in place, its NUL included: its own, plus the zero padding to the
    next word."""
    length = len(arm9_string(code, address)) + 1
    end = address - ARM9_BASE + length
    while end % 4 and code[end] == 0:
        end += 1
    return end - (address - ARM9_BASE)
