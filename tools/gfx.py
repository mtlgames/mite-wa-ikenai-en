"""Draw the English graphics text: gfx/<sheet>.png, one indexed picture per tile file (tools/gfxsheet.py).

    python -X utf8 tools/gfx.py [SHEET ..]        redraw all, or only these; compare sheet: work/gfx/compare/<sheet>.png

The build puts gfx/*.png into the ROM. Labels take their colours from the Japanese lettering they replace (profile()),
so every palette the game swaps in keeps working. Fonts: docs/fonts.md.
"""
import sys
from functools import cache

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

import fonts
import gfxdump
import gfxsheet

ROOT = gfxsheet.ROOT
OUT = ROOT / 'gfx'
COMPARE = ROOT / 'work/gfx/compare'
BRUSH = ROOT / 'fonts/KaushanScript-Regular.ttf'
SUPER = 8  # brush text is drawn this many times larger, then averaged down
REAL = {'evt_imglist_0573': 572, 'evt_imglist_0577': 576}  # palettes gfxdump's index pairs wrongly

SHEETS = {}


def sheet(*names):
    def add(fn):
        for name in names:
            SHEETS[name] = fn
        return fn
    return add


class Sheet:
    """px: colour indices (height, width); rgb: the palette bank it is drawn with."""

    def __init__(self, name):
        self.name = name
        archive = gfxsheet.archive(name[:-5])
        pal = REAL.get(name, gfxsheet.index()[name][0])
        self.image = gfxsheet.to_image(gfxsheet.entry(name), gfxdump.palette(archive[pal]), gfxsheet.BANKS.get(name, 0))
        self.old = np.array(self.image)
        self.px = self.old.copy()
        flat = self.image.getpalette()
        self.rgb = np.array(flat, float).reshape(-1, 3)
        self.used = np.unique(self.old)

    def save(self):
        im = Image.fromarray(self.px.astype(np.uint8), 'P')
        im.putpalette(self.image.getpalette())
        OUT.mkdir(exist_ok=True)
        im.save(OUT / f'{self.name}.png')
        COMPARE.mkdir(parents=True, exist_ok=True)
        both = Image.new('RGB', (im.width * 2 + 4, im.height), (255, 0, 255))
        both.paste(self.image.convert('RGB'), (0, 0))
        both.paste(im.convert('RGB'), (im.width + 4, 0))
        both.resize((both.width * 3, both.height * 3), 0).save(COMPARE / f'{self.name}.png')

    def nearest(self, colours, allowed=None):
        """The palette index closest to each RGB value."""
        allowed = self.used if allowed is None else np.array(allowed)
        d = ((colours[..., None, :] - self.rgb[allowed]) ** 2).sum(-1)
        return allowed[d.argmin(-1)]


# ---- lettering ----

def brush(lines, size, slant=0):
    """Coverage 0..1 of brush text, cropped to its ink; lines centred."""
    f = ImageFont.truetype(str(BRUSH), int(size * SUPER))
    step = int(size * SUPER * 1.02)
    wide = max(int(f.getlength(t)) for t in lines) + 6 * SUPER * 4
    im = Image.new('L', (wide, step * len(lines) + int(size * SUPER)), 0)
    d = ImageDraw.Draw(im)
    for n, t in enumerate(lines):
        d.text(((wide - f.getlength(t)) / 2, n * step), t, font=f, fill=255)
    if slant:
        im = im.rotate(slant, expand=True, resample=Image.BICUBIC)
    return crop_down(im)


def crop_down(im):
    x0, y0, x1, y1 = im.getbbox()
    w, h = -(-(x1 - x0) // SUPER), -(-(y1 - y0) // SUPER)
    fitted = Image.new('L', (w * SUPER, h * SUPER), 0)
    fitted.paste(im.crop((x0, y0, x1, y1)), ((w * SUPER - x1 + x0) // 2, (h * SUPER - y1 + y0) // 2))
    return np.array(fitted.resize((w, h), Image.BOX), float) / 255


def brush_fit(options, width, height, most, least=11, turn=False):
    """The largest brush text among the line splits in options that fits width x height."""
    for size in np.arange(most, least - .1, -.5):
        for lines in options:
            ink = brush(lines, size)
            if turn:
                ink = np.rot90(ink, -1)
            if ink.shape[1] <= width and ink.shape[0] <= height:
                return ink
    raise ValueError(f'{options} does not fit {width}x{height} at {least} px')


@cache
def bitmap_font(name):
    if name == 'serif':
        return fonts.serif(), 16
    if name == 'sans':
        return fonts.sans(), 11
    glyphs = dict(fonts.glyphs({'small': 'helvR08', 'tiny': '4x6'}[name], *{'small': (8, 11), 'tiny': (5, 7)}[name], {
        '\u201c': '"', '\u201d': '"', '\u2018': "'", '\u2019': "'"} | ({'\u2026': '.', '\u2014': '-'})))
    if name == 'tiny':  # 4x6 has no room for m and w: they come out as H. Five columns instead
        for char, art in (('m', '..... XX.X. X.X.X X.X.X X.X.X ..... .....'),
                          ('w', '..... X...X X.X.X X.X.X .X.X. ..... .....')):
            glyphs[ord(char)] = [[int(p == 'X') for p in row] for row in art.split()], 6
    return glyphs, {'small': 11, 'tiny': 7}[name]


def plain(text, name, tight=0):
    """Ink 0/1 of one line in a bitmap font; tight: pixels taken off each advance."""
    glyphs, height = bitmap_font(name)
    text = text.replace('\u2026', '...') if name in ('small', 'tiny') else text
    wide = {v: k for k, v in fonts.WIDE.items()}
    out = np.zeros((height, 400))
    x = 0
    for c in text:
        rows, advance = glyphs[wide.get(c, ord(c))]
        cell = np.array(rows, float)
        if c != ' ':
            out[:cell.shape[0], x:x + cell.shape[1]] = np.maximum(out[:cell.shape[0], x:x + cell.shape[1]], cell)
        x += advance - (tight if c != ' ' else 0)
    used = np.nonzero(out.any(0))[0]
    return out[:, used[0]:used[-1] + 1]


def paragraph(lines, name, step, align='c', tight=0):
    parts = [plain(t, name, tight) if t else np.zeros((1, 1)) for t in lines]
    w = max(p.shape[1] for p in parts)
    out = np.zeros((step * (len(lines) - 1) + max(p.shape[0] for p in parts), w))
    for n, p in enumerate(parts):
        x = {'l': 0, 'c': (w - p.shape[1]) // 2, 'r': w - p.shape[1]}[align]
        out[n * step:n * step + p.shape[0], x:x + p.shape[1]] = p
    return out


def place(ink, box, shape):
    """ink centred in box (x, y, w, h), on a canvas of the sheet's shape."""
    x, y, w, h = box
    left, top = x + (w - ink.shape[1]) // 2, y + (h - ink.shape[0]) // 2
    full = np.zeros(shape)
    if left < 0 or top < 0 or left + ink.shape[1] > shape[1] or top + ink.shape[0] > shape[0]:
        raise ValueError(f'text of {ink.shape[::-1]} leaves the sheet at {box}')
    full[top:top + ink.shape[0], left:left + ink.shape[1]] = ink
    return full


# ---- colours of the Japanese lettering ----

def distance(mask):
    """Pixels from each point to the nearest True."""
    return cv2.distanceTransform((~mask).astype(np.uint8), cv2.DIST_L2, 5)


def profile(px, box, dark):
    """(ink index, [index at 1, 2, .. px from the ink]) of the lettering in box; 0 is transparent."""
    x, y, w, h = box
    part = px[y:y + h, x:x + w]
    if dark:  # dark strokes, told from the dark rim by their depth
        padded = np.pad(part, 1)
        ink = (part > 0) & (part <= dark) & (distance(padded == 0)[1:-1, 1:-1] >= 3)
    else:
        ink = part >= 13
    index = np.bincount(part[ink]).argmax()
    d = np.rint(distance(ink)).astype(int)
    ring = []
    for k in range(1, 9):
        at = part[(d == k)]
        if not len(at) or np.mean(at == 0) > .55:
            break
        at = at[(at > 0) & (at < 12)] if not dark and (at < 12).any() else at[at > 0]  # not the ink's own soft edge
        ring.append(int(np.bincount(at).argmax()))
    return int(index), ring


def label(s, box, options, most, dark=0, margin=None, clear=True, turn=False, ring=None):
    """Replace the label in box by brush text with the same ink and glow; ring: a glow to use instead."""
    ink, measured = profile(s.old, box, dark)
    ring = ring or measured
    margin = len(ring) if margin is None else margin
    x, y, w, h = box
    text = brush_fit(options, w - 2 * margin, h - 2 * margin, most, turn=turn)
    cover = place(text, box, s.px.shape)
    if clear:
        s.px[y:y + h, x:x + w] = 0
    d = np.rint(distance(cover > .45)).astype(int)
    for k in range(len(ring), 0, -1):
        s.px[d == k] = ring[k - 1]
    near = ring[0] if ring else 0
    solid = cover > .1
    s.px[solid] = np.rint(near + (ink - near) * np.clip(cover[solid] * 1.25, 0, 1)) if near else ink


def erase(s, box, is_ink, grow=1, seed=1, donor=None):
    """Fill the lettering in box with the pixels around it (a nearby clean pixel for each, so dither survives);
    donor(px): which pixels may be copied."""
    x, y, w, h = box
    mask = np.zeros(s.px.shape, bool)
    mask[y:y + h, x:x + w] = is_ink(s.px[y:y + h, x:x + w])
    if grow:
        mask = cv2.dilate(mask.astype(np.uint8), np.ones((3, 3), np.uint8), iterations=grow).astype(bool)
        inside = np.zeros_like(mask)
        inside[y:y + h, x:x + w] = True
        mask &= inside
    rng = np.random.default_rng(seed)
    source = s.px.copy()
    ys, xs = np.nonzero(mask)
    if donor is not None:
        mask = mask | ~donor(s.px)
    for py, px in zip(ys, xs):
        for reach in range(1, 40):
            top, left = max(py - reach, 0), max(px - reach, 0)
            window = ~mask[top:py + reach + 1, left:px + reach + 1]
            if window.sum() >= 3:
                cy, cx = np.nonzero(window)
                near = np.argsort((cy + top - py) ** 2 + (cx + left - px) ** 2)[:4]
                k = near[rng.integers(len(near))]
                s.px[py, px] = source[top + cy[k], left + cx[k]]
                break


def write(s, box, lines, font, colour, step=None, align='c', tight=0, shadow=None, turn=False):
    """Bitmap-font text in one colour index; shadow: an outline index."""
    ink = paragraph(lines, font, step or {'serif': 18, 'sans': 12, 'small': 10, 'tiny': 7}[font], align, tight)
    ys = np.nonzero(ink.any(1))[0]
    ink = ink[ys[0]:ys[-1] + 1]
    if turn:
        ink = np.rot90(ink, -1)
    on = place(ink, box, s.px.shape) > 0
    if shadow is not None:
        s.px[cv2.dilate(on.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool)] = shadow
    s.px[on] = colour


def inpaint(s, mask, radius=4):
    """Remove art under mask from an 8 bpp picture; a little noise hides the smooth fill."""
    bgr = s.rgb[s.px].astype(np.uint8)
    filled = cv2.inpaint(bgr, mask.astype(np.uint8), radius, cv2.INPAINT_TELEA).astype(float)
    noise = np.random.default_rng(2).normal(0, 3, mask.shape)[..., None]
    s.px[mask] = s.nearest(np.clip(filled + noise, 0, 255)[mask])


def glow_text(s, ink, box, colour, glow, reach=7, strength=1.0):
    """Blend text with a soft glow into an 8 bpp picture."""
    cover = place(ink, box, s.px.shape)
    base = s.rgb[s.px]
    halo = cv2.GaussianBlur(cv2.dilate(cover, np.ones((reach, reach))), (0, 0), reach / 2.2)[..., None] * strength
    out = base * (1 - np.clip(halo, 0, 1)) + np.array(glow, float) * np.clip(halo, 0, 1)
    out = out * (1 - cover[..., None]) + np.array(colour, float) * cover[..., None]
    touched = (halo[..., 0] > .03) | (cover > 0)
    s.px[touched] = s.nearest(out[touched])


def grow(mask, n):
    return cv2.dilate(mask.astype(np.uint8), np.ones((2 * n + 1, 2 * n + 1), np.uint8)).astype(bool)


# ---- the sheets ----

@sheet('mainlist_0005', 'mainlist_0008', 'mainlist_0011')
def system_error(s):
    """Red lines over a dark face."""
    lines = {'mainlist_0005': ['The game data could not be loaded.', 'Turn off the power and', 'reinsert the DS Card.'],
             'mainlist_0008': ['The game data could not be saved.', 'Turn off the power and', 'reinsert the DS Card.'],
             'mainlist_0011': ['The backup data is corrupted.', 'The data will be erased.', 'Touch the screen.']}[s.name]
    rgb = s.rgb[s.px]
    text = np.zeros(s.px.shape, bool)
    text[66:142, 8:246] = (rgb[..., 0] > 70)[66:142, 8:246]
    red = np.bincount(s.px[text & (rgb[..., 0] > 140)]).argmax()
    inpaint(s, grow(text, 1))
    write(s, (0, 76, 256, 64), lines, 'serif', red, step=23)


def card(s, mask):
    inpaint(s, mask, 5)


@sheet('mainlist_0027', 'mainlist_0030')
def card_blue(s):
    """Dark blue brush letters in a white glow, across the left of the picture."""
    zone = np.zeros(s.px.shape, np.uint8)
    path = {'mainlist_0027': [(22, 20), (55, 60), (90, 95), (85, 140), (92, 178)],
            'mainlist_0030': [(15, 15), (40, 55), (75, 85), (100, 125), (118, 160), (128, 190)]}[s.name]
    cv2.polylines(zone, [np.array(path)], False, 1, 66)
    if s.name == 'mainlist_0027':  # the two dots of the second letter stand out to the right, over the face
        dots = [(98, 76), (112, 69), (128, 69), (130, 92), (120, 100), (120, 117), (102, 117)]
        cv2.fillPoly(zone, [np.array(dots)], 1)
    rgb = s.rgb[s.px]
    bright = rgb.max(-1) > 34
    inpaint(s, grow(zone.astype(bool) & bright, 2) & (cv2.dilate(zone, np.ones((5, 5))) > 0), 5)
    lines = {'mainlist_0027': ['Wrong\u2026'], 'mainlist_0030': ['Not', 'there\u2026']}[s.name]
    size, box = {'mainlist_0027': (48, (2, 40, 160, 110)), 'mainlist_0030': (50, (2, 40, 150, 120))}[s.name]
    ink = brush(lines, size, slant=-14)
    glow_text(s, ink, box, (38, 44, 82), (214, 222, 232), reach=9)


@sheet('mainlist_0033', 'mainlist_0036')
def card_green(s):
    """White letters in a green glow, in a row over the face."""
    rgb = s.rgb[s.px]
    white = np.zeros(s.px.shape, bool)
    white[112:144] = (rgb.min(-1) > 60)[112:144]
    inpaint(s, grow(white, 3), 4)
    text = {'mainlist_0033': 'Not enough\u2026', 'mainlist_0036': 'More\u2026'}[s.name]
    glow_text(s, brush([text], 34), (0, 104, 256, 48), (236, 246, 238), (16, 120, 66), reach=7, strength=.8)


@sheet('mainlist_0039', 'mainlist_0042')
def card_red(s):
    """White letters in a red glow."""
    column = np.zeros(s.px.shape, bool)
    column[:, 104:152] = True
    inpaint(s, column & (s.rgb[s.px].max(-1) > 24), 5)
    lines, box = {'mainlist_0039': (['Too', 'much\u2026'], (96, 46, 150, 100)),
                  'mainlist_0042': (['Over', 'the line\u2026'], (52, 46, 150, 100))}[s.name]
    glow_text(s, brush(lines, 40), box, (244, 236, 234), (150, 22, 16), reach=7, strength=.9)


# label, its line splits, normal cell, highlighted cell (docs/re/graphics.md)
BUTTONS = [([['Read All'], ['Read', 'All']], (0, 0, 80, 48), (80, 0, 80, 48)),
           ([['Next Page'], ['Next', 'Page']], (0, 48, 80, 48), (80, 48, 80, 48)),
           ([['Once', 'More']], (160, 0, 80, 48), (160, 48, 80, 48)),
           ([['Next']], (0, 96, 80, 48), (80, 96, 80, 48)),
           ([['View', 'Photo']], (0, 144, 80, 48), (80, 144, 80, 48)),
           ([['Back']], (0, 192, 48, 48), (48, 192, 48, 48)),
           ([['Finish']], (160, 96, 80, 48), (160, 144, 80, 48)),
           ([['Done', 'Reading']], (176, 192, 80, 48), (96, 192, 80, 48))]


@sheet('mainlist_0053')
def buttons(s):
    for options, normal, lit in BUTTONS:
        for (x, y, w, h), ring in ((normal, [6, 5, 3, 2]), (lit, [9, 9, 7, 3])):
            if options != [['Once', 'More']]:  # the others sit on the screen's bottom edge, which cuts their last rows
                s.px[y + 40:y + h, x:x + w] = 0
                h = 40
            label(s, (x, y, w, h), options, 24, ring=ring)


@sheet('mainlist_0064', 'mainlist_0067', 'mainlist_0070')
def paper_question(s):
    """Dark ink on the paper of the confirm dialog."""
    options = {'mainlist_0064': [['Are you sure?']], 'mainlist_0067': [['See the answer?']],
               'mainlist_0070': [['Erase all', 'the data?']]}[s.name]
    h, w = s.px.shape
    label(s, (0, 0, 132 if s.name == 'mainlist_0067' else w, h), options, 26, dark=4, margin=2, ring=[13])
    # the dialog slides over the paper: only the first 132 px of the second question were ever used


@sheet('mainlist_0073')
def yes_no(s):
    for text, y in (('Yes', 0), ('No', 56)):
        label(s, (72, y, 72, 56), [[text]], 28, ring=[7, 5, 3, 1])
        label(s, (144, y, 72, 56), [[text]], 28, dark=1, ring=[15, 14, 6, 4, 2])


@sheet('mainlist_0083')
def look_again(s):
    """Tall flames: the text runs down them."""
    for text, x, dark in (('Stop looking', 0, 0), ('Keep looking\u2026', 48, 0),
                          ('Stop looking', 96, 1), ('Keep looking\u2026', 144, 1)):
        label(s, (x, 0, 40, 112), [[text]], 22, dark=dark, margin=5, turn=True,
              ring=[15, 12, 7, 4, 2] if dark else [9, 7, 5, 3, 1])


@sheet('mainlist_0113', 'mainlist_0116', 'mainlist_0119')
def erase_notes(s):
    lines = {'mainlist_0113': [],
             'mainlist_0116': ['Once erased,', 'the data can never', 'be recovered.'],
             'mainlist_0119': ['Erasing the save data.', 'Do not turn off the power', 'or remove the DS Card.']}[s.name]
    h, w = s.px.shape
    s.px[:] = 0
    if s.name == 'mainlist_0113':  # its screen shows the lower five tile rows 24 px further down and 8 px to the right
        write(s, (0, 0, w, 40), ['Erasing the data deletes', 'everything you have saved.'], 'serif', 15, step=19)
        write(s, (0, 40, w - 16, 40), ['You can then paint over the', 'Ghost Photos from the start.'], 'serif', 15, step=19)
        return
    left = 8 if s.name == 'mainlist_0116' else 0  # its screen shows it 4 px left of the middle
    write(s, (left, 0, w - left, h), lines, 'serif', 15, step=19)


@sheet('mainlist_0122')
def erasing(s):
    label(s, (0, 0, 103, 46), [['Erasing']], 32, margin=4)


ICONS = {'NEW': ['1..1.111.1...1', '11.1.1...1...1', '1.11.11..1.1.1', '1..1.1...1.1.1', '1..1.111..1.1.'],
         'OK': ['.........1', '........1.', '1......1..', '.1....1...', '..1..1....', '...11.....']}


@sheet('mainlist_0138')
def list_marks(s):
    """New photo, spirit at rest (a check mark): white on black, 16 x 16."""
    for name, y in (('NEW', 24), ('OK', 48)):
        rows = np.array([[c == '1' for c in r] for r in ICONS[name]])
        cell = s.px[y:y + 16, 192:208]
        paper, ink = np.bincount(cell.ravel()).argmax(), 15
        cell[1:15, 1:15] = paper
        s.px[place(rows, (192, y, 16, 16), s.px.shape) > 0] = ink


@sheet('mainlist_0161')
def content_warning(s):
    grey, red = 15, 7
    s.px[:] = 1
    lines = ['This game contains scenes', 'that are violent', 'and grotesque.']
    white = paragraph(lines, 'serif', 20)
    on = place(white, (0, 0, 192, 64), s.px.shape) > 0
    s.px[on] = grey
    row = np.zeros_like(on)
    for line, word, top in ((lines[1], 'violent', 24), (lines[2], 'grotesque', 44)):
        whole = plain(line, 'serif').shape[1]
        left = (192 - white.shape[1]) // 2 + (white.shape[1] - whole) // 2
        end = whole - (plain('.', 'serif').shape[1] if line.endswith('.') else 0)
        row[top:top + 18, left + end - plain(word, 'serif').shape[1] - 1:left + end] = True
    s.px[on & row] = red


@sheet('mainlist_0164')
def title_menu(s):
    label(s, (0, 128, 136, 64), [['Ghost Photos']], 30)
    label(s, (0, 192, 128, 64), [['The Cursed House'], ['The Cursed', 'House']], 30)
    label(s, (144, 168, 96, 48), [['Options']], 26)
    label(s, (144, 216, 96, 40), [["What's This?"]], 24)


@sheet('mainlist_0171')
def option_menu(s):
    label(s, (0, 128, 152, 48), [['Erase Data']], 28)
    label(s, (0, 200, 136, 48), [['How to Play']], 28)


SMALL = {'GIVE': ['.11.1.1.1.111', '1...1.1.1.1..', '1.1.1.1.1.11.', '1.1.1.1.1.1..', '.11.1..1..111'],
         'UP': ['1.1.11.', '1.1.1.1', '1.1.11.', '1.1.1..', '111.1..'],
         'STOP': ['.11.111.111.11.', '1....1..1.1.1.1', '.1...1..1.1.11.', '..1..1..1.1.1..', '11...1..111.1..']}


def tiny_words(words, gap=2):
    rows = [np.array([[c == '1' for c in r] for r in SMALL[w]]) for w in words]
    w = max(r.shape[1] for r in rows)
    out = np.zeros((sum(r.shape[0] + gap for r in rows) - gap, w), bool)
    y = 0
    for r in rows:
        x = (w - r.shape[1]) // 2
        out[y:y + r.shape[0], x:x + r.shape[1]] = r
        y += r.shape[0] + gap
    return out


@sheet('mainlist_0023')
def command_icons(s):
    """The give-up and stop buttons of the photo screen: grey, then white, each with its own shadow colour."""
    for words, y in ((['GIVE', 'UP'], 0), (['STOP'], 56)):
        for x in ((0, 24) if y == 0 else (32, 56)):
            cell = s.old[y:y + 24, x:x + 24]
            colours = [c for c in np.bincount(cell[cell > 0]).argsort()[::-1] if (cell == c).any()]
            ink = max(colours[:2], key=lambda c: s.rgb[c].sum())
            shade = min(colours[:2], key=lambda c: s.rgb[c].sum())
            s.px[y:y + 24, x:x + 24] = 0
            on = place(tiny_words(words, 3), (x, y, 23, 23), s.px.shape) > 0
            s.px[np.roll(on, 1, axis=1)] = shade
            s.px[on] = ink


# ---- how-to pictures (192 x 144, 8 bpp) ----

def caption(s, old, box, text, align='l', clean=True):
    """Grey letters with a dark red shadow; old: the rectangle of the Japanese caption, painted over if clean."""
    if clean:
        x, y, w, h = old
        rgb = s.rgb[s.px]
        mask = np.zeros(s.px.shape, bool)
        part = rgb[y:y + h, x:x + w]
        mask[y:y + h, x:x + w] = (part.min(-1) > 62) & (part.min(-1) < 190) & (part.max(-1) - part.min(-1) < 60) | \
            (part[..., 0] > 40) & (part[..., 1] < 22)
        inpaint(s, grow(mask, 1), 3)
    ink = paragraph([text], 'serif', 18, align)
    on = place(ink, box, s.px.shape) > 0
    s.px[np.roll(on, (1, 1), (0, 1)) | np.roll(on, 1, 0)] = s.nearest(np.array([[70., 14, 14]]))[0]
    s.px[on] = s.nearest(np.array([[196., 180, 180]]))[0]


def give_up_icon(s, x, y):
    """The 24 x 24 give-up button inside a how-to picture."""
    cell = s.px[y + 2:y + 22, x + 2:x + 22]
    rgb = s.rgb[cell]
    letters = rgb.min(-1) > 95
    ink = np.bincount(cell[letters]).argmax()
    mask = np.zeros(s.px.shape, bool)
    mask[y + 2:y + 22, x + 2:x + 22] = grow(letters, 1)
    inpaint(s, mask, 3)
    s.px[place(tiny_words(['GIVE', 'UP'], 3), (x, y, 24, 24), s.px.shape) > 0] = ink


@sheet('mainlist_0802')
def howto_zoom(s):
    caption(s, (72, 38, 120, 20), (72, 38, 118, 20), 'Double-touch\u2026')
    caption(s, (4, 112, 102, 20), (4, 112, 102, 20), 'to zoom in or out')


@sheet('mainlist_0811', 'mainlist_0814', 'mainlist_0817', 'mainlist_0820')
def howto_buttons(s):
    old, other, box, text = {
        'mainlist_0811': ((92, 128, 100, 16), 'mainlist_0814', (89, 126, 103, 18), 'Command Button'),
        'mainlist_0814': ((0, 97, 101, 13), 'mainlist_0820', (2, 95, 80, 18), 'Zoom Button'),
        'mainlist_0817': ((92, 76, 100, 16), 'mainlist_0820', (94, 73, 98, 18), 'Paint Button'),
        'mainlist_0820': ((0, 19, 101, 18), 'mainlist_0817', (2, 12, 92, 18), 'Give Up Button')}[s.name]
    uncover(s, old, Sheet(other))
    caption(s, old, box, text, clean=False)
    give_up_icon(s, 84, 31)


def uncover(s, old, other):
    """Take what the Japanese caption hid from the sheet of another button: the same picture, its caption elsewhere."""
    x, y, w, h = old
    new = other.rgb[other.old]
    if s.name == 'mainlist_0811':  # the round button wears the colour of the chosen tool: bring it to this sheet's
        shown = np.s_[110:127, 81:104]
        a = np.c_[new[shown].reshape(-1, 3), np.ones(17 * 23)]
        fit = np.linalg.lstsq(a, s.rgb[s.old][shown].reshape(-1, 3), rcond=None)[0]
        cell = np.s_[110:140, 81:111]
        new[cell] = np.clip(np.c_[new[cell].reshape(-1, 3), np.ones(30 * 30)] @ fit, 0, 255).reshape(30, 30, 3)
    else:  # the chosen button has a white icon and white corners
        top = {'mainlist_0820': 31, 'mainlist_0817': 57, 'mainlist_0814': 83}[s.name]
        cell = new[top:top + 24, 84:108]
        cell[1:-1, 1:-1][cell[1:-1, 1:-1].min(-1) > 130] = (246, 238, 238)
        rows, cols = np.indices((24, 24))
        edge = np.minimum(rows, 23 - rows), np.minimum(cols, 23 - cols)
        cell[(np.minimum(*edge) == 0) & (edge[0] < 6) & (edge[1] < 7)] = (255, 255, 255)
    s.px[y:y + h, x:x + w] = s.nearest(new[y:y + h, x:x + w])


@sheet('mainlist_0176')
def howto_dialogue(s):
    """Two message boxes of the story, one behind the other."""
    # shortened from the game's own lines; the 4x6 font is unreadable here (m, w and N come out as H)
    for (x, y, w, h), box, lines in (((110, 56, 66, 18), (110, 54, 68, 20), ['Oh, right.', 'We moved.']),
                                     ((15, 87, 86, 14), (13, 85, 88, 20), ['Mom: "Do you', 'two want to eat?"'])):
        part = s.rgb[s.px][y:y + h, x:x + w]
        mask = np.zeros(s.px.shape, bool)
        mask[y:y + h, x:x + w] = part.min(-1) > 66
        ink = s.nearest(np.array([[214., 214, 222]]))[0]
        inpaint(s, grow(mask, 1), 3)
        write(s, box, lines, 'small', ink, step=9, align='l')


@sheet('mainlist_0179')
def howto_map(s):
    for box in ((20, 76, 26, 16), (42, 106, 24, 14)):
        erase(s, box, lambda p: s.rgb[p].sum(-1) < 330)
    light = s.rgb[s.px].sum(-1)  # the left end lies in shadow: ink is what is darker than the paper above it
    floor = np.zeros(s.px.shape, bool)
    floor[46:58, 8:22] = light[46:58, 8:22] < .85 * np.median(light[41:45, 8:22], 0)
    inpaint(s, grow(floor, 1), 3)
    brown = s.nearest(np.array([[60., 26, 10]]))[0]
    write(s, (12, 76, 42, 16), ['Bedroom'], 'small', brown)
    write(s, (43, 106, 22, 14), ['Hall'], 'small', brown)
    write(s, (12, 44, 24, 14), ['Floor'], 'small', brown)
    splat = Sheet('evt_imglist_0577')  # the same splash, 58 px further left and 25 px higher
    clean_splat(splat, 0)
    ys, xs = np.nonzero(grow(splat.px != splat.old, 1)[:, :64] & (splat.px[:, :64] > 0))
    s.px[ys + 25, xs + 58] = s.nearest(splat.rgb[splat.px[ys, xs]])
    exit_splat(s, (72, 34, 46, 34))


def clean_splat(s, x):
    """Take the white letters and their shadow off a splash of blood; its rim and pink shine stay."""
    box = (x + 25, 10, 27, 32)
    inside = distance(s.old == 0)[10:42, x + 25:x + 52] > 5

    def letters(p):
        c = s.rgb[p]
        return (c[..., 1] > 50) & (c[..., 0] - c[..., 1] < 70) | (c[..., 0] < 75) & inside
    body = np.bincount(s.old[s.old > 0]).argsort()[::-1][:3]
    body = [c for c in body if 75 <= s.rgb[c][0] < 130]  # the flat red, not its rim or shine
    erase(s, box, letters, grow=1, donor=lambda p: np.isin(p, body))


def exit_splat(s, box):
    """White letters on a splash of blood."""
    cover = place(brush(['Exit'], 19), box, s.px.shape)
    base = s.rgb[s.px]
    dark = grow(cover > .4, 1)
    base[dark] = (36, 0, 0)
    out = base * (1 - cover[..., None]) + np.array([255., 250, 250]) * cover[..., None]
    allowed = s.used[s.used > 0]
    s.px[dark | (cover > .1)] = s.nearest(out[dark | (cover > .1)], allowed)


@sheet('evt_imglist_0577')
def map_exit(s):
    for x in (0, 64):
        clean_splat(s, x)
        exit_splat(s, (x + 17, 14, 42, 26))


@sheet('mainlist_0823')
def howto_confirm(s):
    """The confirm dialog: the question, then the burning Yes and No."""
    rgb = s.rgb[s.px]
    question = np.zeros(s.px.shape, bool)
    question[42:70, 46:150] = (rgb.sum(-1) < 270)[42:70, 46:150]
    inpaint(s, grow(question, 2), 3)
    ink = place(brush(['Are you sure?'], 19), (46, 42, 104, 28), s.px.shape)[..., None]
    s.px[ink[..., 0] > .1] = s.nearest((s.rgb[s.px] * (1 - ink) + np.array([28., 8, 8]) * ink)[ink[..., 0] > .1])
    for text, box in (('Yes', (54, 82, 34, 20)), ('No', (102, 82, 38, 20))):
        x, y, w, h = box
        black, red, pale, dark = (s.nearest(np.array([c]))[0] for c in
                                  ([0., 0, 0], [170., 10, 25], [225., 150, 145], [15., 0, 0]))
        around = np.s_[y - 6:y + h + 6, x - 7:x + w + 7]
        part = s.rgb[s.px[around]]
        # the red glow, its pink edge and the dark hole, not the flames or the paper
        old = (part[..., 1] < 60) | (part[..., 0] - part[..., 1] > 24) & (part[..., 1] - part[..., 2] < 8)
        cross = np.array([[0, 1, 0], [1, 1, 1], [0, 1, 0]], np.uint8)
        old = cv2.morphologyEx(old.astype(np.uint8), cv2.MORPH_OPEN, cross)
        _, parts, stats, _ = cv2.connectedComponentsWithStats(old, connectivity=4)
        hole = (parts == 1 + stats[1:, cv2.CC_STAT_AREA].argmax()).astype(np.uint8)
        rim, _ = cv2.findContours(hole, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
        old = cv2.drawContours(hole, rim, -1, 1, cv2.FILLED).astype(bool)  # one hole, nothing left inside it
        s.px[around][old] = black
        ink = place(brush([text], 20), box, s.px.shape)
        away = distance(ink > .5)
        s.px[(away > 0) & (away <= 2.9)] = red
        s.px[(away > 0) & (away <= 1.5)] = pale
        s.px[ink > .5] = dark


# ---- the event dialog and the floor plan (4 bpp) ----

@sheet('evt_imglist_0558')
def event_confirm(s):
    """Two lines on a bloodstained paper; the game cuts the touch areas for Yes and No out of the same places."""
    for box in ((70, 56, 112, 44), (62, 102, 126, 42)):
        erase(s, box, lambda p: np.isin(p, (0, 1, 2, 5, 6, 8, 11)), grow=2, donor=lambda p: np.isin(p, (4, 7, 15)))
    ink = 1
    for text, box, size in (('Really?', (72, 60, 100, 40), 26), ('Yes', (68, 106, 42, 36), 24), ('No', (118, 106, 56, 36), 24)):
        cover = place(brush([text], size), box, s.px.shape)
        s.px[(grow(cover > .4, 1)) & (cover <= .4)] = 11
        s.px[cover > .4] = ink


@sheet('evt_imglist_0559')
def event_confirm_sprites(s):
    """The same picture, cut into twelve 64 x 64 sprites stored one after the other."""
    picture = Sheet('evt_imglist_0558')
    if not np.array_equal(sprites(picture.old), s.old):
        raise ValueError('evt_imglist 559 is not 558 cut into sprites')
    event_confirm(picture)
    s.px = sprites(picture.px)


def sprites(px):
    tiles = [px[r * 64 + ty * 8:r * 64 + ty * 8 + 8, c * 64 + tx * 8:c * 64 + tx * 8 + 8]
             for r in range(3) for c in range(4) for ty in range(8) for tx in range(8)]
    return np.block([tiles[k:k + 32] for k in range(0, len(tiles), 32)])


@sheet('evt_imglist_0571', 'evt_imglist_0573')
def floor_plan(s):
    basement = s.name.endswith('573')
    dark = 3
    rooms = [((36, 20, 20, 12), ['1st Floor'], (36, 20, 40, 12), 'small', {}),
             ((134, 20, 22, 12), ['2nd Floor'], (134, 20, 40, 12), 'small', {}),
             ((57, 39, 10, 15), ['Bath'], (53, 38, 16, 16), 'tiny', {}),
             ((81, 38, 17, 11), ['Entrance'], (71, 37, 38, 11), 'tiny', {}),
             ((102, 66, 21, 12), ['Stairs'], (101, 66, 23, 12), 'tiny', {}),
             ((50, 99, 15, 45), ['My', 'Room'], (42, 100, 32, 40), 'small', {}),
             ((96, 104, 11, 34), ["Yukari's", 'Room'], (82, 101, 40, 40), 'small', {}),
             ((176, 82, 20, 11), ['Hall'], (174, 82, 24, 11), 'small', {}),
             ((152, 110, 11, 17), ['Kitchen'], (152, 98, 11, 40), 'small', dict(turn=True)),
             ((174, 114, 44, 14), ['Dining Room'], (166, 112, 58, 18), 'small', {}),
             ((78, 154, 46, 14), ['Floor Plan'], (77, 153, 54, 16), 'sans', {})]
    if basement:
        rooms += [((144, 43, 30, 12), ['Basement'], (143, 43, 32, 12), 'tiny', {}),
                  ((178, 54, 22, 11), ['Bedroom'], (164, 64, 36, 10), 'tiny', {})]
    else:
        rooms.append(((156, 50, 24, 13), ['Bedroom'], (146, 48, 46, 16), 'small', {}))
    # the closets' small mark (押): the same rows a little further right are bare, shelf line included
    s.px[81:89, 40:47] = s.old[81:89, 47:54]
    s.px[82:88, 96:102] = s.old[82:88, 102:108]
    s.px[67:77, 102:122] = 12  # the stairs' hatching runs through the label: plain paper there
    for old, lines, box, font, extra in rooms:
        erase(s, old, lambda p: (p > 0) & (p <= 8), grow=1, donor=lambda p: p >= 9)
        write(s, box, lines, font, dark, step=11, **extra)
    question = (46, 166, 174, 22)
    erase(s, question, lambda p: np.isin(p, (15, 1)), grow=0)
    write(s, question, ['Where do you want to go?'], 'sans', 15, shadow=1)


def main(names):
    bad = []
    for name in names or SHEETS:
        s = Sheet(name)
        try:
            SHEETS[name](s)
        except ValueError as e:  # text that does not fit: report every sheet in one run
            bad.append(f'{name}: {e}')
            continue
        s.save()
    print(f'{len(names or SHEETS) - len(bad)} sheets in {OUT}', *bad, sep='\n')
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
