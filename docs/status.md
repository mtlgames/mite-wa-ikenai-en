# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 6. Translate, not started. 12 short engine lines are in English (`script/system.json`, the ending in
  `script/menu.json`, dummy event lines); everything else in the build is still Japanese.
- **Done:** Phase 0 (setup). Phase 1 (recon): `docs/re/`. Phase 2 (debug tool): `tools/debug/`, `docs/debug.md`.
  Phase 3 (identity build): `tools/build.py`, `tests/test_identity.py`. Phase 4 (extract): `script/*.json`,
  `tools/extract.py`, `tools/insert.py`.
  Phase 5 (engine and marker build): horizontal text, proportional fonts, number and list patches
  (`tools/engine.py`, `tools/fonts.py`, `tools/nftr.py`; notes in `docs/re/engine.md`), wrapping and limits
  (`tools/layout.py`), test ROMs (`tools/marker.py`), scene sheets (`tools/tour.py`), width gate
  (`tools/boxcheck.py`, `docs/boxes.tsv`).
- **Next:** Phase 6.
  - Copy the skill's `assets/batches.py` into `tools/` and fit it to `script/*.json`; its lint should call
    `layout.problems` and compare the `[y]` counts. Once `tools/batches.py` exists, `tools/check.py` runs it.
  - The rules the engine sets for translators are in `glossary.md` ("Text rules the engine sets").
  - At 2.3 times the Japanese length no page overflows its box. The tight spot is the photo list: titles have 172 px.
    If good titles don't fit, move the list left (its x = 80, `docs/re/engine.md`) before shortening them.
  - Redraw the graphics text beside the script batches (`docs/re/graphics.md`): menus, buttons, floor plan, error
    screens, credits. mainlist 64 and 67 are the confirm-dialog questions (本当にいいの？, 答えをみたい？).
- **Not proven yet:** the narrated pages were checked for layout, not by listening that voice and English text stay in
  step (phase 8).
- **Open bugs:** none.
- **Waiting on the user:** (not blocking) keyboard input in the DeSmuME window was not tried: it needs real window
  focus, which an unattended run must not take. To check: open `tools/desmume/desmume-qa/DeSmuME.exe`, load the ROM and
  press the mapped keys; the title menu itself only reacts to touch (mouse click on the lower screen).
  D11-D14 in `docs/decisions.md` (horizontal text, fonts, typing speed, ending) were chosen without asking.
