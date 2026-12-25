# Reverse-engineering notes

One file per subsystem (text engine, pointers, compression, font, graphics). Mark every finding with how far it is
proven, so a later session doesn't build on a guess:

- **verified** - and how: a decoded known string, a corrupt-and-boot test, a breakpoint hit on the drawing path, a
  passing roundtrip test. Name the test or savestate.
- **guess** - and why it seems likely (byte pattern, another game, an earlier patch's notes). Promote it to verified
  before code depends on it.

Addresses are for the dump in `rom.sha1` unless a note says otherwise.

| File | Covers | State |
|---|---|---|
| files.md | ROM layout, packfile archives, free space | verified (free-space plan is a guess) |
| text.md | text blocks, EDT choices, ARM9 strings, encoding, control codes, drawing, fonts, script format | verified |
| engine.md | text context, drawing, font heap, the English engine patches, boxes | verified (`tools/boxcheck.py`) |
| graphics.md | every tile-drawn Japanese element | from the static render of all archives |
| ../debug.md | module table, warp points, save layout and checksum | verified (`tools/debug/check.py`) |
