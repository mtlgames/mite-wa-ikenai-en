"""Phase 3: unpacking and repacking with no edits gives back the original, byte for byte.

Needs the dump in rom/ (tools/check_rom.py stops the run without it).
"""
import sys
from pathlib import Path

import ndspy.rom
import pytest

sys.path.append(str(Path(__file__).resolve().parents[1] / 'tools'))

import build  # noqa: E402
import packfile  # noqa: E402


@pytest.fixture(scope='module')
def original():
    return build.ORIGINAL.read_bytes()


def archive(original, name):
    return bytes(ndspy.rom.NintendoDSRom(original).getFileByName(f'packfile/{name}.dat'))


def first_difference(a, b):
    """Offset of the first differing byte, or None: an assert on two whole images would print both."""
    if a == b:
        return None
    return next((i for i, (x, y) in enumerate(zip(a, b)) if x != y), min(len(a), len(b)))


def test_rebuilt_rom_is_identical_with_every_entry_repacked(original):
    assert first_difference(build.build(recompress=True), original) is None


def test_an_entry_that_outgrows_its_slot_moves_the_rest(original):
    orig = archive(original, 'evt_event_test_list')
    entries = packfile.read_packfile(orig)
    grown = bytes(range(256)) * 8  # does not compress: larger than any slot in this archive
    out = packfile.write_packfile(orig, {0: grown, len(entries) - 1: b'short'})
    assert packfile.read_packfile(out) == [grown, *entries[1:-1], b'short']
    assert [typ for _, _, typ in packfile.table(out)] == [typ for _, _, typ in packfile.table(orig)]


def test_a_shorter_entry_keeps_every_offset(original):
    orig = archive(original, 'evt_event_test_list')
    out = packfile.write_packfile(orig, {2: b'\x00'})
    assert [off for off, _, _ in packfile.table(out)] == [off for off, _, _ in packfile.table(orig)]
    assert len(out) == len(orig)


def test_unknown_names_are_refused(original):
    with pytest.raises(KeyError):
        build.build({'mainlsit': {0: b''}})
    with pytest.raises(IndexError):
        packfile.write_packfile(archive(original, 'ksTest'), {1: b''})
