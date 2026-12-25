"""Graphics text: a tile sheet survives the trip to a picture and back, and every surveyed one is redrawn."""
import struct

import gfxdump
import gfxsheet
import pytest


@pytest.mark.parametrize('sheet', gfxsheet.survey() + ['mainlist_0087'])
def test_sheet_roundtrip(sheet):
    data = gfxsheet.entry(sheet)
    palette = gfxsheet.index()[sheet][0]
    colours = gfxdump.palette(gfxsheet.archive(sheet[:-5])[palette])
    assert gfxsheet.from_image(data, gfxsheet.to_image(data, colours, gfxsheet.BANKS.get(sheet, 0))) == data


def test_every_surveyed_sheet_is_redrawn():
    pictures = {f'{name}_{n:04d}': data for name, entries in gfxsheet.redrawn().items() for n, data in entries.items()}
    assert set(gfxsheet.survey()) == set(pictures) - {f'mainlist_{n:04d}' for n in gfxsheet.OVERLAYS.values()}
    same = [s for s in gfxsheet.survey() if pictures[s] == gfxsheet.entry(s)]
    assert not same, f'still Japanese: {same}'


@pytest.mark.parametrize('sheet, screen', gfxsheet.OVERLAYS.items())
def test_nothing_repeats_around_an_overlay(sheet, screen):
    new = gfxsheet.redrawn()['mainlist']
    data = new[int(sheet[-4:])]
    _, bpp8, _, at, _ = gfxsheet.shape(data)
    size = 64 if bpp8 else 32
    cells = [c & 0x3ff for c in struct.unpack_from('<1024H', new[screen], 0x24)]
    twice = {c for c in cells if cells.count(c) > 1}
    assert not [c for c in twice if any(data[at + c * size:at + (c + 1) * size])]
