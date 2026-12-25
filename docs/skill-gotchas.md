# Skill gotchas

One line each: the skill reference file it belongs in, then the fact.

- setup.md: `emu.py --selfcheck` presses Start; a touch-only NDS title menu fails it. Rerun with `--mash-key t128,96`.
- setup.md: context-mode trims Bash output above ~4 KB to a stub; read references with Read + limit, or cut output with `head -c 3900`.
