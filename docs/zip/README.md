# Mite wa Ikenai (みてはいけない) English translation, version {VERSION}

Unofficial English fan translation of **Mite wa Ikenai** (Nintendo DS, Dimple, 2008). This download holds only a
patch: you need your own dump of the Japanese game. No pre-patched ROMs.

## What is translated

The story, the ghost photo stories, choices, menus, system messages, text drawn as graphics, the staff roll and the DS
menu title. The title logo stays Japanese, and the voiced narration stays Japanese with English text. Honorifics are
kept; names are in Western order.

## How to patch

You need the unmodified Japanese dump (game code CNLJ):

{BASE}

Apply the `.xdelta` file with Delta Patcher (https://github.com/marco-calautti/DeltaPatcher) or:

    xdelta3 -d -s "Mite wa Ikenai.nds" MiteWaIkenai_EN_v{VERSION}.xdelta "Mite wa Ikenai (EN).nds"

The patched ROM should be:

{PATCHED}

## Playing

Tested in DeSmuME from a cold boot; not tested on real hardware. Start the game fresh: a savestate made on the
Japanese game keeps Japanese text and pictures in memory (in-game saves are fine). The game is played with the touch
screen.

## Known issues

None known. Please report problems at https://github.com/mtlgames/mite-wa-ikenai-en/issues

## Credits and disclosure

The game is (c) Dimple; this project is not affiliated with them. The translation was made with extensive AI
assistance (Claude by Anthropic).

Fonts: Times 14, Helvetica 10 and Helvetica 8 from the X.Org adobe-75dpi set, with this notice:

    Copyright 1984-1989, 1994 Adobe Systems Incorporated.
    Copyright 1988, 1994 Digital Equipment Corporation.

    Adobe is a trademark of Adobe Systems Incorporated which may be
    registered in certain jurisdictions.
    Permission to use these trademarks is hereby granted only in
    association with the images described in this file.

    Permission to use, copy, modify, distribute and sell this software
    and its documentation for any purpose and without fee is hereby
    granted, provided that the above copyright notices appear in all
    copies and that both those copyright notices and this permission
    notice appear in supporting documentation, and that the names of
    Adobe Systems and Digital Equipment Corporation not be used in
    advertising or publicity pertaining to distribution of the software
    without specific, written prior permission.  Adobe Systems and
    Digital Equipment Corporation make no representations about the
    suitability of this software for any purpose.  It is provided "as
    is" without express or implied warranty.

Drawn lettering uses Kaushan Script (SIL Open Font License 1.1) and the X.Org misc-misc 4x6 font (public domain).
