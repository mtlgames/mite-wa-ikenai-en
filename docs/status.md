# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 5. Engine spike and marker build, not started. The build makes no edits yet (output = the dump).
- **Done:** Phase 0 (setup). Phase 1 (recon): `docs/re/`, `tools/packfile.py`, `tools/textfmt.py`, `tools/gfxdump.py`.
  Phase 2 (debug tool): `tools/debug/` (warp, scene list, string viewer, save editor, `check.py`), `docs/debug.md`;
  RE helpers `tools/arm9dis.py`, `tools/arm9xref.py`.
  Phase 3 (identity build): `tools/build.py` (`build(changes)` takes `{archive: {entry: bytes}}`), `tools/packfile.py`
  writes archives back, `tools/ndsrom.py` saves; `tests/test_identity.py`.
  Phase 4 (extract): `script/*.json` (1,348 entries for 2,685 places; the dummy event lines are already English),
  `tools/extract.py`, `tools/insert.py` (puts the script back: returns archive changes for `build.build` and ARM9
  strings), `tools/edt.py`; `tests/test_extract.py`.
- **Next:** Phase 5: font/VWF decision, then a marker build (`insert.insert(rom, 'en', marked entries)`) wired into
  `tools/build.py`, and the width gate.
  - Story text is drawn vertically (horizontal mode exists): decide. The insert rebuilds grown text blocks and EDT
    label areas, but no grown one has been booted yet. ARM9 strings (4 entries, 5 places) have only their own slot
    (`insert.arm9_room`); longer English needs relocation. The number-insert digits are fullwidth/kanji tables in the
    ARM9 (`docs/re/text.md`). The title menu has a second look once every photo is solved (scene `mainmenu_done`).
    The save-error screens are `mainlist` graphics (scenes `error_*`).
- **Open bugs:** none.
- **Waiting on the user:** (not blocking) keyboard input in the DeSmuME window was not tried: it needs real window
  focus, which an unattended run must not take. To check: open `tools/desmume/desmume-qa/DeSmuME.exe`, load the ROM and
  press the mapped keys; the title menu itself only reacts to touch (mouse click on the lower screen).
