# Mite wa Ikenai (みてはいけない) English translation

Unofficial English fan translation of **Mite wa Ikenai** (Nintendo DS, Dimple, 2008): the source text and tools that
build the patch. A horror adventure in two modes: a family's haunted new house, and 100 "ghost photos" where you rub
the spirit out with the stylus.

**Just want to play?** Download the patch from [Releases](../../releases) and follow its README. This repository holds
no game data you can play; you need your own dump of the Japanese game.

**Found a bug?** [Report it](../../issues/new/choose): untranslated text, typos, overflow, crashes. Attaching a savestate
helps most.

## Translation status

| Part | Status |
|---|---|
| Story, ghost photo stories, choices | Translated |
| Menus, system messages | Translated |
| Text drawn as graphics (menus, cards, labels, floor plan) | Translated |
| Staff roll | Translated (names romanized) |
| DS menu title | Translated |
| Title logo | Left in Japanese (there is no official English logo) |
| Voiced narration | Japanese audio, English text |

The game has no name entry. Known issues: see [Issues](../../issues).

## Base ROM

Mite wa Ikenai (Japan), game code `CNLJ`, unmodified dump.

| | |
|---|---|
| Size | 67,108,864 bytes |
| CRC32 | `9DAC2AD9` |
| MD5 | `69b4861439468eae0c818cf8393b8014` |
| SHA-1 | `c24052b114df1ba0c26d60bf4c535e42511b87bf` |

Apply the `.xdelta` patch from the release with [Delta Patcher](https://github.com/marco-calautti/DeltaPatcher) or:

```sh
xdelta3 -d -s "Mite wa Ikenai.nds" MiteWaIkenai_EN_v1.0.xdelta "Mite wa Ikenai (EN).nds"
```

Tested in DeSmuME, from a cold boot. Start the patched game fresh: a savestate made on the Japanese game keeps the
Japanese text and pictures in memory (in-game saves are fine). It has not been tested on real hardware.

## What's here

| Path | What it is |
|---|---|
| `script/` | Every text block: original Japanese and English. Translation fixes go here. |
| `glossary.md` | Binding names, terms and style rules. |
| `tools/` | Python build chain: extract, insert, lint, release. |
| `tests/` | pytest suite (ROM-dependent tests skip when the ROM is absent). |
| `docs/re/` | Reverse-engineering notes. |
| `docs/decisions.md`, `docs/status.md`, `docs/status.json` | Rulings with their reasons; current progress and open bugs; each phase's check and whether it passed. |
| `docs/fonts.md` | Fonts used and their licences. |
| `AGENTS.md` | Instructions for coding agents (`CLAUDE.md` points to it). |
| `.codex/agents/`, `.opencode/agents/` | Subagent types (translator, reviewer, visual QA, playtester, graphics) for Codex and opencode; Claude Code gets them from the plugin. |

## Build your own patched ROM

Needs Python 3.12+ with `pip install ndspy numpy pillow keystone-engine capstone pytest`, and your own dump of the
Japanese game. (`tools/gfx.py`, which redraws `gfx/*.png`, also needs `opencv-python`.)

```sh
git clone https://github.com/mtlgames/mite-wa-ikenai-en
cd mite-wa-ikenai-en
# copy your dump to: rom/Mite wa Ikenai.nds
#   (67,108,864 bytes, SHA-1 c24052b114df1ba0c26d60bf4c535e42511b87bf; the build refuses any other dump, see rom.sha1)
python -X utf8 tools/build.py                          # -> build/mitehaikenai_en.nds
python -X utf8 tools/check.py                          # tests + text lint
```

`tools/check.py` and the release script also use the translate-retro-game skill's tools (`tools/skill.py`).

## Support

If you enjoy this translation, you can support my work on Ko-fi:

[![Support me on Ko-fi](https://ko-fi.com/img/githubbutton_sm.svg)](https://ko-fi.com/minhnhattonthat)

## Licence

Tools and English translation: MIT. The original Japanese text in `script/` is Dimple's and is included only so the
translation can be checked against it. Mite wa Ikenai is (c) Dimple; this project is not affiliated with them. Do not
share patched ROMs.

The English fonts are Times 14 and Helvetica 10 from the X.Org adobe-75dpi set, Copyright 1984-1989, 1994 Adobe
Systems Incorporated, Copyright 1988, 1994 Digital Equipment Corporation; full notice in
`fonts/COPYING-adobe-75dpi.txt`.

The translation was made with extensive AI assistance (Claude by Anthropic). Corrections are very welcome.
