# Text engine, and the English patches

Verified by disassembly and by the pixel check in `tools/boxcheck.py`, unless a line says otherwise. The patches are
in `tools/engine.py`; each checks the instruction it replaces.

## Text context

`0x200503c` set_text(ctx, string, x, y, [sp] = flags), `0x200502c` set_speed(ctx, speed), `0x2005190` interpreter,
`0x200542c` draws one character, `0x2045774` control-code handlers. Contexts: 0x204a5f0 top screen, 0x204c690 event
message box, 0x204c720 event upper screen.

| Offset | Field |
|---|---|
| +4, +8, +0xc | canvas, string, number for code 0E |
| +0x10 | flags: 0 vertical, 1 a touch shows the page whole, 2 shadow, 3 call +0x3c, 4 yield at a new line |
| +0x14/+0x18, +0x1c/+0x20 | origin, pen |
| +0x24, +0x28, +0x2c, +0x30, +0x38 | colour, default speed, speed, counter, wait |
| +0x50 | yield flag, set by `[y]` (0F 0F) |

- **`[y]` pauses the text until the voice catches up, and the voice waits for the text** (narration.c). English must
  have as many `[y]` as the Japanese string (`tests/test_engine.py`).

## Drawing

- `0x20049bc`(canvas, code, x, y, [sp] colour, [sp+4] layer) queues a glyph, `0x2004a98` draws one at once,
  `0x2004adc` draws a horizontal u16 line, `0x2004d68` converts bytes to u16, `0x20048d8` wipes a rectangle,
  `0x2004b74` frees a layer, `0x2004950` redraws one.
- The pen advances by the third CWDH byte; the left bearing is ignored. A character with no glyph draws the font's
  default glyph.
- Two-byte characters start with 81-9F or E0-EF; every other byte is one character.

## Fonts and their heap

| Font | Used by |
|---|---|
| font_tate | the whole top screen (loaded at 0x2000ba4) |
| font_yoko | photo list titles (0x2020674) |
| sjisCode | event message box and choices |

Each font sits in its own heap of 0x40000 bytes **together with a 36-byte record per queued character**. The
original font_tate is 256,764 bytes, which leaves room for about 140 characters: enough for a vertical Japanese page,
not for an English one. When the heap runs out the screen turns white. So the build keeps only the glyphs it uses
(`nftr.Font.subset`, 4-60 KB a font).

## What the English build changes (`tools/engine.py`)

- Every text is horizontal: the vertical flag is cleared in all callers and the text starts at the left edge.
- Typing is 3 times as fast (English has about 3 times the characters), a space is 4 px, a new line is 18 px on the
  top screen and 17 px in the message box.
- The number insert (code 0E) draws Arabic digits.
- The photo list reads single-byte characters.
- `Time's up…`, `Next…` and the red curse line come from `script/system.json`, stored in the code they replace.
- The ending wipes its **sixth** line and types it again (`ENDING_Y`); the curse lines scatter inside the screen.

## Boxes

Limits in pixels: `tools/layout.py` `BOXES`; the shots: `docs/boxes.tsv`. The message box is always at (25,135) on
the lower screen with its arrow at (233,174); choices are at x = 20, y = 45/75 (two) or 30/60/90 (three). The top
screen has 8 lines from (8,10) before the red gradient. The opcodes that would move the choices (32, 34) are unused.

## Which code shows which `mainlist` block

44 photo title, next photo and photo list; 45 narration; 46 whisper after a find; 47 explanation; 48 famous places;
49 ending; 50 how to play; 51 story introduction.

The photo list runs in two places: the title menu's `これは?` item (bonus photos 100-107) and a story event (photos
0-99). It shows the text between 「 and 」 of the photo's title, or `・・・・・・・・` while the photo is unsolved.

## Codes that skip what follows

After `[clr]`, `[wc]` and `[wc2]` the text engine skips the next two bytes unless the next byte is 0 (handlers 0x20058bc and
0x200579c): the Japanese always has a line break there. `layout.render` puts one `[n]` after each of them, so scripts leave
it out.
