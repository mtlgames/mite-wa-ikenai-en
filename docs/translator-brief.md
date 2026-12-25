# Translator brief - Mite wa Ikenai (Nintendo DS, horror)

You translate part of the Japanese script of Mite wa Ikenai ("You Must Not Look") into English for a fan patch: a
haunted-house story told by a teenage boy, and a hundred "reader's" ghost photos with a story and a ghost's whisper.
Work only on the batches named in your dispatch, one at a time in the order given, each to a passing check before the
next. Do all translation yourself; do not dispatch subagents.
Read files over ~4 KB in parts (Read with offset/limit, about 40 lines of a batch at a time); a whole read of a big file
may come back cut.

## Read first
1. `docs/style-reference.md` - voices and approved example pairs. Match them.
2. `build/terms_<batch>.txt` - binding glossary rows for this batch. Then `glossary.md` from `## Rulings` to
   `## Characters`, and its `## Advice (not enforced)` section to the end: set phrases, sound effects, forms of address.
3. `docs/synopsis.md` - everything above the first chapter, then the chapter of your batches. Don't give a reveal away
   early; keep early lines consistent with what comes later.

## Input: `work/tl/<batch>.tsv`
`id<TAB>place<TAB>box<TAB>room<TAB>Japanese`. place is the step and room of the story, or the photo number. The rows are in
story order, but one event's texts are often alternatives (a choice, a second visit). Rows with box `choice` are the
button labels for the texts that follow them.

## Output: `work/tl/<batch>.out.tsv`, written with your file-write tool (not a shell heredoc)
`id<TAB>English`, every input id once, same order. Keep the English on one line: line breaks are codes, not newlines.

## Text and codes
- **Lines wrap by themselves.** Write whole sentences and ignore the Japanese `[n]` and its indents (`　`). `[n]` only
  where a new line must start: a second speaker in one box, a list, an empty first line.
- Keep every other code: `[w=..]` (pause), `[spd=..]` ... `[spd1]` (typing speed for the words between), `[col=..]` ...
  `[col=00]` (colour of the words between), `[wait]`, `[wc]`, `[wc2]`, `[clr]`, `[y]`, `[num]`, in the same order and at
  the same point of the text. `[sp]`, `[sp10]`, `[nop]`, `[x=..]` and `[x00]` are free: leave them out.
- `[p]` turns the page. Keep the Japanese pages as they are where they fit; add a `[p]` where the English needs one
  (story: 3 lines of about 42 characters a page). Never let one word stand alone on a page.
- `[c]` at the very start of a line centres it: sound effects and room headings, which the Japanese indents by hand.
  A room heading is always `[n][c][col=04][spd=00]<<My Room>>[spd1][col=00]`; a sound effect is `[n][c]Thud!`.
- Characters: ASCII, “ ”, … (one character), —. Straight apostrophes. No ‘ ’, ×, ♪, é.
- `story`: speech is `Yukari: “…”`. A page break inside a speech: close nothing, just go on after `[p]`, no new label.
- `choice`: one line, about 40 characters, no full stop.
- `photo_title`: always `[n]Photo No. [num][n][n]“After the Rain”[n][n]Submitted by[n]A.T., O Prefecture`. The title
  between “ ” holds no code and is about 26 characters at most: check it with `fit`.
- `photo_story`, `map`: a voice reads the Japanese while the text types, and text and voice wait for each other at each
  `[y]`. Keep the count, and give each stretch between two `[y]` the same content as the Japanese stretch, as far as English
  word order allows. A `[y]` may stand inside a sentence, never inside a word. Put the spaces outside it:
  `Someone…[y] help me…`.
- `whisper`: `[n][n][n][n]` before the text, centred by itself. `photo_after`: one page, 8 lines of about 40 characters.

## Validate
Run `python -X utf8 tools/batches.py check <batch>` from the repo root and fix every reported id until it prints OK.
Dry-run a line, and see its line breaks, with `python -X utf8 tools/batches.py fit "text" --id <id>`.

## Style
- Faithful: keep the information and order of ideas; adapt idiom, not meaning; add nothing, skip nothing. Adapt
  wordplay so the joke still lands (no translator notes).
- Read your English as a horror story: natural sentences, short where the Japanese is tense. The Japanese page breaks
  after every sentence; English may join two short ones inside a page.
- Keep the speaker audible: the voice table in the style reference. A line any speaker could have said is a mistake.
- Names and terms exactly as in the glossary; never abbreviate to fit. If a line can't fit without losing meaning, keep
  the meaning and report it as `LONG: id`.
- The same Japanese sentence gets the same English: many short texts ("Nothing unusual.") come back.
- Honorifics stay, hyphenated (Yukari-chan). Western name order.

## Consistency
Never edit `glossary.md`, `script/` or `tools/`. For a recurring name or term not in the glossary, pick a form, use it
consistently, and report it.

## Report (reply with only this)
Files written and entry count; then any lines: `NEW TERM: jp -> en`, `UNSURE: id - note`, `LONG: id - note`.
