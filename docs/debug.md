# Debug tool

Reach any screen from a cold boot; never ask the user to play there. `tools/debug/warp.lua` writes RAM only (a module
table entry, a few instructions), so it works under the JIT. Prove it all: `python -X utf8 tools/debug/check.py [ROM]`
(about a minute).

## Warp

```
python -X utf8 "$(python tools/skill.py)/scripts/emu.py" ROM --out work/qa/warp --script tools/debug/warp.lua --var "SCENE='<name>'" --frames 900 --sheet
```

Names are in `warp.lua`; the proven list, with frame budgets, is `scenes.tsv` (`check.py` leaves a state and a proof
shot per row in `work/states/`). Beyond that list:

- `ev<N>`: any story event script (evt_eventlist entry N, even; 1013 of them, most are dummies).
- `choice<N>`: taps through event N until its choice is up. Only 58 and 70 open by tapping; the others wait for the
  player to touch a spot in the room.
- `photo<N>`: photo N (0-99): title, story, daub screen. N = 9, 19 .. 99 shows the map screen first (`place0`-`9`).

- `solved<N>`: photo N's explanation; `whisper<N>`: whisper N (0-101); `miss_wrong`, `miss_notthere`, `miss_notenough`,
  `miss_more`, `miss_toomuch`, `miss_over`: the cards after a wrong stroke.

Every string and every screen of a build, as review sheets: `tools/cover.py`, `tools/qa_tour.py` (`docs/qa.md`).

Several scenes at once, on one sheet: `python -X utf8 tools/tour.py ROM --out DIR SCENE[:FRAMES] ..` (or `--all`).
Test ROMs: `python -X utf8 tools/marker.py` (every string shows its id and fills its box: build/marker.nds),
`--torture` (every glyph: torture.nds), `--stress` (2.5 times the Japanese length: stress.nds).

## String viewer

```
python -X utf8 tools/debug/view.py ROM evt_eventlist:1965:2 mainlist:45:54 edt:570:0
```

Each id is shown in the game's own box (`work/qa/view/<id>/final.png`): story text in the message box, mainlist 44-51
on the screen that draws that entry, EDT choice labels as buttons. The viewer writes the string's bytes over
code no text screen runs (`viewerEx.c`, 0x200a600, 1 KB) and points the box at them, so it needs `--debugger` (view.py passes it).
On the photo screens every string of the page is replaced (the title and the story both show the chosen one).

## Edited saves

`tools/debug/save.py BASE OUT.dsv [--photo N] [--solved A-B] [--tutorial-seen] [--intro-seen]`, `--cases` for the
set `check.py` boots. BASE is a save the game wrote (any run's `<out>/<rom>.dsv`). Layout of the 0x134-byte struct
(RAM 0x2046bb4, 512-byte EEPROM):

| Offset | Field |
|---|---|
| 0x00 | magic 0x90E882A2 |
| 0x04 | u8 checksum of bytes 0x05-0x133 (routine 0x2038140: ones-complement halfword sum folded to 8 bits, inverted) |
| 0x08 | flag bits: 0 photo mode entered, 1 map screens off, 8 photo tutorial seen, 0x76+n photo n solved, 0x267+n story flag n |
| 0x24 | u32; bit 14 story introduction seen |
| 0x68 | u32 current photo |

## Not reached by a scene

- **Story endings** and most choices sit behind touch spots and story flags. Their text shows through the viewer; the
  ending card (evt_imglist 7, `FIN`) is already English.
- **Module 7** (blood fade) is a transition with no text.

The photo lists are the scenes `photolist` (album, photos 0-99) and `bonuslist` (title menu, `これは?`); `photoviewer`
is the photo a list entry opens. That screen's code is where the string viewer puts its text, so use the two apart.

## Engine facts behind it

- Module table 0x20401b4 (stride 0x4c: name[0x40], init, main, exit): START_UP, TITLE, MAINMENU, OPTION, STAFFCREDIT,
  GHOST_PHOTO, INTERFACE, BLOODFADE, SAVEINIT, EVENT, EXPLEV. `0x2003280(id)` sets the next one (0x204c4c8).
- EVENT init loads script 0 (`0x2022960(path, script, path, text)`, then `0x2022adc(script)`); the warp redirects
  both calls through stubs in START_UP's dead code.
- Ghost photo state: pointer at 0x204c540, current step function at +8, photo number at +0x10.
- Globals that are non-zero while a screen is up: choice buttons 0x204c900, floor plan 0x204c924, confirm dialog
  0x204c61c.
