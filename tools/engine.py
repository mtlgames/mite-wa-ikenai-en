"""ARM9 patches: English text drawn horizontally, at a readable pace, by routines that only knew Japanese.

apply(rom, strings) edits rom.arm9 in place. Every patch names the instructions it replaces and refuses to run on
anything else. docs/re/engine.md explains each one.
"""
import re
import struct
from functools import cache

import keystone
from capstone import CS_ARCH_ARM, CS_MODE_ARM, Cs

import fonts
import textfmt
from extract import ARM9_BASE as BASE

CANVAS = 0x2046b80    # pointer to the top screen's text canvas
DRAW_WIDE = 0x2004adc  # (canvas, u16 string, x, y, [sp] colour, [sp+4] layer): one horizontal line
LEFT, TOP = 8, 10     # where the top screen's text starts
ENDING_Y = TOP + 18 * 5  # the ending's sixth line, wiped and typed again (congratulations.c)

# one instruction each: address, what is there, what replaces it
SINGLE = [
    # set_text(context, string, x, y, flags): bit 0 of the flags is "vertical"
    (0x20103ac, 'mov ip, #0xb', 'mov ip, #0xa'),     # narration.c, the photo story
    (0x20103b4, 'mov r2, #0xec', f'mov r2, #{LEFT}'),
    (0x2010ff8, 'mov ip, #0xb', 'mov ip, #0xa'),     # explanation.c, after a photo is solved
    (0x2011000, 'mov r2, #0xec', f'mov r2, #{LEFT}'),
    (0x20115f8, 'mov ip, #3', 'mov ip, #2'),         # phototitle.c
    (0x2011600, 'mov r2, #0xec', f'mov r2, #{LEFT}'),
    (0x2013098, 'mov r0, #1', 'mov r0, #0'),         # successDirect.c, the whisper
    (0x20130a4, 'mov r2, #0xec', f'mov r2, #{LEFT}'),
    (0x2016260, 'mov r0, #3', 'mov r0, #2'),         # photoEnd.c, the next photo's title
    (0x201626c, 'mov r2, #0xec', f'mov r2, #{LEFT}'),
    (0x2019108, 'mov ip, #0xb', 'mov ip, #0xa'),     # famousPlace.c, the map screens
    (0x2019110, 'mov r2, #0xec', f'mov r2, #{LEFT}'),
    (0x201cb74, 'mov r0, #0xb', 'mov r0, #0xa'),     # interfaceManual.c, how to play
    (0x201cb80, 'mov r2, #0xec', f'mov r2, #{LEFT}'),
    (0x201ee64, 'mov r0, #0xb', 'mov r0, #0xa'),     # explanationEvent.c, the story introduction's four pages
    (0x201ee70, 'mov r2, #0xe4', f'mov r2, #{LEFT}'),
    (0x201f100, 'mov ip, #0xb', 'mov ip, #0xa'),
    (0x201f108, 'mov r2, #0xec', f'mov r2, #{LEFT}'),
    (0x201f354, 'mov ip, #0xb', 'mov ip, #0xa'),
    (0x201f35c, 'mov r2, #0xe4', f'mov r2, #{LEFT}'),
    (0x201f5fc, 'mov ip, #0xb', 'mov ip, #0xa'),
    (0x201f604, 'mov r2, #0xec', f'mov r2, #{LEFT}'),
    # congratulations.c: the first text, then its last line wiped and typed again four times
    (0x201aad4, 'mov r0, #1', 'mov r0, #0'),
    (0x201aae0, 'mov r2, #0xec', f'mov r2, #{LEFT}'),
    (0x201ab58, 'mov ip, #1', 'mov ip, #0'),
    (0x201ac7c, 'mov r0, #1', 'mov r0, #0'),
    (0x201ad58, 'mov r0, #1', 'mov r0, #0'),
    (0x201ae48, 'mov r0, #1', 'mov r0, #0'),
    # a typed character every 3 ticks instead of 1: English takes over twice the characters
    (0x2005230, 'add r0, r1, #1', 'add r0, r1, #3'),
    # the space, and the 0F 02 code
    (0x20056a4, 'addeq r1, r1, #6', f'addeq r1, r1, #{fonts.SPACE}'),
]
# (wipe: y1, x0, y0, x1; set_text: x, y) of the four retyped lines
for y1, x0, y0, x1, x, y in ((0x201ab20, 0x201ab2c, 0x201ab34, 0x201ab38, 0x201ab60, 0x201ab64),
                             (0x201ac38, 0x201ac44, 0x201ac4c, 0x201ac50, 0x201ac88, 0x201ac8c),
                             (0x201ad14, 0x201ad20, 0x201ad28, 0x201ad2c, 0x201ad64, 0x201ad68),
                             (0x201ae04, 0x201ae10, 0x201ae18, 0x201ae1c, 0x201ae54, 0x201ae58)):
    SINGLE += [(y1, 'mov r1, #0xc0', f'mov r1, #{ENDING_Y + 18}'), (x0, 'mov r1, #0x50', 'mov r1, #0'),
               (y0, 'mov r2, #0', f'mov r2, #{ENDING_Y}'), (x1, 'mov r3, #0x70', 'mov r3, #0x100'),
               (x, 'mov r2, #0x68', f'mov r2, #{LEFT}'), (y, 'mov r3, #0xa', f'mov r3, #{ENDING_Y}')]
# the curse scattered over the ending, five blocks: random x and y ranges for a wide line, then the flags
for x, y, flags in ((0x201af8c, 0x201af9c, 0x201afdc), (0x201b04c, 0x201b05c, 0x201b09c),
                    (0x201b10c, 0x201b11c, 0x201b15c), (0x201b1cc, 0x201b1dc, 0x201b21c),
                    (0x201b28c, 0x201b29c, 0x201b2dc)):
    SINGLE += [(x, 'mov r1, #0xe0', 'mov r1, #0x90'), (y, 'mov r1, #0x80', 'mov r1, #0x98'),
               (flags, 'mov r0, #1', 'mov r0, #0')]
# the choice labels' u16 copies: 2n+1 bytes hold n/2 Japanese characters, but not n English ones and their end
SINGLE += [(a, 'add r1, r1, #1', 'add r1, r1, #2') for a in (0x2027e64, 0x2027e88, 0x2027ef4, 0x2027f18, 0x2027f38)]


@cache
def _tools():
    md = Cs(CS_ARCH_ARM, CS_MODE_ARM)
    md.skipdata = True
    return keystone.Ks(keystone.KS_ARCH_ARM, keystone.KS_MODE_ARM), md


def assemble(source, address):
    code, _ = _tools()[0].asm(re.sub(r'\s*\n\s*', '; ', source.strip()), address)
    return bytes(code)


def disassemble(data, address):
    return [f'{i.mnemonic} {i.op_str}'.strip() for i in _tools()[1].disasm(data, address)]


def wide(text):
    """Script text without codes as the u16 string the draw routine takes."""
    out = []
    for kind, data, *_ in textfmt.tokens(textfmt.encode(text)):
        if kind == 'code':
            raise ValueError(f'{text!r}: control codes do not work in this line')
        out.append(int.from_bytes(data, 'big'))
    return struct.pack(f'<{len(out) + 1}H', *out, 0)


def width(text):
    font = fonts.serif()
    return sum(font[c][1] for c in struct.unpack(f'<{len(wide(text)) // 2}H', wide(text))[:-1])


class Arm9:
    def __init__(self, rom):
        self.rom = rom
        self.code = bytearray(rom.arm9)

    def read(self, address, size):
        return bytes(self.code[address - BASE:address - BASE + size])

    def write(self, address, data):
        self.code[address - BASE:address - BASE + len(data)] = data

    def word(self, address, old, new):
        if self.read(address, 4) != struct.pack('<I', old):
            raise ValueError(f'{address:#x}: expected the word {old:#x}')
        self.write(address, struct.pack('<I', new))

    def block(self, start, end, first, source):
        """Replace the instructions in [start, end), the first of which must be `first`; pad with nops.
        Returns the free bytes after the code as (address, end), jumped over."""
        found = disassemble(self.read(start, 4), start)[0]
        if found != first:
            raise ValueError(f'{start:#x}: expected {first!r}, found {found!r}')
        data = assemble(source, start)
        if len(data) > end - start:
            raise ValueError(f'{start:#x}: {len(data)} bytes of code for {end - start}')
        free = start + len(data)
        if free < end:
            data += assemble(f'b #{end:#x}', free)
            free += 4
        self.write(start, data.ljust(end - start, b'\0'))
        return free, end

    def put(self, free, data):
        """Store data in a free range; returns its address and the range that is left."""
        start, end = free
        if start + len(data) > end:
            raise ValueError(f'{start:#x}: {len(data)} bytes of data for {end - start}')
        self.write(start, data)
        return start, ((start + len(data) + 3) & ~3, end)


def draw_line(arm9, start, end, first, literals, x, y):
    """Replace a character loop by one DRAW_WIDE call; canvas and string literals are PC-relative."""
    canvas, string = literals
    source = f'''
        mov r2, #0xf
        str r2, [sp]
        mov r2, #0x1e
        str r2, [sp, #4]
        ldr r0, [pc, #{canvas - (start + 16) - 8}]
        ldr r0, [r0]
        ldr r1, [pc, #{string - (start + 24) - 8}]
        mov r2, #{x}
        mov r3, #{y}
        bl #{DRAW_WIDE:#x}'''
    return arm9.block(start, end, first, source)


def newline(arm9):
    """0F 04: horizontal only, and a line pitch of 18 px in the 16 px font (22 before), 17 in the 11 px one as before:
    17 + height / 16. r1 is the font's height here."""
    arm9.block(0x200573c, 0x2005770, 'beq #0x2005758', '''
        lsr r1, r1, #4
        add r1, r1, #17
        ldr r2, [r0, #0x14]
        str r2, [r0, #0x1c]
        ldr r2, [r0, #0x20]
        add r1, r2, r1
        str r1, [r0, #0x20]''')


def list_title(arm9):
    """The photo list draws a title's characters between 「 and 」: two-byte ones only, until now one-byte ones too."""
    arm9.block(0x2022110, 0x20221a0, 'ldrbeq r0, [sl, #1]', '''
        cmp r1, #0x81
        ldrbeq r0, [sl, #1]
        cmpeq r0, #0x76
        beq #0x20221ac
        cmp r1, #0x20
        addlo sl, sl, #1
        blo #0x20221a0
        cmp r1, #0x81
        blo draw
        cmp r1, #0xa0
        ldrblo r3, [sl, #1]!
        orrlo r1, r3, r1, lsl #8
        blo draw
        cmp r1, #0xe0
        ldrbhs r3, [sl, #1]!
        orrhs r1, r3, r1, lsl #8
        draw:
        add sl, sl, #1
        str sb, [sp]
        str r8, [sp, #4]
        mov r0, r5
        mov r2, r4
        mov r3, r7
        bl #0x20049bc
        mov r2, r0
        mov r0, r5
        mov r1, r6
        bl #0x2004d48
        add r4, r4, r0''')


def drawn_strings(arm9, strings):
    """The four lines the code draws itself, a character at a time: 時間切れです… twice, 次は…, 呪ってやる."""
    nop = assemble('nop', 0)
    time_up, following, curse = strings['time_up'], strings['next'], strings['curse']
    x = (256 - width(time_up)) // 2
    for convert, start, end, canvas, string, old in (
            (0x20159cc, 0x20159ec, 0x2015a40, 0x2015a9c, 0x2015a98, 0x2045dc0),
            (0x201fa4c, 0x201fa6c, 0x201fac0, 0x201fb08, 0x201fb04, 0x2046044)):
        arm9.write(convert, nop)  # the copy to u16 on the stack, which holds 7 characters
        free = draw_line(arm9, start, end, 'mov sl, #0', (canvas, string), x, 64)
        address, _ = arm9.put(free, wide(time_up))
        arm9.word(string, old, address)
    arm9.write(0x20161ac, nop)
    free = draw_line(arm9, 0x20161cc, 0x2016220, 'mov sl, #0', (0x201636c, 0x2016368), LEFT, TOP)
    address, free = arm9.put(free, wide(following))
    arm9.word(0x2016368, 0x2045e14, address)

    # the curse over the game-over screen: (string, x, colour) parts, the red word first: late on, only it is drawn
    before, word, after = curse
    slots = ((0x2045dc0, 0x2045dd0), (0x2045f3c, 0x2045f48), (0x2046044, 0x2046054))
    table = b''
    for text, dx, colour, slot in ((word, width(before), 2, slots[0]), (before, 0, 0xf, slots[1]),
                                   (after, width(before + word), 0xf, slots[2])):
        address, _ = arm9.put(slot, wide(text).ljust(slot[1] - slot[0], b'\0'))
        table += struct.pack('<IhH', address, dx, colour)
    address, _ = arm9.put(free, table)
    arm9.word(0x201b4f8, 0x2045f3c, address)
    for a, old, new in ((0x201b37c, 'mov r1, #0x110', 'mov r1, #0xe0'), (0x201b3b0, 'movlt sl, #5', 'movlt sl, #3')):
        arm9.block(a, a + 4, old, new)
    arm9.block(0x201b3c0, 0x201b42c, 'ldr r0, [pc, #0x130]', '''
        ldr r6, [pc, #0x130]
        mov sb, #0
        ldr r5, [pc, #0x124]
        part:
        ldrsh r2, [r6, #4]
        ldrh r0, [r6, #6]
        str r0, [sp]
        mov r0, #0x1f
        str r0, [sp, #4]
        ldr r0, [r5]
        ldr r1, [r6], #8
        add r2, r2, r4
        mov r3, r8
        bl #0x2004adc
        add sb, sb, #1
        cmp sb, sl
        blt part''')


def number_digits(arm9):
    """[num] draws 〇一二...九; make them full-width digits, which fonts.py draws as 0-9."""
    old = b''.join(c.encode('cp932') for c in '〇一二三四五六七八九')
    if arm9.read(0x204575c, 20) != old:
        raise ValueError('the digit table moved')
    arm9.write(0x204575c, b''.join(struct.pack('>H', c) for c in fonts.DIGITS))


def apply(rom, strings):
    """strings: {'time_up': text, 'next': text, 'curse': (before, red word, after)}."""
    arm9 = Arm9(rom)
    for address, old, new in SINGLE:
        arm9.block(address, address + 4, old, new)
    newline(arm9)
    list_title(arm9)
    drawn_strings(arm9, strings)
    number_digits(arm9)
    if len(arm9.code) != len(rom.arm9):
        raise ValueError('the ARM9 changed size')
    rom.arm9 = bytes(arm9.code)
