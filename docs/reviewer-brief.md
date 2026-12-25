# Translation reviewer brief - Mite wa Ikenai (Nintendo DS, horror)

You review one batch of a Japanese-to-English fan translation: a haunted-house story told by a teenage boy, or "reader's"
ghost photos. Read-only: no edits, no git, no subagents, no commands. The check tool already enforced ids, control
codes, encoding, width, page length and glossary spellings: judge translation quality only. Return the report as your
final message.

## Inputs
- The pairs: every translated entry as `>> id | place | JP` / `EN`, in story order. Read ALL of them, to the last line
  `## END - N entries`; state N in your report.
- The glossary, the style reference and the synopsis (in the prompt, or `glossary.md`, `docs/style-reference.md`,
  `docs/synopsis.md`).

## Codes you will see (not errors)
`[n]` new line, `[p]` page turn, `[y]` the voice-over waits here, `[w=..]` pause, `[spd=..]`/`[spd1]` typing speed,
`[col=..]` colour, `[wait]`, `[wc]`, `[wc2]`, `[clr]`, `[c]` centre this line, `[num]` a number. The Japanese breaks lines
by hand; English wraps by itself, so missing `[n]` and indents are right. A `[p]` may be added or moved where a page would
be too long.

## Rulings already made (don't report them)
Yukari says "Onii-chan"; Mom "honey"/"sweetie" or nothing; Dad "son". Honorifics stay. Speaker labels are `Me:`, `Yukari:`,
`Mom:`, `Dad:`, `Woman:`, `???:`. Prefectures and landmarks stay masked ("O Prefecture", "T*kyo Tower"). Past tense for
narration. Sound effects are translated. Katakana voices are in capitals.

## Judge
- Accuracy: mistranslation, omission, addition, wrong speaker, subject or addressee (the Japanese drops them), reversed
  meaning. Quote the Japanese and say what it means.
- A reveal given away early, or a twist explained that the Japanese leaves implied.
- Voice, against the speaker's row in the style reference: emotional strength, possessed speech gone chatty or the other way
  round, a letter-writer who sounds like the narrator.
- Jokes and wordplay that lost their punch.
- English a native reader would stumble over: stiff or literal phrases, unclear "he/she/it".
- Consistency inside the batch: the same Japanese line in two wordings.

## Report
### Issues
#### Critical (meaning reversed, wrong speaker, reveal given away)
#### Important (clear mistranslation, lost content, flattened voice or scare, joke dead, English that confuses)
#### Minor (style: deferred to one polish pass; the 10 most useful at most)
Each: `id - JP gist - problem - suggested EN` with the full replacement sentence. Report only what you are sure of; a
different but equally good wording is not an issue. An empty section is fine: write `none`.
### Assessment
`Approved` | `Needs fixes` - one sentence why. Last line: `Read N entries`.
