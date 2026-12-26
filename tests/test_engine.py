"""Phase 5: the English engine patches, fonts and layout (tools/boxcheck.py proves them in the emulator)."""
import re

import pytest

import boxcheck
import build
import engine
import extract
import fonts
import insert
import layout
import marker
import nftr

STRINGS = {'time_up': "Time's up…", 'next': 'Next…', 'curse': ("I'll ", 'curse', ' you')}


@pytest.fixture(scope='module')
def patched():
    rom = extract.load_rom()
    engine.apply(rom, STRINGS)
    return bytes(rom.arm9)


def test_patches_refuse_code_they_do_not_know(patched):
    rom = extract.load_rom()
    rom.arm9 = patched
    with pytest.raises(ValueError):
        engine.apply(rom, STRINGS)


def test_no_text_is_set_vertical(patched):
    """Every set_text call passes flags with bit 0 clear."""
    listing = engine.disassemble(patched[0x5000:0x2a000], 0x2005000)
    calls = [n for n, line in enumerate(listing) if line == 'bl #0x200503c']
    assert len(calls) == 23  # as in the original
    for n in calls:
        flags = next(re.fullmatch(r'str (\w+), \[sp\]', listing[k])[1] for k in range(n, 0, -1)
                     if re.fullmatch(r'str (\w+), \[sp\]', listing[k]))
        value = next(re.fullmatch(rf'mov {flags}, #(\w+)', listing[k])[1] for k in range(n, 0, -1)
                     if re.fullmatch(rf'mov {flags}, #(\w+)', listing[k]))
        assert int(value, 0) & 1 == 0, hex(0x2005000 + 4 * n)


def test_a_line_too_long_for_its_room_is_refused():
    with pytest.raises(ValueError):
        engine.apply(extract.load_rom(), {**STRINGS, 'time_up': 'Your time has now run out completely…'})


def test_font_subset_keeps_glyphs_and_leaves_room():
    rom = extract.load_rom()
    kanji = int.from_bytes('呪'.encode('cp932'), 'big')
    old = nftr.Font(rom.getFileByName('font/font_yoko.NFTR'))
    data = fonts.build(rom, {kanji})['font/font_tate.NFTR']
    new = nftr.Font(data)
    assert new.get(kanji) == old.get(kanji)
    rows, advance = fonts.serif()[ord('W')]
    assert new.advance('W') == advance
    assert [r[:len(rows[0])] for r in new.get('W')[0]] == rows
    assert new.index(' ') == 0
    # the heap both share: 36 bytes a character, a full page of the thinnest letters
    assert 0x40000 - len(data) > 36 * 8 * 240 // 3


def test_wrap_breaks_at_spaces_and_counts_codes():
    text = 'one two three four five six seven eight nine ten eleven twelve'
    lines = layout.render(text, 'story').split('[n]')
    assert len(lines) > 1 and ' '.join(lines) == text
    assert all(layout.width(line, 'sans') <= 206 for line in lines)
    assert layout.width('[x=10]a[col=02]b', 'serif') == 16 + layout.width('ab', 'serif')


def test_wrap_is_balanced_so_no_word_is_left_alone():
    box = layout.BOXES['story']
    text = 'mm ' * 20 + 'mm.'
    while len(layout.greedy(text, box.font, box.width)[-1].split()) != 1:
        text = 'mm ' + text
    lines = layout.wrap_line(text, box)
    assert len(lines) == len(layout.greedy(text, box.font, box.width))
    assert len(lines[-1].split()) > 1 and ' '.join(lines) == text


def test_a_clearing_code_is_followed_by_the_two_bytes_it_skips():
    for text in ('a[clr]b', 'a[clr][n]b'):
        assert layout.render(text, 'story') == 'a[clr][n]b'
    assert layout.render('a[clr][p]b', 'story') == 'a[clr][n][p]b'
    assert layout.render('a[wc][x00]', 'story') == 'a[wc][x00]'
    assert layout.render('a[wc2]', 'story') == 'a[wc2]'


def test_centre_mark():
    left = (206 - layout.width('Thud', 'sans')) // 2
    assert layout.render('[n][c][col=04]Thud', 'story') == f'[n][x={left:02x}][col=04]Thud'
    assert any('unknown' in p or 'token' in p for p in layout.problems('Thud [c]thud', 'story'))


@pytest.mark.parametrize('box, text, word', [
    ('choice', 'W' * 40, 'px of'),
    ('story', 'word ' * 60, 'lines'),
    ('photo_title', 'Photo[n]After the Rain', 'pair of'),
    ('photo_title', '\u201c' + 'W' * 20 + '\u201d', 'photo list'),
    ('whisper', '雨', 'no'),
])
def test_what_does_not_fit_is_reported(box, text, word):
    assert any(word in p for p in layout.problems(text, box))


def test_english_keeps_the_end_byte_and_the_title_quotes():
    out = layout.english({'box': 'photo_title', 'jp': '「雨」[x00]', 'en': '\u201cRain\u201d'})
    assert b'\x81\x75Rain\x81\x76' in out and out.endswith(b'\0')


def test_the_pixel_check_sees_a_one_pixel_shift(tmp_path):
    from PIL import Image
    frame = Image.new('RGB', (256, 384))
    for p in boxcheck.pixels('Rain[n]stops', 'serif', 9, 10):
        frame.putpixel(p, (255, 255, 255))
    frame.save(tmp_path / 'shot.png')
    assert not boxcheck.missing(tmp_path / 'shot.png', boxcheck.pixels('Rain[n]stops', 'serif', 9, 10))
    assert boxcheck.missing(tmp_path / 'shot.png', boxcheck.pixels('Rain[n]stops', 'serif', 8, 10))


def test_every_marker_keeps_its_voice_pauses():
    """[y] waits for the narration: text with another count of them would leave the voice hanging."""
    for e in insert.script():
        if e['box'] in ('photo_story', 'map'):
            assert marker.marked(e).count('[y]') == e['jp'].count('[y]'), e['id']


def test_script_english_keeps_its_voice_pauses():
    for e in insert.script():
        if e['en'] and e['box'] in ('photo_story', 'map'):
            assert e['en'].count('[y]') == e['jp'].count('[y]'), e['id']


def test_the_english_build_changes_no_other_file():
    import ndspy.rom
    old, new = extract.load_rom(), ndspy.rom.NintendoDSRom(build.english())
    changed = {old.filenames.filenameOf(i) for i, (a, b) in enumerate(zip(old.files, new.files)) if a != b}
    assert changed == {'packfile/evt_eventlist.dat', 'packfile/evt_imglist.dat', 'packfile/mainlist.dat', 'font/font_tate.NFTR',
                       'font/font_yoko.NFTR', 'font/sjisCode.NFTR'}
    # the DS menu's text: the six titles and their CRC, not the icon
    a, b = old.iconBanner, new.iconBanner
    assert (a[:2], a[4:0x240], a[0x840:]) == (b[:2], b[4:0x240], b[0x840:])
    assert build.banner(a, 'みてはいけない\nディンプル') == a
    assert all(b[at:at + 0x100].decode('utf-16-le').rstrip('\0') == build.TITLE for at in range(0x240, 0x840, 0x100))
