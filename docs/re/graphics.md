# Graphics text survey

From `python -X utf8 tools/gfxdump.py` (every RGCN/RCSN/RECN in every archive, 548 renders, contact sheets in
`work/gfx/dump/`). Id = archive and packfile entry of the tile file (RGCN); its palette and screen/cell entries are
in `work/gfx/dump/index.tsv`. Formats: standard Nitro NCGR/NCLR/NCSR/NCER/NANR, 4 bpp and 8 bpp, some NCGR with the
linear (bitmap) flag. Status column is filled in phase 6/7.

## Must be redrawn in English

| Id | Text | Notes |
|---|---|---|
| mainlist 5 | ゲームデータをロードできませんでした... | load failure screen |
| mainlist 8 | ゲームデータをセーブできませんでした... | save failure screen |
| mainlist 11 | ゲームのバックアップデータが壊れています... | corrupt save screen |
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
| evt_imglist 533, 558, 559 | 本当に? はい/いいえ | |
| evt_imglist 563, 571, 573 | floor plan: room names, 間取り図, 行きたい場所はどこですか? | |
| NDS banner | game title | ROM icon banner, not a packfile |

## Kept as part of the picture (not redrawn)

- mainlist 155, 158: the みてはいけない logo. There is no official English title (D5 keeps the Japanese logo then).
- Writing inside photos and painted art: street and shop signs (mainlist 888 and the photo set), gravestone
  inscriptions (732, 790), talismans and ofuda (evt_imglist item icons), wall writing in evt_imglist 19 (decide in
  phase 6 whether it needs a subtitle).
- evt_imglist 7 already reads FIN. The 仮 ("placeholder") stamps on some rooms look unused.
- samplesList and testlist art is SDK sample or test data.

## Not yet checked

- Whether the game shows any 3D-textured text (none found as files).
- Screens composed at run time from mainlist 138 digits.
