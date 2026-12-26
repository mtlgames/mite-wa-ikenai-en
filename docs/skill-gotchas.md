# Skill gotchas

One line each: the skill reference file it belongs in, then the fact.

- setup.md: `emu.py --selfcheck` presses Start; a touch-only NDS title menu fails it. Rerun with `--mash-key t128,96`.
- emulator-qa.md: DeSmuME Lua `stylus.set`/`joypad.set` from `L.on_frame` is overwritten by the driver's own input: set taps from `L.on_before`.
- emulator-qa.md: `scene_states.py` runs without `--debugger`, where QA-fork exec hooks can miss: make warps RAM writes (patch a module table or an instruction), keep hooks for the viewer (`--debugger`).
- emulator-qa.md: `scene_states.py --sav-cases` runs the warp script with no `SCENE`; its `--sav-flag` check must still report then.
- platform-nds.md: check an edited NDS save boots: this game shows "data broken" on a wrong `MI_CalcChecksum8`-style byte that a zeroed fresh save satisfies trivially.
- platform-nds.md: an identity repack needs the packer's own LZ10 (here greedy, farthest match, distance >= 2); `ndspy.lz10.compress` matched 2 of 877 entries.
- platform-nds.md: a font and the per-character draw records can share one fixed heap: English pages (3 times the characters) ran it out and the screen went all white, long after the scene had opened. Subset the NFTR to the glyphs in use.
- pipeline.md §Marker: fill marker lines to the last pixel and compare the frame with the string rendered from the font tables: that proves each box limit without anyone looking at sheets (`tools/boxcheck.py`).
- pipeline.md §Marker: a voiced text can wait for its narration and the narration for the text (`[y]`): keep the count of such codes, as a test.
- pipeline.md §Checks: a harness may run a check without a valid stdin handle; on Windows every `subprocess` call that redirects output then dies with `WinError 6`. Pass `stdin=subprocess.DEVNULL` in each repo tool that starts a process (the children, `emu.py` too, inherit it).
- setup.md: a bare `python -` hangs in Git Bash with an interactive prompt: use `python -c` or a script file.
- setup.md: context-mode trims Bash output above ~4 KB to a stub; read references with Read + limit, or cut output with `head -c 3900`.
- graphics.md §Survey: a dump index that pairs tiles with the *next* palette or screen can be off by one: here the screen and (in evt_imglist) the palette come *before* the tiles. Check a pairing by the screen's highest tile number = tile count - 1.
- graphics.md §Edit and re-import: a screen map may fill the area around a text with that sheet's "blank" tiles; English ink in one of them repeats all over the screen. Point every cell outside the text at a tile that is blank in the new sheet, and test for inked tiles used twice.
- graphics.md §Survey: the survey missed two sheets (command icons, a map's exit button): tour the menus in the original ROM and tick each drawn word against the table.
- pipeline.md §Marker: an engine may skip a fixed number of bytes after a clear or wait code (here two after `[clr]`, `[wc]`, `[wc2]`): English that starts right after it loses its first letters. Look at what always follows the code in the Japanese.
- pipeline.md §Identity: an archive reader that unpacks every entry made each build 11 s longer; unpack on first use.
- translation.md §Batches: colour and speed codes inside a phrase break the glossary match; drop them before matching.
- graphics.md §Survey: a dump that goes by file magic misses headerless pictures. Here the whole staff roll was raw 8 bpp bitmaps with separate size and position tables. List every entry without a known magic, by size, and play the credits in the original ROM.
- translation.md §Review: apply the batch reviews' Minor findings before the story pass: any later change voids a chapter's verdict.
- translation.md §Batches: an extractor that merges identical strings hides where each one shows. A translator named the room of the first place, and the line shows in 67 events in other rooms. Print the number of places beside such a line in the batch, and test that its English names nothing the source leaves out.
- pipeline.md §Checks: `romdiff.py` on whole NDS images says nothing once a file grows (ndspy relays the files): compare part by part (ARM7, overlays, each file, each archive entry) and run `romdiff.check` on the ARM9 alone (`tools/romcheck.py`).
- graphics.md §Edit and re-import: when a caption covers artwork, look for a sister sheet with the same picture and the caption elsewhere, and copy the hidden pixels from it; inpainting smears button frames and icons.
- emulator-qa.md §Hooks: polling the text engine's string pointer once a frame (no exec hooks) logs every string and page at full speed, so one tour can play every event of a game; `tools/debug/read.lua`.
- emulator-qa.md §Hooks: DeSmuME with skipped rendering leaves the last frame undrawn (black `final.png`, false smoke failure): draw a few frames before stopping, and use `--smoke` only on runs that cannot end on a fade.
- emulator-qa.md §Text coverage: an EMU slot shared by several projects makes a 6-minute tour take 13; chain nothing behind it that needs no emulator.
- emulator-qa.md §Visual QA: to show that text keeps pace with a voice nobody can hear, play the same scenes on both ROMs and compare their length in frames (`tools/voicecheck.py`).
- emulator-qa.md §Agent playtest: a warp into one event leaves story progress unset, so later rooms never fire and playtesters cover almost nothing. Set the game's own progress (a save plus a patch of the current-step function, `tools/lua/story.lua`) instead.
- graphics.md §Edit and re-import: 4x6 misc-fixed draws m, w and N as the same shape as H; use 8 px Helvetica, or draw 5 px m and w.
- pipeline.md §Release: a `release/` line in .gitignore also ignores `docs/release/`; keep the zip's README elsewhere.
