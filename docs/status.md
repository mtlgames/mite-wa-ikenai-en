# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 4. Extract, not started. The build makes no edits yet (output = the dump).
- **Done:** Phase 0 (setup). Phase 1 (recon): `docs/re/`, `tools/packfile.py`, `tools/textfmt.py`, `tools/gfxdump.py`.
  Phase 2 (debug tool): `tools/debug/` (warp, scene list, string viewer, save editor, `check.py`), `docs/debug.md`;
  RE helpers `tools/arm9dis.py`, `tools/arm9xref.py`.
  Phase 3 (identity build): `tools/build.py` (`build(changes)` takes `{archive: {entry: bytes}}`), `tools/packfile.py`
  writes archives back, `tools/ndsrom.py` saves; `tests/test_identity.py`.
- **Next:** Phase 4: extract the text blocks and EDT choice labels to the repo's text format, with a roundtrip test.
  - For later phases: story text is drawn vertically (horizontal mode exists): decide in phase 5. kanlist is never
    loaded (nothing to translate). EDT choice labels (35 scripts, 2 or 3 labels each) are a text group of their own:
    how the bytecode addresses them is open (phase 4). The title menu has a second look once every photo is solved
    (scene `mainmenu_done`). The save-error screens are `mainlist` graphics (scenes `error_*`).
- **Open bugs:** none.
- **Waiting on the user:** (not blocking) keyboard input in the DeSmuME window was not tried: it needs real window
  focus, which an unattended run must not take. To check: open `tools/desmume/desmume-qa/DeSmuME.exe`, load the ROM and
  press the mapped keys; the title menu itself only reacts to touch (mouse click on the lower screen).
