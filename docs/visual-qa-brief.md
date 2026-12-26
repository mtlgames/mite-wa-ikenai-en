# Visual-QA reviewer brief - Mite wa Ikenai (NDS horror game)

You review sheets of screenshots from the English build and give each sheet a verdict. Read-only: no edits, no git, no
subagents. The controller adds this file's text from "Judge" on to each request, with the glossary and the sheets.

## Judge

The game: ghost photos sent in by readers ("Photo No. 6", a title, who sent it, a narrated story, an explanation), and a
story about a cursed house told by a nameless boy. A DS frame is two screens, the top one above the lower one.

What the sheets are:
- `text/box_*`: the story's message box, one tile a page, each under a yellow caption: string id, page, scene (ours, not
  the game's). Box limits: 3 lines, about 206 px, the arrow or heart at its lower right corner.
- `text/choice_*`: the choice buttons, 2 or 3, one line each, left-aligned in their bars.
- `text/top_*`: the top screen's text: photo titles (centred), stories and explanations (left-aligned from the upper
  left corner, up to 8 lines), whispers (centred).
- `scenes/scene_*`: whole frames of the menus, tutorials, photo screens, rooms and system windows. Where a second
  picture is given, it is the original Japanese game at the same place.

Read every line of every tile. An `issue` is any of:
- Japanese still visible (outside the exceptions below);
- text overflowing a box, clipped by a frame, or running off screen; a line drawn over another;
- text off-centre where it is meant centred: a photo title, a whisper, a label in its button;
- garbage tiles, wrong or missing glyphs, a missing first letter or a missing space, stray pixels across letters;
- broken line breaks: a word split mid-line, a one-word last line of a sentence that runs over several lines, a page
  that ends mid-sentence where the next page is not its natural continuation;
- an empty tile, where text belongs;
- text left over from the page before; Japanese strokes left beside or behind English;
- a spelling or grammar mistake, a missing full stop or quote mark, a sentence that makes no sense;
- a name that differs from the glossary.

Name the tile (its caption) and quote the text for each problem. A defect that repeats is an `issue` on every sheet it
shows on. "Looks systematic", "minor" or "nit" is never a reason for `ok`.

Standing non-bugs, `ok`:
- a black lower screen under a text page, a frame that is still fading in or out, a dark or bloody picture;
- photo stories and explanations left-aligned with a ragged right edge; a page break between two sentences;
- a photo title that shows a masked place or initials ("A.T., O Prefecture", "T*kyo Tower"): masked on purpose;
- "I'll curse you" scattered all over the ending, over other text and cut by the screen edges: the game does that;
- the Japanese logo of the title screen, and Japanese writing inside photos and painted scenery (signs, talismans,
  gravestones): kept on purpose;
- a hidden photo title shown as dots in the photo list; a tile whose background differs from the scene it belongs to;
- sentences cut off with "…", broken words and shouting in horror scenes; sentence fragments without a verb, in dialogue
  and in the narrated photo stories ("One afternoon, a snapshot of a coworker."): the wording had its own reviews;
- buttons with slanted brush lettering and a glow, vertical words turned sideways on flame-shaped buttons;
- tiles from a `view<N>` scene: the string viewer draws the text at its place without the box behind it, over whatever
  room is open, and the clenched hand at the right is the game's pointer; ignore how text and room overlap there;
- the page "Skitter skitter…" (ev0733.04), shot a moment before its last two letters;
- the empty page ev1707.05, blank in Japanese too; "Next…" above the title of the photo to come (`photo_end`);
- anything the original shows the same way.
