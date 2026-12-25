"""Text blocks and control codes (docs/re/text.md).

A text block is a big-endian u32 offset table (its length is the first offset) followed by Shift-JIS strings with
0x0F-prefixed control codes. Codes take 0 or 1 argument byte (ARM9 handler table at 0x2045774).
"""
import struct

ONE_ARG = {0x01, 0x07, 0x09, 0x0b, 0x0d}


def offsets(block):
    """The block's string offsets, or None when it is not a text block."""
    if len(block) < 8 or block[:4] == b'EDT\x00':
        return None
    first = struct.unpack_from('>I', block)[0]
    if first % 4 or not 4 <= first <= len(block):
        return None
    offs = struct.unpack_from(f'>{first // 4}I', block)
    if any(o < first or o > len(block) for o in offs) or list(offs) != sorted(offs):
        return None
    return list(offs)


def strings(block):
    offs = offsets(block)
    return [block[o:e] for o, e in zip(offs, offs[1:] + [len(block)])]


def is_lead(c):
    return 0x81 <= c <= 0x9f or 0xe0 <= c <= 0xfc


def tokens(s):
    """('code', code, args) | ('char', two bytes) | ('byte', one byte). Their bytes concatenate back to s."""
    i = 0
    while i < len(s):
        c = s[i]
        if c == 0x0f and i + 1 < len(s):
            n = 1 if s[i + 1] in ONE_ARG else 0
            yield 'code', s[i + 1], s[i + 2:i + 2 + n]
            i += 2 + n
        elif is_lead(c) and i + 1 < len(s):
            yield 'char', s[i:i + 2]
            i += 2
        else:
            yield 'byte', s[i:i + 1]
            i += 1
