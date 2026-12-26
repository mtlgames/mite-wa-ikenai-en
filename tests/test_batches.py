"""tools/batches.py: the parts fitted to this game (story order, codes, box fit) and the merge path."""
import json
import re

import batches
import pytest


def test_story_order_runs_by_step_and_photo():
    keys = {i: batches.order({'id': i}) for i in ('ev0007.00', 'ev0207.00', 'ev0209.00', 'ev2025.00', 'ch0058.00',
                                                  'ev0059.00', 'm44.009', 'm48.000', 'm47.009', 'm51.000', 'a9.2045dc0')}
    assert keys['ev0007.00'][:3] == (0, 1, 0) and keys['ev0209.00'][:3] == (0, 1, 1)
    assert keys['ev0207.00'][:3] == (0, 101, 0) and keys['ev2025.00'][:3] == (0, 101, 9)
    assert keys['ch0058.00'] < keys['ev0059.00'] and keys['ch0058.00'][:3] == keys['ev0059.00'][:3]
    assert keys['m48.000'] < keys['m44.009'] < keys['m47.009'] < keys['m51.000'] < keys['a9.2045dc0']


def test_every_story_event_starts_in_the_room_its_place_names():
    room = {'自分の部屋': "own room", '妹の部屋': "sister's room", 'ダイニング': 'dining room', '地下室': 'basement'}
    seen = 0
    for e in batches.ordered():
        for jp, en in room.items():
            if e['jp'].startswith('[n]') and f'＜＜{jp}＞＞' in e['jp'][:40]:
                seen += batches.place(e).endswith(en)
    assert seen > 100


def test_a_line_shared_by_several_events_names_no_room_of_its_own():
    """One text shows in up to 67 events, in different rooms: a room the Japanese leaves out would be wrong in most."""
    rooms = {'hallway': '廊下', 'kitchen': '台所|キッチン', 'bedroom': '寝室', 'bathroom': '風呂|洗面|トイレ|浴室',
             'stairs': '階段', 'entryway': '玄関', 'entrance': '玄関', 'dining': 'ダイニング|食堂', 'basement': '地下'}
    shared = [e for e in batches.ordered() if len({slot.split('.')[0] for slot in e['slots']}) > 1]
    assert len(shared) > 30
    for e in shared:
        for en, jp in rooms.items():
            named = re.search(rf'\b{en}\b', e['en'], re.I)
            assert not named or re.search(jp, e['jp']), f'{e["id"]}: {en}'


@pytest.mark.parametrize('jp, en, word', [
    ('雨[y]です[x00]', 'It rains', 'control codes'),
    ('雨[w=1e][n]です', '[w=28]It rains', 'control codes'),
    ('雨です', 'It\u2019s raining', 'unencodable'),
    ('雨です', 'It rains [p]a lot', 'space at'),
    ('雨です', 'word ' * 60, 'lines'),
    ('ユカリが来た', 'Yukali came', 'glossary'),
])
def test_what_check_reports(jp, en, word):
    entry = {'id': 'ev0007.00', 'box': 'story', 'jp': jp, 'en': ''}
    assert any(word in p for p in batches.problems(entry, en, [(['ユカリ'], ['Yukari'], [])]))


def test_layout_codes_are_free():
    entry = {'id': 'ev0007.00', 'box': 'story', 'jp': '[n]　　ガタン[w=1e][p]雨[x00]', 'en': ''}
    assert batches.problems(entry, '[n][c]Clatter[w=1e][p]Rain.[p]More rain.', []) == []


def test_split_check_merge_and_fix(tmp_path, monkeypatch, capsys):
    for name, path in (('ROOT', ''), ('TL', 'work/tl'), ('SCRIPT', 'script'), ('GLOSSARY', 'glossary.md')):
        monkeypatch.setattr(batches, name, tmp_path / path)
    (tmp_path / 'script').mkdir()
    rows = [{'id': f'ev0007.0{n}', 'box': 'story', 'jp': jp, 'en': ''} for n, jp in enumerate(['雨', '風'])]
    script = tmp_path / 'script/story.json'
    script.write_text(json.dumps(rows), encoding='utf-8')
    batches.main(['split'])
    out = tmp_path / 'work/tl/b001.out.tsv'
    out.write_text('ev0007.00\tRain\n', encoding='utf-8')
    assert batches.main(['merge', 'b001']) == 1  # an id is missing: nothing written
    assert json.loads(script.read_text(encoding='utf-8')) == rows
    out.write_text('ev0007.00\tRain\nev0007.01\tWind\n', encoding='utf-8')
    assert batches.main(['merge', 'b001']) == 0
    assert batches.main(['pairs', 'b001', '--out', 'work/review/b001.txt']) == 0
    (tmp_path / 'fix_b001.tsv').write_text('ev0007.01\tA gale\n', encoding='utf-8')
    assert batches.main(['fix', 'fix_b001.tsv']) == 0
    assert [e['en'] for e in json.loads(script.read_text(encoding='utf-8'))] == ['Rain', 'A gale']
    assert batches.main(['lint']) == 0
