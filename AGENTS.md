# Mite wa Ikenai (みてはいけない, NDS) English translation

Skill: translate-retro-game; `python tools/skill.py` prints its folder. Read its SKILL.md before ROM, text or QA work. `"$(python tools/skill.py)"` works in bash and PowerShell; never paste a `plugins/cache/<hash>` path.

## Commands (run from repo root)
- Build:    `python -X utf8 tools/build.py`        -> build/mitehaikenai_en.nds (checks the dump against `rom.sha1` first)
- Check:    `python -X utf8 tools/check.py`  (tests + lint; the pre-commit hook runs this)
- Extract:  `python -X utf8 tools/extract.py`  (writes only missing `script/*.json`; format: `docs/re/text.md`)
- Smoke:    `python -X utf8 "$(python tools/skill.py)/scripts/emu.py" build/mitehaikenai_en.nds --out work/qa/smoke --route tools/routes/boot.txt --smoke`
- Warp:     `python -X utf8 "$(python tools/skill.py)/scripts/emu.py" build/mitehaikenai_en.nds --out work/qa/warp --script tools/debug/warp.lua --var "SCENE='<name>'" --frames 900 --sheet` (scenes: `tools/debug/scenes.tsv`, or `ev<N>`, `photo<N>`; `docs/debug.md`; never ask the user to play to a scene)
- Strings:  `python -X utf8 tools/debug/view.py <rom> mainlist:45:54` (any string id in the game's own box)
- Debug check: `python -X utf8 tools/debug/check.py [rom]` (every scene, edited saves, viewer; regenerates `work/states/`)
- Boxes:    `python -X utf8 tools/boxcheck.py` (width gate, 40 s: marker ROM shots against the font tables, English against `tools/layout.py`; `--no-emu` for the text half)
- Tour:     `python -X utf8 tools/tour.py <rom> --out work/qa/tour SCENE[:FRAMES] ..` (one sheet; test ROMs: `tools/marker.py [--torture|--stress]`)
- Text:     `python -X utf8 tools/batches.py lint` (all of `script/`); change lines with `batches.py fix FILE.tsv --since none` (`id<TAB>new English`), never by hand in the .json
- Graphics: `python -X utf8 tools/gfx.py [SHEET ..]` redraws `gfx/*.png`; `tools/staffroll.py --en` renders the credits (the build draws both in)
- Review:   `python -X utf8 tools/review.py story CHAPTER .. --jobs 14` (after `batches.py chapters`; about 5 minutes, run it in the background; verdicts: `qa_gate.py verdict`)
- Phase 6 check: `python -X utf8 tools/check_translation.py` (a changed line voids its chapter's verdict until it is reviewed again)
- Phase 7 check: `python -X utf8 tools/check_insert.py` (check.py, `tools/romcheck.py`: only the allowed files, entries and ARM9 ranges change, polish list, phase 6 check)
- Phase 8 check: `python -X utf8 tools/check_qa.py`; the QA round after a rebuild (coverage, sheets, reviews): `docs/qa.md`
- Release:  `python -X utf8 tools/release.py --version X.Y` (every gate, patch, zip in `release/`; `--force` rebuilds a version; never publish without the user)
- Clean:    `python -X utf8 "$(python tools/skill.py)/scripts/clean.py"` (published projects: lists rebuildable/downloadable files; `--yes` deletes)
- Hooks:    `git config core.hooksPath tools/hooks` (once per clone)
- Setup check: `python -X utf8 tools/doctor_check.py`

## Paths
- Original ROM: `rom/Mite wa Ikenai.nds` (game code CNLJ; gitignored; SHA-1 in `rom.sha1`, checked by `tools/check_rom.py`). Emulator: this repo's own DeSmuME QA fork in `tools/desmume/` (release `qa-6`, URL in its `SOURCE.txt`; `"$(python tools/skill.py)/scripts/fetch_emu.py" desmume --version qa-6`; gitignored; default settings). Savestates: `work/states/`. Proof shots: `work/qa/shots/`; `docs/screenshots/` holds only the 4 project-page images.
- Text: `script/`. Engine patches: `tools/engine.py`, `docs/re/engine.md`. Glossary: `glossary.md`. RE notes index: `docs/re/README.md`. Fonts and their licences: `docs/fonts.md`.

## Rulings
- Edit source files (.py .lua .asm .tbl .json) only with the file-edit tool; scripts here read and analyse, never `.replace()` and write back.
- Subagents: dispatch the plugin's agent types (translator, reviewer, visual-qa, playtester, graphics) as `translate-retro-game:<type>` (Claude Code), `.codex/agents/` (Codex) or `.opencode/agents/` (opencode), never general-purpose.
- The user's decisions, with the options and reasons: `docs/decisions.md`. Read it before asking the user anything; add each new ruling there the same session.
- Player bug reports: GitHub issues (`gh issue list --label bug`). Copy the attached save into `work/states/`, reproduce in the emulator, fix, commit with `Fixes #N`, and update `docs/status.md`.
- Speed: split slow commands into independent parts and run them side by side (emulator runs, test groups); keep check scripts to about a minute. Never drop a check, and never raise emu.py's shared slot limit, to save time.
- NDS: ndspy `save()` is not byte-exact; save through the skill's `ndsrom.py`.
- The game takes touch, not Start, on its title menu: routes and `--selfcheck` need `t<x>,<y>` (`--mash-key t128,96`).

## Status
`docs/status.md`: done, next, open bugs. `docs/status.json`: each phase's check and whether it passed (rules inside); flip `passes` only after its check exits 0. Update both at the end of every session.
