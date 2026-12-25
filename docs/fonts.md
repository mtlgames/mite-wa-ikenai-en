# Fonts

Every font or glyph sheet the build reads ends up inside the released patch, so its licence must allow that. One row
per file; a font with no known licence doesn't go into a release.

| File | Source (URL, version) | Licence | Redistributable in a patch | Used for | Changes made |
|---|---|---|---|---|---|
| fonts/timR14.bdf | X.Org, https://gitlab.freedesktop.org/xorg/font/adobe-75dpi (master, 2026-12-26) | Adobe/DEC permissive notice, `fonts/COPYING-adobe-75dpi.txt` | yes, with the notice in the release README | top screen, photo lists (font_tate, font_yoko) | `tools/fonts.py`: 4 px space |
| fonts/helvR10.bdf | same | same | yes, same condition | message box, choices (sjisCode) | `tools/fonts.py`: 4 px space, straight quotes |

Proof sheet: `python -X utf8 tools/fonts.py OUT.png`.
