# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 2. Debug tool, not started. No build yet.
- **Done:** Phase 0 (setup). Phase 1 (recon): `docs/re/` (files, text, graphics); `tools/packfile.py`,
  `tools/textfmt.py` (containers and control codes, ready for the extractor), `tools/gfxdump.py` (renders every 2D
  graphic to `work/gfx/dump/`), proof `tools/recon_check.py`.
- **Next:** Phase 2.
  - Scenes live in `evt_eventlist` (haunted-house story, ~1013 EDT scripts), the photo stories (mainlist 44-47,
    kanlist 7-9), endings and how-to (mainlist 49-51), tutorial and dialog screens (`docs/re/graphics.md`).
  - Useful RE: text draw interpreter 0x20052ec, draw char 0x200542c, control-code table 0x2045774 (`text.md`). A
    read hook on a loaded text block (`emu.py --debugger`) finds the callers. `tools/arm9dis.py` dumps ARM9 to
    `work/re/arm9.s`.
  - A boot reaches the story introduction: `--route-str "900 -;8 t128,96;400 -"`.
  - Story text is drawn vertically (horizontal mode exists): decide in phase 5.
- **Open bugs:** none.
- **Waiting on the user:** (not blocking) keyboard input in the DeSmuME window was not tried: it needs real window
  focus, which an unattended run must not take. To check: open `tools/desmume/desmume-qa/DeSmuME.exe`, load the ROM and
  press the mapped keys; the title menu itself only reacts to touch (mouse click on the lower screen).
