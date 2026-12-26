# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 8. QA in the emulator: not started.
- **Done:** Phase 0 (setup). Phase 1 (recon): `docs/re/`. Phase 2 (debug tool): `tools/debug/`, `docs/debug.md`.
  Phase 3 (identity build): `tools/build.py`, `tests/test_identity.py`. Phase 4 (extract): `script/*.json`,
  `tools/extract.py`, `tools/insert.py`.
  Phase 5 (engine and marker build): horizontal text, proportional fonts, number and list patches
  (`tools/engine.py`, `tools/fonts.py`, `tools/nftr.py`; notes in `docs/re/engine.md`), wrapping and limits
  (`tools/layout.py`), test ROMs (`tools/marker.py`), scene sheets (`tools/tour.py`), width gate
  (`tools/boxcheck.py`, `docs/boxes.tsv`).
  Phase 6 (translation): all 1348 entries (`tools/batches.py`), batch reviews (`docs/reviews.tsv`), story pass
  (`tools/review.py`, verdicts in `work/qa/story/`), 37 redrawn sheets (`tools/gfx.py`, `gfx/`), the staff roll
  (`tools/staffroll.py`), the DS menu title (`tools/build.py`).
  Phase 7 (insert, fit, check): polish list applied and ticked (`docs/polish.md`), story pass redone,
  `tools/romcheck.py` (the build changes only allowed files, entries and ARM9 ranges, `tools/arm9_ranges.txt`),
  one command: `tools/check_insert.py`. Phase 7 review findings fixed: balanced wrap (`tools/layout.py`), the stub
  lint reads wrapped pages, `tools/check.py` also runs lint, `romcheck.py` (with a leftover-Japanese scan of the built
  ROM) and `boxcheck.py --no-emu`, the three missed polish items applied.
- **Next:** Phase 8: tour every scene of `tools/debug/scenes.tsv` in the English build, visual-QA verdicts through the
  review agent, `textcover.py`, stress saves.
- **Not proven yet:** the narrated pages were checked for layout, not by listening that voice and English text stay in
  step (phase 8).
- **Open bugs:** none.
- **Waiting on the user:** (not blocking)
  - Names in the staff roll: read from the drawn characters, with the usual readings. Least sure: Ryuta Taniya, Haibin
    Gong, the narrator Ryoei, Eisai Hirata, Taekuzu Misu. Corrections go in `NAMES` in `tools/staffroll.py`.
  - D11-D19 in `docs/decisions.md` (horizontal text, fonts, typing speed, ending, how the family addresses the
    narrator, masked places, drawn text, review agent, staff roll names) were chosen without asking.
  - Keyboard input in the DeSmuME window was not tried: it needs real window focus, which an unattended run must not
    take. To check: open `tools/desmume/desmume-qa/DeSmuME.exe`, load the ROM and press the mapped keys; the title menu
    itself only reacts to touch (mouse click on the lower screen).
