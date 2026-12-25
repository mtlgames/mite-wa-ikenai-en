# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 3. Identity build, not started. No build yet.
- **Done:** Phase 0 (setup). Phase 1 (recon): `docs/re/`, `tools/packfile.py`, `tools/textfmt.py`, `tools/gfxdump.py`.
  Phase 2 (debug tool): `tools/debug/` (warp, scene list, string viewer, save editor, `check.py`), `docs/debug.md`;
  RE helpers `tools/arm9dis.py`, `tools/arm9xref.py`.
- **Next:** Phase 3: unpack and repack with no edits, byte-identical, as a test; `tools/build.py` (runs
  `tools/check_rom.py` first; save through the skill's `ndsrom.py`, copied into `tools/`).
  - For later phases: story text is drawn vertically (horizontal mode exists): decide in phase 5. kanlist is never
    loaded (nothing to translate). EDT choice labels (35 scripts, 2 or 3 labels each) are a text group of their own:
    how the bytecode addresses them is open (phase 4). The title menu has a second look once every photo is solved
    (scene `mainmenu_done`). The save-error screens are `mainlist` graphics (scenes `error_*`).
- **Open bugs:** none.
- **Waiting on the user:** (not blocking) keyboard input in the DeSmuME window was not tried: it needs real window
  focus, which an unattended run must not take. To check: open `tools/desmume/desmume-qa/DeSmuME.exe`, load the ROM and
  press the mapped keys; the title menu itself only reacts to touch (mouse click on the lower screen).
