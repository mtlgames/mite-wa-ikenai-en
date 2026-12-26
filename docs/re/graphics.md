# Graphics text survey

From `python -X utf8 tools/gfxdump.py` (every RGCN/RCSN/RECN in every archive, 548 renders, contact sheets in
`work/gfx/dump/`). Id = archive and packfile entry of the tile file (RGCN); its palette and screen/cell entries are
in `work/gfx/dump/index.tsv`. Formats: standard Nitro NCGR/NCLR/NCSR/NCER/NANR, 4 bpp and 8 bpp, some NCGR with the
linear (bitmap) flag. Status column is filled in phase 6/7.

## Must be redrawn in English

All rows are redrawn: `tools/gfx.py` draws each sheet from the ROM's own picture to `gfx/<archive>_<entry>.png` (indexed,
same size and palette), `tools/build.py` puts them in, `tests/test_gfx.py` fails when a row has no picture.
The palette of an `evt_imglist` picture is the entry *before* its tiles; the screen of a mainlist dialog overlay
(64, 67, 70, 113, 116, 119) is also the entry *before* them (63, 66, 69, 112, 115, 118), and fills the space around the
text with tiles that are blank only in the Japanese: `gfxsheet.overlay_screen` points those cells at a blank tile.

| Id | Text | Notes |
|---|---|---|
| mainlist 5 | ゲームデータをロードできませんでした... | load failure screen |
| mainlist 8 | ゲームデータをセーブできませんでした... | save failure screen |
| mainlist 11 | ゲームのバックアップデータが壊れています... | corrupt save screen |
| mainlist 23 | 諦メル (give up), ヤメル (stop) | command icons on the photo screen; missed by the first survey |
| mainlist 27 | ちがう... | story card |
| mainlist 30 | そこでは... | story card |
| mainlist 33 | たりない... | story card |
| mainlist 36 | もっと... | story card |
| mainlist 39 | ぬりすぎ... | story card |
| mainlist 42 | でてる... | story card |
| mainlist 53 | 全てよむ, 次をよむ, もう一回, 次をみる, 写真をみる, もどる, おわる, 読みおわり | button sheet |
| mainlist 64, 67 | confirm dialog text (本当に...) | render is garbled: find the right screen/tiles first |
| mainlist 70 | 初期化してもよろしいですか? | |
| mainlist 73 | はい, いいえ | buttons |
| mainlist 83 | まだみる..., もうみない | vertical buttons |
| mainlist 113, 116 | data erase warnings | render is partial: confirm in game |
| mainlist 119 | セーブデータを初期化中です... | |
| mainlist 122 | 初期化中... | |
| mainlist 138 | small labels beside digits (終 etc.) | check zoomed |
| mainlist 161 | content warning | boot screen |
| mainlist 164 | 心霊写真, ノロイの家, オプション, これは? | title menu |
| mainlist 171 | データの初期化, 操作の説明 | options menu |
| mainlist 176 | how-to picture with dialog text | tutorial |
| mainlist 179 | how-to map: 終了, 寝室, 廊下 | tutorial |
| mainlist 802 | 二回連続タッチで..., 拡大縮小されます | tutorial |
| mainlist 811, 814, 817, 820 | コマンドボタン, 拡大/縮小ボタン, 塗りつぶしボタン, あきらめるボタン, 諦 icon | tutorial |
| mainlist 823 | 本当にいいの? はい/いいえ | |
| evt_imglist 558, 559 | 本当に? はい/いいえ | 559 is 558's top 256x192 cut into twelve 64x64 sprites |
| evt_imglist 571, 573 | floor plan: room names, 間取り図, 行きたい場所はどこですか? | |
| evt_imglist 577 | 終了 | the floor plan's exit splat; missed by the first survey |
| mainlist 144-148 | the staff roll: job titles, names, submitters | 234 small bitmaps without a file header, so the dump never showed them; drawn by `tools/staffroll.py` at build time (format in its docstring), `tests/test_staffroll.py` |
| NDS banner | game title | ROM icon banner, not a packfile: phase 7, in `tools/build.py` |

Not redrawn: evt_imglist 533 (an earlier 本当に? dialog) and 563 (an earlier floor plan, with 洋室 and LDK) are drafts. No code
or event refers to them (the table at 0x2046554 lists 557-561; the plan code loads 571, 573 and 577).

## Kept as part of the picture (not redrawn)

- mainlist 155, 158: the みてはいけない logo. There is no official English title (D5 keeps the Japanese logo then).
- Writing inside photos and painted art: street and shop signs (mainlist 888 and the photo set), gravestone
  inscriptions (732, 790), talismans and ofuda (evt_imglist item icons), wall writing in evt_imglist 19 (decide in
  phase 6 whether it needs a subtitle).
- evt_imglist 7 already reads FIN. The 仮 ("placeholder") stamps on some rooms look unused.
- samplesList and testlist art is SDK sample or test data.

Headerless entries looked at and free of text: mainlist 186 and on (6160 bytes: 1 bpp ghost masks of the photos), evt_imglist
518-531 (24576 bytes: touch areas of the rooms and the floor plan). evt_imglist 19, the blood on Yukari's wall, is broken
strokes that spell nothing: kept.

## Not yet checked

- Whether the game shows any 3D-textured text (none found as files).
- Screens composed at run time from mainlist 138 digits.
