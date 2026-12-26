# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 7. Insert, fit, check: not started. Everything is translated, reviewed and already in the build.
- **Done:** Phase 0 (setup). Phase 1 (recon): `docs/re/`. Phase 2 (debug tool): `tools/debug/`, `docs/debug.md`.
  Phase 3 (identity build): `tools/build.py`, `tests/test_identity.py`. Phase 4 (extract): `script/*.json`,
  `tools/extract.py`, `tools/insert.py`.
  Phase 5 (engine and marker build): horizontal text, proportional fonts, number and list patches
  (`tools/engine.py`, `tools/fonts.py`, `tools/nftr.py`; notes in `docs/re/engine.md`), wrapping and limits
  (`tools/layout.py`), test ROMs (`tools/marker.py`), scene sheets (`tools/tour.py`), width gate
  (`tools/boxcheck.py`, `docs/boxes.tsv`).
  Phase 6 (translation): all 1348 entries (`tools/batches.py`), batch reviews (`docs/reviews.tsv`), story pass
  (`tools/review.py`, verdicts in `work/qa/story/`), 37 redrawn sheets (`tools/gfx.py`, `gfx/`), the staff roll
  (`tools/staffroll.py`), the DS menu title (`tools/build.py`). The harness review's findings are fixed (leftover
  strokes, `The Cursed House` on the title menu, button frames under the how-to captions, closet marks on the plan).
- **Next:** Phase 7.
  - `docs/polish.md`: 84 Minor findings from the story pass (chapter 9 has two rounds in it, so some repeat). Judge each
    one, tick it, change the line with `batches.py fix`. A changed line voids its chapter's verdict: run
    `tools/review.py story` on those chapters again and record it, or `tools/check_translation.py` (phase 6's check)
    fails. Make all the changes first, then review once.
  - `romdiff.py` for writes outside the allowed ranges (copy it into `tools/`), then one command for the whole check.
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
