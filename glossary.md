# Glossary - Mite wa Ikenai

Binding for every translator and reviewer. Agents propose additions in reports; only the controller edits this file.

## Rulings (asked of the user once; options and reasons in docs/decisions.md)
- Honorifics: kept, hyphenated (Tanaka-san). Name order: Western (given name first).
- Romanisation source: official English names where they exist, else an earlier fan patch, else Hepburn without macrons.
- Credits: English.
- Register / flavour: horror; plain, tense prose.
- Abbreviations: full names and terms everywhere, prefer engine changes over shortening.

## Style rules
- Punctuation map: 「」 -> “...” (curly), 『』 -> '...' (straight), ・・・ and …… -> … (one character), ― -> —, ！？ -> !?
  × -> X. Apostrophes are plain '. No other character outside ASCII: the fonts have none.

## Text rules the engine sets (`python -X utf8 tools/boxcheck.py --no-emu` checks the fit)
- Write plain sentences: lines wrap and centre by themselves. `[n]` only for a break you want.
- Room: story 3 lines of 206 px (about 42 characters each); choice 1 line of 216 px; top-screen boxes 8 lines of
  240 px (about 40 characters each). story, photo_story and map turn pages with `[p]`; every other box is one page.
- photo_story and map: keep exactly as many `[y]` as the Japanese, at the same points of the story. The voice waits there.
- photo_title: exactly one pair of “ ”, around the title, at most 172 px (about 26 characters), no codes inside.
- ending: at most 6 lines a page; the congratulations line stays the sixth.

## Characters
| JP | EN | max | notes | Avoid |
|---|---|---|---|---|
| ユカリ | Yukari | | younger sister, 15; ユカリちゃん (Mom) = Yukari-chan | Yucari, Yukary, Yukali |
| 土田雄治 | Yuji Tsuchida | | father, 50 | Yuuji, Yuuzi, Tsuchida Yuji |
| 土田里美 | Satomi Tsuchida | | mother, 40 | Tsuchida Satomi |
| 土田ユカリ | Yukari Tsuchida | | | Tsuchida Yukari |
| 父さん | Dad / parents / folks | | 父さん達 = my parents, Mom and Dad | Father, Papa |
| 母さん | Mom / parents / folks | | 母さん達 = your mom and sister, we | Mother, Mum, Mama |
| おばあちゃん | Grandma | | (advice only) | Granny, Grandmother |
| 僕「 | Me: | | speaker label | Boku |
| 妹「 | Yukari: | | speaker label; not "Sister" | |
| 母「 | Mom: | | speaker label; 父・母「 = Mom & Dad: | Mother |
| 父「 | Dad: | | speaker label | Father |
| 女「 | Woman: | | speaker label (step 91 on) | Girl |
| ？「 | ???: | | speaker label for a voice not known yet | Unknown |
| 神主 / 神主さん | priest | | the old shrine priest of Yukari's shrine, step 81 | monk, Kannushi |
| 夏目ナナ | Nana Natsume | | real model; photo story: Natsume-san | Natsume Nana |
| ジャイアント白田 | Giant Shirota | | real competitive eater; ジャイアント白田氏 = Giant Shirota | Shirata, Shiroda |
| 白田氏 | Shirota | | 氏: drop it, or Shirota-san | Shirata, Shiroda |
| 加藤編集長 | Editor-in-Chief Kato | | real Famitsu editor; later just "the Chief" | Katou |
| 編集長 | Chief | | "Editor-in-Chief" and "the Chief" both pass | |
| エスポワール加藤 | Espoir Kato | | quiz choice, step 81 | Katou |
| バカタール加藤 | Bakatar Kato | | quiz choice, step 81: the real editor's pen name | Katou, Bacatar |
| バターガール加藤 | Butter Girl Kato | | quiz choice, step 81 | Katou |

## Rooms and places
Room headings `＜＜...＞＞` become `<<...>>` in title case. The house plan drawing uses the same names, except
`Bath` and `Hall`, whose cells on the drawing are too small for the full word (16 and 24 px).
| JP | EN | max | notes | Avoid |
|---|---|---|---|---|
| 自分の部屋＞＞ | <<My Room>> | | heading; prose: my room | |
| 妹の部屋＞＞ | <<Yukari's Room>> | | heading; prose: Yukari's room | Sister's Room |
| 妹の部屋前＞＞ | <<Outside Yukari's Room>> | | heading | Sister's Room |
| 廊下＞＞ | <<Hallway>> | | heading | Corridor |
| 台所＞＞ | <<Kitchen>> | | heading | |
| 台所前＞＞ | <<Outside the Kitchen>> | | heading | |
| 台所の戸棚＞＞ | <<Kitchen Cupboard>> | | heading, step 87: his hiding place | |
| ダイニング＞＞ | <<Dining Room>> | | heading | |
| 寝室＞＞ | <<Bedroom>> | | heading: his parents' room | |
| 寝室前＞＞ | <<Outside the Bedroom>> | | heading | |
| 階段＞＞ | <<Stairs>> | | heading | Staircase |
| 風呂＞＞ | <<Bathroom>> | | heading | |
| 玄関＞＞ | <<Entrance>> | | heading | Entryway |
| 地下室＞＞ | <<Basement>> | | heading | Cellar |
| 廊下 | hallway / hall | | | corridor |
| 台所 | kitchen | | | |
| ダイニング | dining room | | | living room |
| 寝室 | bedroom | | always the parents' bedroom | |
| 階段 | stairs / stairway / staircase / steps | | | |
| 風呂 | bath / tub | | the room = bathroom; 風呂に入る = take a bath | |
| 風呂場 | bathroom | | also in the whispers of photos 13 and 25 | |
| 玄関 | entrance / front door / entryway | | noises: "from the front door" | foyer |
| 地下室 | basement | | whispers of photos 73 and 91 too | cellar |
| ２階 | upstairs / downstairs / second floor | | dining room, kitchen, hallway, bedroom | first floor |
| 間取り図 | floor plan | | | |
| 神社 | shrine | | Shinto; 寺 = temple | temple |
| 病院 | hospital | | | |
| 遺体安置所 | morgue | | step 25 and photo 23 | mortuary |
| 霊安室 | morgue | | inside a hospital, photo 27 | mortuary |
| 料亭 | restaurant | | "traditional restaurant" at first mention; step 57 and photo 55 are the same case | |
| 心霊スポット | haunted | | haunted spot / haunted place | spirit spot |

## Modes, menus and buttons
| JP | EN | max | notes | Avoid |
|---|---|---|---|---|
| 心霊写真 | ghost photo | | mode name: Ghost Photos | spirit photo, spirit photograph, psychic photo |
| ノロイの家 | The Cursed House | | mode name | House of Curses, Noroi |
| これは？」 | What's This? | | bonus list on the title menu; in a sentence “What's This?” | |
| オプション | Options | | | Settings |
| データの初期化 | Erase Data | | Options button | Initialize |
| あそびかた | How to Play | | (advice only) the Options button 操作の説明 is How to Play too | |
| メインメニュー | main menu | | | |
| コマンドボタン | Command Button | | | |
| 拡大／縮小ボタン | Zoom Button | | | |
| 塗りつぶしボタン | Paint Button | | 塗りつぶす = paint over | Fill Button |
| あきらめるボタン | Give Up Button | | | |
| 終了ボタン | Exit Button | | drawn as Exit | End Button, Quit Button |
| もう一回 | Once More / again / one more | | button: Once More | |
| タッチスクリーン | Touch Screen | | | |
| タッチペン | stylus | | | touch pen |
| ロウソク | candle | | the time limit; also the birthday cake, photo 52 | |
| 人魂 | spirit flame | | icon that counts the ghosts left | soul, will-o'-wisp |
| 写真番号 | Photo No. | | `Photo No. [num]` | Number |
| 投稿者 | Submitted by / submitter / sent | | label: Submitted by | Contributor |

## Submitter lines
`Ｏ府・ＡＴ` = `A.T., O Prefecture`. Initials in the order printed, with periods; then comma, masked letter, Prefecture.
All of 県, 府, 道, 都 become Prefecture: the letter stays masked, never write Osaka, Hokkaido or Tokyo.
| JP | EN | max | notes | Avoid |
|---|---|---|---|---|
| Ａ県 | A Prefecture | | | Pref |
| Ｃ県 | C Prefecture | | | Pref |
| Ｅ県 | E Prefecture | | | Pref |
| Ｆ県 | F Prefecture | | | Pref |
| Ｇ県 | G Prefecture | | | Pref |
| Ｈ県 / Ｈ道 | H Prefecture | | | Pref, Hokkaido |
| Ｉ県 | I Prefecture | | | Pref |
| Ｋ県 / Ｋ府 | K Prefecture | | | Pref, Kyoto |
| Ｍ県 | M Prefecture | | | Pref |
| Ｎ県 | N Prefecture | | | Pref |
| Ｏ県 / Ｏ府 | O Prefecture | | | Pref, Osaka |
| Ｓ県 | S Prefecture | | | Pref |
| Ｔ県 / Ｔ都 | T Prefecture | | | Pref, Tokyo, Metropolis |
| Ｗ県 | W Prefecture | | | Pref |
| Ｙ県 | Y Prefecture | | | Pref |

## Masked place names
Rule: where the first character of a known name is masked, give the English name with an asterisk for its second letter:
the reader sees at once what it is, and that it is masked. Where only a letter is left, keep the letter.
| JP | EN | max | notes | Avoid |
|---|---|---|---|---|
| Ｔ京タワー / 京タワー | T*kyo Tower | | map before photo 9 (the second form is only there so the tool finds it) | Tokyo Tower |
| Ｏ岩さん | O*wa-san | | (advice only) the ghost Oiwa; map before photo 19 | Oiwa |
| Ａ山霊園 | A*yama Cemetery | | map and story, photo 29 | Aoyama |
| Ｓ駄ヶ谷トンネル | S*ndagaya Tunnel | | map before photo 39 | Sendagaya |
| Ｔ磨霊園 / 磨霊園 | T*ma Cemetery | | map before photo 49 | Tama |
| Ｄ田橋駅 / 田橋駅 | D*itabashi Station | | map before photo 59 | Daitabashi |
| Ｏ原稲荷神社 | O*ara Inari Shrine | | map before photo 59 | Ohara |
| Ｓ城阯公園 / 城阯公園 | S Castle Ruins Park | | map before photo 69; the text around it says Setagaya openly | |
| Ｓ田谷公園 | S*tagaya Park | | map before photo 79 | Setagaya Park |
| Ｓ田谷区 / 田谷区 | S*tagaya Ward | | map before photo 79 | Setagaya Ward |
| Ｓ軒茶屋 | S*ngenjaya | | map before photo 89 | Sangenjaya |
| Ｓ田門 | S*kuradamon | | photo 90; "the S*kuradamon gate" | Sakuradamon |
| Ｒ本木 | R*ppongi | | photo 107 | Roppongi |

## Story terms
| JP | EN | max | notes | Avoid |
|---|---|---|---|---|
| アルバム | album / yearbook | | the photo album; 卒業アルバム (photo 84) = yearbook | |
| 夢 | dream / nightmare | | | |
| 人形 | doll / dummy / mannequin | | Yukari's doll is always doll; dummy only for the heads at step 93 | puppet |
| 藁人形 | straw doll | | step 75 | voodoo |
| お守り | charm | | (advice only) from the shrine: "protective charm", then "charm" | amulet, talisman |
| 札 | talisman | | the white paper talismans, steps 41 and 91; never charm | charm, amulet, bill |
| 厄払い | cleansing / cleansed / cleanse | | step 53, photo 51: "have a cleansing done" | exorcism |
| 御祓い / お祓い | purification / purified / purify | | (advice only) step 11, photo 19 | exorcism |
| 除霊 | exorcism / exorcised / exorcise | | photos 3 and 99, book title at 51 | |
| 座敷童子 / ザシキワラシ | zashiki-warashi | | lower case, both plural and singular; step 39, photo 37 | zashiki warashi, house spirit |
| ブレーカー | breaker | | "the breaker tripped" | fuse |
| 電動ノコギリ | chainsaw | | step 87; the picture is a chainsaw | electric saw, power saw |
| 日記 | diary | | Dad's and the priest's | journal |
| 女将 / 女将さん | proprietress | | step 57 | landlady, madam |
| 鯉 | carp / koi | | 鯉料理 = carp dishes; same fish in photo 55 | |
| ケータイ | phone | | | mobile |
| ファミ通 | Famitsu | | magazine | |
| 江戸時代 | Edo period / Edo-period | | | Edo era |

## Ghosts and folklore
| JP | EN | max | notes | Avoid |
|---|---|---|---|---|
| 霊 | ghost / spirit | | default ghost; spirit for the dead in a respectful tone | soul, phantom |
| 幽霊 | ghost | | | |
| 亡霊 | ghost | | photo 6 title, Oiwa | phantom, specter |
| 悪霊 | evil spirit | | | demon |
| 怨霊 | vengeful spirit | | | |
| 怨念 | grudge / hatred / resentment | | | |
| 浮遊霊 | wandering spirit | | photos 71 and 80 | |
| 地縛霊 | earthbound spirit | | photo 80 | |
| 生霊 | living ghost | | of a person still alive: photos 40, 61, 102, 107 | |
| 死霊 | ghost / spirit | | | |
| 霊感 | psychic / sixth sense / sensitive | | 霊感が強い = I'm sensitive to spirits; steps 13 and 81, photos 29 and 100 | |
| 霊能者 | psychic / medium | | photos 1 and 50 | |
| 成仏 | rest / moved on / move on / pass on / passed on / peace | | | Nirvana, Buddha |
| 呪ってやる | curse you / curse them / curse you all | | whisper: "I'll curse you"; the endings' last line too | damn you |

## Advice (not enforced)

### How the family addresses him (docs/decisions.md D15)
- He has no name. Yukari: "Onii-chan", dropped where English would drop it, also when she pleads or is possessed
  ("Onii-chan… help me…"). Mom: "honey" or "sweetie", often dropped. Dad: "son". The ghost girl of photo 98:
  "big brother". 兄さん (step 69): "Brother", ice cold.
- Mom's アンタ: no endearment at all, "you" with an edge. あなた to Dad: "dear"; お父さん to Dad: "dear" (step 97 too).

### Set phrases, the same every time
- くらい・・くらい = "It's dark… so dark…" (81, 91, 101). Broken off: ・・・い・・・・・・ = "…rk……", ・・・らい・・・くらい・・・ = "…dark… it's dark…".
- 絶対に許さない！！！ = "I'll never forgive you!!!" (81). Eaten letters, 絶・に許さ・い！！ (91) = "I'll n…ver forgi…e you!!". Photo 76 the same sentence.
- 許さない… = "I won't forgive you…". ノロッテヤル = "I'LL CURSE YOU". 見たな… (photos 58, 80, 84) = "You saw me…". 殺す = "I'll kill you".
- 見ぃーーつけた = "Fooound you" (87). あなたは死にましたゲームオーバーです = "You are dead. Game over." (69)
- 赤黒いあざ = "dark red bruise" (75, 91, 101, photo 73). 太い糸のようなもので縫われ = "sewn shut with something like thick thread" (81, 91).
- 嫌な予感がする = "I have a bad feeling." (99, five times). そっとしておこう = "I'd better leave her alone."
- あまり長居したくないな = "I don't want to stay here long." 特に変わった事はない = "Nothing unusual."
- 「これは？」に新しい写真が追加されました。 = "A new photo has been added to “What's This?”."
- お見せする写真は = "The photo you are about to see…". 〜でしょうか = a question or "I wonder if…", not always "Could it be…".
- みてはいけない inside the text (photos 5, 49, 79, 100): photo 100 names the game, so “Mite wa Ikenai”; elsewhere translate it ("things you must not see").

### Masked and blanked words
- ××県××市 = "XX City, XX Prefecture"; ××くん = plain "XX" in the newsreader's English, "XX-kun" elsewhere; 午前×時頃 = "around X a.m." (step 7). × is not in the fonts.
- 鬼○米英 (photo 58) = "the Anglo-American d*vils". Letters for people: Ｓ子 = S-ko, Ｋ君 = K-kun, Ａ君 = A-kun, Ｍちゃん = M-chan, Ｋさん = K-san, ＡとＨ = A and H.
- Letters only: Ａ港 = Port A, Ｎ小学校 = N Elementary School, Ｋ村 = K Village, Ｓ区 = S Ward, Ｍ線 = the M Line, Ｍ沢ダム = M Dam.
- Tokyo names that are not masked keep their usual English: Hamamatsucho, Shiba Park, Shinjuku, Ginza Line, Gaienmae, Musashi-Sakai, Keio Line, Inokashira-dori, Sangenjaya, Setagaya, Shibuya, Otemachi, Edo Castle; Hideyoshi Toyotomi, the Hojo clan, Lord Kira.

### Names that occur once
- ででおさん = Dedeo-san, ガバス = Gabasu (Famitsu's joke money), ピンキーストリート = Pinky Street, a Pinky, 邪神ヘバーン = the evil god Hebarn, シータ溝の口店 = the Theta shop in Mizonokuchi, ハナ = Hana, 香織 = Kaori.
- 桜の里の湯 / 梅の里の湯 (bath salts) = Cherry Village Spa / Plum Village Spa. ドッペルゲンガー = doppelganger, オーブ = orb, 餓鬼（ガキ） = gaki, a hungry ghost, ひな飾り = Girls' Day doll display, 灯ろう流し = floating lanterns, 首塚 = head mound, 鬼門 = the demon gate.
- Oiwa (photo 19) is the ghost of the Yotsuya story: "Oiwa" is her usual English name, masked here.

### Sound effects
- Translate them; no romaji. One or two English words, repeated about as long as the Japanese: コンコン = Knock, knock. / ドンドンドンドン = BANG BANG BANG BANG / ガチャ = Click. / ガチャガチャ = Rattle, rattle. / ガタガタ = Clatter, clatter. / ガシャーン = CRASH! / バターン、バタン = SLAM! / バタッ = Thud. / バタバタ = running feet: Thump-thump-thump. / ダンダンダン = Stomp, stomp, stomp. (falling downstairs, 69: Thud thud thud THUD) / ドンッ = THUD! / ブルブル = Bzzz, bzzz. / プツッ = Click. / ピッ = Beep. / カサカサ = Rustle, rustle. / ガサガサ = the swarm: Skitter skitter… / ガラガラ = Rattle, rattle. / グラグラ = Rumble. / ガリガリガリガリ = Grrrind! / ズズズ = Draaag. / ズバッ = Slash! / ガッ = Grab! / ブチッ = Rrrip. / ゴキッ = Crack. / フッ = Fft. / ペラッ = Flip.
- Screams: long vowels, one style: 僕 "Aaaaaagh!", Yukari "Eeeeek!" when startled, "Aaaaaaah!" when hurt. ＺＺＺ = "Zzz…".
- Animals: ホギャア (baby, 17) = "Waaah, waaah!", ニャ～ゴ…ワンワン = "Meooow… Woof, woof!", コン…コン (64: a fox) = "Yip… yip."
- Speech in katakana (アンタノセイヨ, ボクダケ, タスケテ, ジョウブツシタイ) is a voice that isn't human: FULL CAPITALS, no extra marks.

### Drawn labels, for the graphics work
- 全てよむ Read All, 次をよむ Next Page, 次をみる Next, 写真をみる View Photo, もどる Back, おわる Finish, 読みおわり Done Reading, はい Yes, いいえ No, 本当に？ Really?, 本当にいいの？ Are you sure?, まだみる… Keep looking…, もうみない Stop looking.
- ちがう… Wrong…, そこでは… Not there…, たりない… Not enough…, もっと… More…, ぬりすぎ… Too much…, でてる… Over the line…
- 1階 1st Floor, 2階 2nd Floor, 行きたい場所はどこですか？ Where do you want to go?

## Decisions from earlier batches
Reported by the translators, used the same way since:
- Story: 入り口 (under the bed) = hatch; 招き猫 = lucky cat; 闇医者 = underground doctor; 死の予言 = death prophecy;
  はんてん = padded hanten jacket; 遺産相続 = inheritance; 下駄箱 = shoe cupboard; 時代劇 = period drama;
  灯篭の様な = like a paper lantern; カビ臭い = smells moldy; いわくがある = have some kind of history;
  人形には力が宿る = Dolls have power in them; 気が付くと自室に居た = The next thing I knew, I was in my own room.
- Book titles, step 51: “Introduction to the Occult”, “Urban Legends”, “Ghost Photo Special”, “Cursed Doll Special”,
  “Directory of Exorcism Tools”; step 1: “Nana Natsume Photo Book”.
- Places: 外苑東通り = Gaien Higashi-dori; 人見街道 = Hitomi Kaido; 世田谷通り口 = Setagaya-dori exit; 両国 = Ryogoku;
  東京体育館 = Tokyo Metropolitan Gymnasium; 国立競技場 = National Stadium.
- Photos: 試遊台 = demo machine; 幽霊屋敷 = House of Ghosts; ご神体 = sacred object; 交通公園 = traffic park; 祟り = divine
  wrath; 鬼王 = Demon King; 戦国時代 = Warring States period; 落武者 = defeated samurai; 遊女 = courtesan; 大名 = feudal lord;
  キャバクラ = hostess club; 字一色 = All Honors, 大四喜 = Big Four Winds, ダブル役満 = double yakuman, ロン = ron.
