"""Phase 8: the coverage run names the strings it saw, and plays every one of them."""
import build
import cover
import edt
import pytest
from extract import archive, load_rom


@pytest.fixture(scope='module')
def text(tmp_path_factory):
    path = tmp_path_factory.mktemp('cover') / 'en.nds'
    path.write_bytes(build.english())
    return cover.Text(path)


def test_choices_hold_every_label_in_button_order():
    for data in archive(load_rom(), 'evt_eventlist'):
        if edt.is_edt(data):
            groups = edt.choices(data)
            assert {at for g in groups for at in g} == set(edt.labels(data))
            assert all(len(g) in (2, 3) for g in groups)


def test_a_logged_string_is_found_whole_or_from_a_few_characters_in(text):
    for ident in ('ev0009.02', 'm45.000', 'm47.005'):
        body = text.body(text.strings[ident])
        assert ident in text.find(body)
        assert ident in text.find(body[7:])
        assert ident not in text.find(b'x' + body)


def test_viewer_blocks_hold_each_string_once(text):
    ids = [i for i, s in text.strings.items() if i.startswith('ev') and text.ink(s)]
    blocks = cover.view_scenes(text, ids)
    bodies = [text.body(text.strings[i]) for block in blocks.values() for i in block]
    assert len(bodies) == len(set(bodies))
    assert set(bodies) == {text.body(text.strings[i]) for i in ids}
