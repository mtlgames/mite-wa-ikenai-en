# Text encoding, containers, control codes, fonts

## Containers (verified: `tools/recon_check.py` tokenises every block)

**Text block** (one packfile entry): big-endian u32 offset table, whose length is the first offset, then the strings.
Offsets are absolute within the block, ascending; each string runs to the next offset.

| Archive | Blocks | Strings |
|---|---|---|
| evt_eventlist | 1013 | 2124 |
| mainlist (entries 44-51) | 8 | 474 |
| kanlist (entries 7-9) | 3 | 129 |
| evt_event_test_list (developer test) | 5 | 29 |

mainlist 44: photo titles. 45, 47: photo stories. 46: whisper lines. 48: map directions. 49-51: endings, how to play,
story introduction. kanlist and evt_event_test_list are not loaded by the game (no kanlist path in ARM9; verified).

A choice takes 2 or 3 labels (routine 0x2027d7c, r1-r3; verified with `tools/debug/view.py`). The text a box draws is
set by 0x200503c(context, string).

**EDT script** (`tools/edt.py`; verified on all scripts: `tests/test_extract.py`). `EDT\0`, then little-endian u32:
size, code start, operand start, string area start, section count, one offset per section (from the code start). A
section is u32 kind, byte length, count, then count (opcode, operand) u32 pairs; operand is a word index into the
operand area. The opcode indexes the handler table at 0x204623c (8 bytes: flag, handler). **Opcode 31** (handler
0x2025660) is a two-way choice and **33** (0x20256f0) a three-way one: their operand words are word offsets into the
string area. Labels are NUL-terminated Shift-JIS, each padded to 4 bytes. 34 entries of evt_eventlist carry 84
labels; every label is referenced by exactly one of those opcodes, so they can be laid out again freely (set the
operand words and the header size). The game
loads grown scripts: the six largest, at 2.5 times their Japanese size, play (**verified**: `tools/boxcheck.py`).

Each EDT entry is followed by its text block (**guess**, from the ordering).

## Text outside the archives (verified: `tests/test_extract.py`)

ARM9, NUL-terminated, each referenced by one literal: 0x2045dc0 and 0x2046044 時間切れです…, 0x2045e14 次は…,
0x2045f3c 呪ってやる, 0x2046168 ・・・・・・・・. Room in place: the string plus its padding to the next word
(`insert.arm9_room`). Not extracted, patched by `tools/engine.py`: the digit table 〇一二…九 at 0x204575c and ？ at
0x20458ac (number insertion, code 0E). The NDS banner title is Japanese too (phase 7).

## Script format (`tools/extract.py` writes, `tools/insert.py` puts back)

`script/{story,choices,menu,system}.json`: one entry per distinct string of a box group, `slots` lists every place
it goes. Control codes are tokens (`textfmt.NAMES`): `[n]` new line, `[p]` page break (05 + 04), `[y]` yield, other
bytes `[xNN]`. The end marker (`textfmt.TAIL`) is not in the script; the insert keeps the ROM's.

## Encoding (verified: decoded strings match the screen)

Shift-JIS (cp932), 1,451 distinct two-byte characters in the text blocks. Single bytes 0x20-0x7E draw from the font's
ASCII glyphs (the draw routine has a 0x20 branch; glyphs exist). A few stray single bytes are authoring slips (`[`,
a `0F 09` with no argument in kanlist): keep them byte for byte.

## Control codes (verified: ARM9 handler table 0x2045774, interpreter loop 0x2005258-0x2005424)

`0F xx [arg]`. A second-byte index into the table; each handler advances the pointer itself.

| Code | Arg | Meaning |
|---|---|---|
| 00 | - | end of string |
| 01 | 1 | move pen by XX pixels |
| 02 | - | small space (6 px horizontal, 5 px vertical) |
| 03 | - | 10 px space |
| 04 | - | new line |
| 05, 11 | - | wait for input, then clear; also skips the code pair that follows |
| 06 | - | wait for input |
| 07 | 1 | wait variant |
| 08 | - | wait the default time |
| 09 | 1 | wait XX frames |
| 0A | - | clear the text area (also skips a following code pair) |
| 0B | 1 | colour XX |
| 0C | - | speed 1 |
| 0D | 1 | speed XX |
| 0E | - | insert a number (RAM value) |
| 0F | - | yield: text and voice wait for each other (`engine.md`); keep the count |
| 10 | - | no effect |

12-1E point to a handler that stops without advancing. Single-argument codes are in `tools/textfmt.py` `ONE_ARG`.

## Drawing (verified by read hook, frame 1036 of the story introduction)

Interpreter `0x20052ec` reads the string; `0x200542c` draws one character (font context at r0+4, pen x at +0x1c,
y at +0x20, flags +0x10: bit 0 = vertical). The top screen's Japanese is **vertical**; the English build
clears that flag and draws horizontally. The rest of the engine: `engine.md`.

## Fonts (verified header parse)

`font/font_yoko.NFTR` (horizontal) and `font_tate.NFTR` (rotated): 16x16 cells, 1 bpp. `sjisCode.NFTR`: 11 px.
All have ASCII 0x20-0x7E, monospace (8 px). The draw advances by CWDH, so the build's own glyphs are proportional
(**verified**: `tools/boxcheck.py`; `docs/fonts.md`).
