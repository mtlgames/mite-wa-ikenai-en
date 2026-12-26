# QA in the emulator

Check: `python -X utf8 tools/check_qa.py` (phase 8, about a minute). It fails after a rebuild that changed the ROM until the
steps below were run again on that build.

## The round, after any rebuild

```
python -X utf8 tools/build.py
python -X utf8 tools/cover.py build/mitehaikenai_en.nds --out work/qa/cover      every string; 6 min after a code, font or
                                                                                 picture change, seconds after a text fix
python -X utf8 tools/qa_sheets.py work/qa/cover work/qa/tour/text                its pages as sheets
python -X utf8 tools/qa_tour.py                                                  every screen, both ROMs, a minute
S=$(python tools/skill.py)
python -X utf8 $S/scripts/qa_gate.py init work/qa/manifest.tsv work/qa/tour --glob "*.png" --build build/mitehaikenai_en.nds
rm -f work/qa/chunks/*
python -X utf8 $S/scripts/qa_gate.py todo work/qa/manifest.tsv work/qa/verdicts --size 16 --out-dir work/qa/chunks
python -X utf8 $S/scripts/vqa.py codex work/qa/chunks/*.txt --verdicts work/qa/verdicts --brief docs/visual-qa-brief.md \
    --glossary glossary.md --jp work/qa/tour_jp --jobs 6
```

`todo` lists only sheets whose picture changed since it passed. An `issue` is fixed, or answered in
`work/qa/verdicts/recheck_<n>.tsv` (`id<TAB>fixed|ok<TAB>why`).

Two checks beside the round:

- Voice: text and voice wait for each other, so a story that runs longer than the Japanese one would hold the voice back.
  `tools/cover.py "rom/Mite wa Ikenai.nds" --out work/qa/cover_jp photo0 .. photo107`, then
  `tools/voicecheck.py work/qa/cover work/qa/cover_jp`. Last result: 108 stories, 0.82-1.06 times the Japanese length.
- Centred dialogs: `inkbox.py work/qa/frames/en/<shot>.png 54,248,148,40 --ink 48,8,8 --diff 24` for the question on the
  paper (`saveinit`, `quit_confirm`, `photo_giveup`, `photo_askanswer`), `0,0,256,192 --bg 0,0,0` for the notes on the
  top screen (`saveinit`, `saveinit_again`, `saveinit_run`).

## Agent playtest (phase 9)

A story chapter: `tools/debug/save.py .. --story N` plus `tools/lua/story.lua` (holds step N); a photo range:
`--photo N`. Saves survive rebuilds. Brief: `docs/playtester-brief.md`; findings and rulings: `docs/bugs.md`.

## How coverage works

`tools/debug/read.lua` watches the three text contexts (`docs/re/engine.md`) in RAM, logs each string set there, shoots
each page when its last character is drawn and then taps on. It needs no exec hooks, so runs go at full speed.

- `ev<N>`: each of the 227 events with real text, warped to and tapped through. Most show one line and then wait for the
  player to touch a spot in the room.
- `photo<N>`, `solved<N>`, `whisper<N>`: a photo's title, map screen and narrated story; its explanation; the whisper.
- `choice<E>x<K>`: the K-th choice of event E, its real labels on the game's buttons.
- `view<K>`: every story line no event showed, one after the other in the game's own message box, all pages.
- Not reachable, with the reason: `docs/text_unshown.tsv`.

## Drawn words and where they are shot

| Sheet (`docs/re/graphics.md`) | Frame in `work/qa/frames/en/` |
|---|---|
| mainlist 5, 8, 11 | `error_load`, `error_save`, `error_broken` |
| 23 | `photo_daub`, `photo_giveup` (command buttons) |
| 27, 30, 33, 36, 42 | `miss_wrong`, `miss_notthere`, `miss_notenough`, `miss_more`, `miss_over` |
| 39 | `miss_toomuch`: no kind of miss picks this card, the scene forces it |
| 53 | `photo_story`, `photo_solved`, the tutorials |
| 64, 67, 70, 73 | `photo_giveup`, `photo_askanswer`, `saveinit` |
| 83 | `photo_end`, `photo_next` |
| 113, 116, 119, 122 | `saveinit`, `saveinit_again`, `saveinit_run` |
| 138 | `list_*`, `bonus_*` |
| 161, 164, 171 | `boot_f000240`, `mainmenu`, `option` |
| 176, 179, 802, 811-823 | `tutorial_p*`, `photo_tutorial_p*` |
| 144-148 | `roll_*` |
| evt_imglist 558, 559, 571, 573, 577 | `quit_confirm`, `floorplan` |
| NDS banner | not drawn by the emulator; `tests/` compare its text |
