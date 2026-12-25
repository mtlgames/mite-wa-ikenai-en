# Fonts

Every font or glyph sheet the build reads ends up inside the released patch, so its licence must allow that. One row
per file; a font with no known licence doesn't go into a release.

| File | Source (URL, version) | Licence | Redistributable in a patch | Used for | Changes made |
|---|---|---|---|---|---|
| fonts/timR14.bdf | X.Org, https://gitlab.freedesktop.org/xorg/font/adobe-75dpi (master, 2026-12-26) | Adobe/DEC permissive notice, `fonts/COPYING-adobe-75dpi.txt` | yes, with the notice in the release README | top screen, photo lists (font_tate, font_yoko) | `tools/fonts.py`: 4 px space |
| fonts/helvR10.bdf | same | same | yes, same condition | message box, choices (sjisCode) | `tools/fonts.py`: 4 px space, straight quotes |
| fonts/helvR08.bdf | same | same | yes, same condition | drawn labels: floor plan, how-to pictures, command icons (`tools/gfx.py`) | none |
| fonts/4x6.bdf | X.Org misc-misc, https://gitlab.freedesktop.org/xorg/font/misc-misc (master, 2026-12-26) | public domain, `fonts/COPYING-misc-misc.txt` | yes | the smallest drawn labels (`tools/gfx.py`) | none |
| fonts/KaushanScript-Regular.ttf | Google Fonts, https://github.com/google/fonts/tree/main/ofl/kaushanscript | SIL OFL 1.1, `fonts/OFL-KaushanScript.txt` | yes: only drawn letters go into the patch, not the font | brush lettering of the menus, buttons and cards (`tools/gfx.py`) | none |

Proof sheet: `python -X utf8 tools/fonts.py OUT.png`.
