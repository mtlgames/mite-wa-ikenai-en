# Skill gotchas

One line each: the skill reference file it belongs in, then the fact.

- setup.md: `emu.py --selfcheck` presses Start; a touch-only NDS title menu fails it. Rerun with `--mash-key t128,96`.
- emulator-qa.md: DeSmuME Lua `stylus.set`/`joypad.set` from `L.on_frame` is overwritten by the driver's own input: set taps from `L.on_before`.
- emulator-qa.md: `scene_states.py` runs without `--debugger`, where QA-fork exec hooks can miss: make warps RAM writes (patch a module table or an instruction), keep hooks for the viewer (`--debugger`).
- emulator-qa.md: `scene_states.py --sav-cases` runs the warp script with no `SCENE`; its `--sav-flag` check must still report then.
- platform-nds.md: check an edited NDS save boots: this game shows "data broken" on a wrong `MI_CalcChecksum8`-style byte that a zeroed fresh save satisfies trivially.
- platform-nds.md: an identity repack needs the packer's own LZ10 (here greedy, farthest match, distance >= 2); `ndspy.lz10.compress` matched 2 of 877 entries.
- setup.md: context-mode trims Bash output above ~4 KB to a stub; read references with Read + limit, or cut output with `head -c 3900`.
