# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 1. Research and recon, not started. No build yet.
- **Done:** Phase 0 (setup): repo wired, pre-commit check, DeSmuME QA fork qa-6 and xdelta3 in `tools/`, guard hook
  confirmed in session, emulator self-check passed on the original dump with touch input.
- **Next:** Phase 1. First facts from the dump (publisher Dimple, code CNLJ, 64 MB):
  - 15 files, no overlays, ARM9 290,552 bytes. By extension: `.dat` 28.5 MB, `.sdat` 19.5 MB, `.NFTR` 657 KB, `.NCLR`.
  - Boot: a content warning (text), then a touch title menu by frame 600: 心霊写真, ノロイの家, これは？ (greyed out)
    and オプション, all drawn as graphics. The logo みてはいけない is on the top screen.
  - Tapping the middle of the menu opens a story screen with vertical Japanese text and a 次をよむ button, so the
    text layout needs a decision (vertical to horizontal) in phase 5.
- **Open bugs:** none.
- **Waiting on the user:** (not blocking) keyboard input in the DeSmuME window was not tried: it needs real window
  focus, which an unattended run must not take. To check: open `tools/desmume/desmume-qa/DeSmuME.exe`, load the ROM and
  press the mapped keys; the title menu itself only reacts to touch (mouse click on the lower screen).
