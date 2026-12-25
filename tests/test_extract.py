"""Phase 4: the script holds the game's text exactly, and all of it."""
import re

import pytest

import edt
import extract
import insert
import textfmt
from packfile import read_packfile

# two or more kana in a run of Japanese characters: prose or a label, not a stray byte pair
JAPANESE = re.compile(rb'(?:\x82[\x9f-\xf1]|\x83[\x40-\x96]|[\x88-\x9f\xe0-\xea][\x40-\x7e\x80-\xfc]'
                      rb'|\x81[\x40-\x49\x5b\x75-\x78]){3,}')


def japanese(data):
    for m in JAPANESE.finditer(data):
        if sum('぀' <= c <= 'ヿ' for c in m.group().decode('cp932', 'ignore')) >= 2:
            yield m.start()


@pytest.fixture(scope='module')
def rom():
    return extract.load_rom()


@pytest.fixture(scope='module')
def script():
    return insert.script()


def test_every_string_decodes_and_encodes_back(rom):
    for rows in extract.found(rom).values():
        for slot, _, raw in rows:
            assert textfmt.encode(textfmt.decode(raw)) == raw, slot


def test_every_byte_pair_roundtrips():
    data = bytes(range(256))
    pairs = [data, b'[x]', b'\x0f\x05\x0f\x04', b'\x0f\x05\x0f\x05', b'\x0f\x17\x0f', b'\x0f\x01', b'\x87\x54\xed\x40']
    pairs += [bytes([hi, lo]) for hi in (0x81, 0x87, 0xed, 0xee, 0xfa, 0xfc) for lo in range(0x40, 0xfd)]
    for raw in pairs:
        assert textfmt.encode(textfmt.decode(raw)) == raw, raw


def test_script_is_the_rom_text(rom, script):
    """The committed script/*.json names every string the game has, once, with the ROM's Japanese."""
    got = {slot: (e['box'], e['jp']) for e in script for slot in e['slots']}
    want = {slot: (box, textfmt.decode(raw)) for rows in extract.found(rom).values() for slot, box, raw in rows}
    assert got == want
    assert len(got) == sum(len(e['slots']) for e in script)


def test_insert_japanese_gives_back_the_containers(rom, script):
    changes, arm9 = insert.insert(rom, 'jp', script)
    for name, entries in changes.items():
        original = extract.archive(rom, name)
        assert entries, name
        for i, data in entries.items():
            assert data == original[i], (name, i)
    code = rom.loadArm9().sections[0].data
    for address, data in arm9.items():
        assert data == extract.arm9_string(code, address), hex(address)
        assert len(data) < insert.arm9_room(code, address)


def test_longer_labels_move(rom):
    data = next(e for e in extract.archive(rom, 'evt_eventlist') if edt.is_edt(e) and edt.labels(e))
    old = edt.labels(data)
    new = {at: b'A much longer label than before ' + bytes([0x41 + n]) for n, at in enumerate(old)}
    out = edt.set_labels(data, new)
    assert list(edt.labels(out).values()) == list(new.values())
    assert int.from_bytes(out[4:8], 'little') == len(out)


def test_all_japanese_is_accounted_for(rom):
    """Every Japanese run in the game is script text, graphics, or in an archive the game never shows."""
    stray = []
    for fid, data in enumerate(rom.files):
        name = rom.filenames.filenameOf(fid)
        if not name.startswith('packfile/'):
            continue
        arc = name.removeprefix('packfile/').removesuffix('.dat')
        if arc in extract.UNUSED:
            continue
        for i, entry in enumerate(read_packfile(data)):
            if entry[:1] == b'R':  # Nitro graphics (RGCN, RLCN, ...)
                continue
            if edt.is_edt(entry):
                size = int.from_bytes(entry[16:20], 'little')
                entry = entry[:size]  # the labels are extracted; code and operands are what is left
            elif textfmt.offsets(entry) is not None:
                if arc == 'evt_eventlist' or (arc == 'mainlist' and i in extract.MAINLIST):
                    continue
            stray += [f'{arc} {i} +{at:#x}' for at in japanese(entry)]
    assert not stray


def test_arm9_japanese_is_accounted_for(rom):
    code = bytes(rom.loadArm9().sections[0].data)
    covered = [(a - extract.ARM9_BASE, a - extract.ARM9_BASE + len(extract.arm9_string(code, a)))
               for a in extract.ARM9_STRINGS]
    stray = [hex(extract.ARM9_BASE + at) for at in japanese(code)
             if not any(lo <= at < hi for lo, hi in covered)]
    # 0x2030faa is machine code that happens to decode
    assert stray == ['0x2030faa']
