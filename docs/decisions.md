# Decisions

The user's rulings on scope, style and trade-offs, newest last. Read before asking the user anything; if a later
decision replaces one, mark the old one "replaced by D<n>" instead of deleting it. Binding term spellings live in
`glossary.md`; this file holds the why.

D1-D9 are the owner's standing answers, given in the run's prompt. D11-D17 and D19 were chosen by the agent under
D6, not asked: the owner may overrule them.

| # | Date | Question | Options offered | Decision and reason |
|---|---|---|---|---|
| D1 | 2026-12-26 | Honorifics and name order | keep (-san), drop; JP or Western order | Keep honorifics; Western name order (given name first) |
| D2 | 2026-12-26 | Romanization source for names | official art, earlier patch, Hepburn | Official English names where they exist, else an earlier fan patch, else Hepburn without macrons |
| D3 | 2026-12-26 | Credits | stay Japanese, translate | English |
| D4 | 2026-12-26 | Abbreviations | engine work first (default), abbreviate | Skill default: full names and terms, engine work before shortening |
| D5 | 2026-12-26 | Graphics text left in Japanese | none (default), list | Translate all of it (titles, menus, banners, cards); the Japanese logo stays only if there is no official English version |
| D6 | 2026-12-26 | Specs and plans | need approval, pre-approved | Pre-approved: go through every checkpoint without asking |
| D7 | 2026-12-26 | Saves the user already has | any, none | None: build the debug tool as usual |
| D8 | 2026-12-26 | Review agent for independent reviews | agent:model:effort | `antigravity:gemini-4-neon-high` through the skill's `review_agent.py` / `vqa.py` |
| D9 | 2026-12-26 | Publishing | release, stop before | Push commits to main. Never run `gh release create` or change the repo's visibility; stop at a verified release zip |
| D10 | 2026-12-26 | Slow commands | | Run independent slow parts side by side, keep check scripts to about a minute; never at the cost of a check or its reliability |
| D11 | 2026-12-26 | Direction of the top-screen text | vertical (letters turned or stacked), horizontal | Horizontal, 8 lines of 240 px: English does not read vertically |
| D12 | 2026-12-26 | Fonts | the game's 8 px monospace ASCII, new proportional glyphs | Times 14 for the top screen (keeps the brush-script gravity), Helvetica 10 for the message box; licences in `fonts.md` |
| D13 | 2026-12-26 | Typing speed | as in the original, 3 times | 3 times per character, so a page takes about as long as in Japanese and stays with the voice |
| D14 | 2026-12-26 | Ending's last line | keep in place, retype | Kept as in the original: `Congratulations` is wiped and typed again as the curse, so it must stay the sixth line |
| D15 | 2026-12-26 | How the family addresses the nameless narrator | "Bro", "Big Brother", "Onii-chan" | Yukari: "Onii-chan" (as D1 keeps honorifics; one form from teasing to dying). Mom: "honey"/"sweetie", often dropped. Dad: "son" |
| D16 | 2026-12-26 | Submitters and masked places | unmask, keep the letters | Masked as in the original: "A.T., O Prefecture", "T*kyo Tower" |
| D17 | 2026-12-26 | Drawn text | keep the brush style, plain font | Brush lettering (Kaushan Script) in the original's ink, glow and place; small labels in a pixel font. The title logo stays Japanese (survey, phase 1) |
| D18 | 2026-12-26 | Review agent | the skill's default, the harness's | Same as D8: `antigravity:gemini-4-neon-high`, repeated in the harness prompt |
| D19 | 2026-12-26 | Staff roll names | leave Japanese, romanize | Romanized, as D3 asks for English credits. Characters were read by matching the game's brush font; readings are the usual ones, so a person's own spelling may differ (least sure: Ryuta Taniya, Haibin Gong, the narrator Ryoei, Eisai Hirata, Taekuzu Misu) |
| D20 | 2026-12-26 | Review agent from phase 8 on | the skill's default, the harness's | `codex` (its own default model): the harness prompt names it and says it wins over D8 and D18 |
| D21 | 2026-12-27 | Publishing 1.0 | | The owner asked to publish 1.0, then clean up: repo made public, release `v1.0` created, `tools/clean.py --yes` run. For later versions D9 still holds: publish only when the owner asks |
