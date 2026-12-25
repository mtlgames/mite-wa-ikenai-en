# Decisions

The user's rulings on scope, style and trade-offs, newest last. Read before asking the user anything; if a later
decision replaces one, mark the old one "replaced by D<n>" instead of deleting it. Binding term spellings live in
`glossary.md`; this file holds the why.

D1-D9 are the owner's standing answers, given in the run's prompt.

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
