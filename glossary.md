# Glossary - Mite wa Ikenai

Binding for every translator and reviewer. Agents propose additions in reports; only the controller edits this file.

## Rulings (asked of the user once; options and reasons in docs/decisions.md)
- Honorifics: kept, hyphenated (Tanaka-san). Name order: Western (given name first).
- Romanisation source: official English names where they exist, else an earlier fan patch, else Hepburn without macrons.
- Credits: English.
- Register / flavour: horror; plain, tense prose.
- Abbreviations: full names and terms everywhere, prefer engine changes over shortening.

## Style rules
- Punctuation map: 「」 -> “...” (curly), 『』 -> ‘...’, ・・・ and …… -> … (one character), ― -> —, ！？ -> !?
  Apostrophes are plain '. No other character outside ASCII: the fonts have none.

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

## Places
| JP | EN | max | notes | Avoid |
|---|---|---|---|---|

## Items / skills / terms
| JP | EN | max | notes | Avoid |
|---|---|---|---|---|

## Decisions from earlier batches
