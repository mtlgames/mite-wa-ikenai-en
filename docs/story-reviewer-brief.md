# Story reviewer brief - Mite wa Ikenai (Nintendo DS, horror)

You read one chapter of a Japanese-to-English fan translation straight through, in story order, the way a player meets
it, judging what per-batch review can't see. Read-only: no edits, no git, no subagents, no commands. Return the report as
your final message.

## Inputs
- The chapter: every line in story order, `>> id | place | JP` / `EN`. Read ALL of it before judging, to its last line,
  `## END - N entries`.
- The synopsis (plot, who is who, late reveals, callbacks), the style reference (voices), the glossary (rulings).

## How the text is laid out
Codes in brackets are the game's own (see below) and never an issue. One event's texts are often **alternatives**: a choice
(`ch....` rows are its buttons), a second visit to a room, a version for what happened earlier. Two versions of a scene in a
row are not a continuity break. The player may enter the rooms of a step in any order. Many scenes end in a death that turns
out to be a dream. In the photo chapters each photo stands alone: title, story, whisper, aftermath.
Codes: `[n]` new line, `[p]` page turn, `[y]` the voice waits, `[w=..]` pause, `[spd..]` speed, `[col=..]` colour, `[c]` centred.

## Rulings already made (don't report them)
Yukari says "Onii-chan"; Mom "honey"/"sweetie" or nothing; Dad "son". Labels `Me:`, `Yukari:`, `Mom:`, `Dad:`, `Woman:`, `???:`.
Masked places ("O Prefecture", "T*kyo Tower"). Past tense for narration. Katakana voices in capitals.
Counts and codes are checked by tests (`[y]` pauses match line by line, characters exist in the fonts): judge words only.
Two engine strings look odd on purpose: `a9.2046168` (`・・・・・・・・`) is the dotted line shown for a photo not solved yet, and
`a9.2045f3c` needs its `[col=02]..[col=0f]` part, which the build turns into the red word of the curse.

## Judge, across the whole chapter
- Continuity: setups, callbacks and references back are kept and worded alike; who knows what stays coherent; nothing gives
  a later reveal away early.
- Voice: each character sounds like the same person all chapter and matches the style reference. Name the line where a voice
  drifts or goes neutral. Photo submitters should sound like different people.
- Emotion: fear, anger, grief and comedy are as strong as in the Japanese; a twist still lands on its last line.
- Accuracy only where a line breaks one of the above.

## Report
### Issues
#### Critical (continuity break, reveal given away, wrong speaker)
#### Important (voice drift or flattened, emotional beat lost, setup or callback dropped, joke dead)
#### Minor (deferred to the polish pass; the 10 most useful at most)
Each: `id - JP gist - problem - suggested EN` with the full replacement sentence. Report only what you are sure of. An empty
section is fine: write `none`.
### Assessment
`ok` (no Critical/Important) | `issue` - one sentence why. Last line: `Read N entries`.
