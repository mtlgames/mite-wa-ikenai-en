"""Text blocks and control codes (docs/re/text.md).

A text block is a big-endian u32 offset table (its length is the first offset) followed by Shift-JIS strings with
0x0F-prefixed control codes. Codes take 0 or 1 argument byte (ARM9 handler table at 0x2045774).
"""
import re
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


def build_block(parts):
    """The text block holding these strings: the offset table, then the strings back to back."""
    first = 4 * len(parts)
    offs, at = [], first
    for p in parts:
        offs.append(at)
        at += len(p)
    return struct.pack(f'>{len(parts)}I', *offs) + b''.join(parts)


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


# The script's spelling of the control codes (script/*.json). Codes with an argument take "[name=XX]" (hex).
# [p] is "wait, clear, then the newline the wait skips", the game's page break.
NAMES = {0x00: 'end', 0x01: 'x', 0x02: 'sp', 0x03: 'sp10', 0x04: 'n', 0x05: 'wc', 0x06: 'wait', 0x07: 'wv',
         0x08: 'wd', 0x09: 'w', 0x0a: 'clr', 0x0b: 'col', 0x0c: 'spd1', 0x0d: 'spd', 0x0e: 'num', 0x0f: 'y',
         0x10: 'nop', 0x11: 'wc2'}
CODES = {name: code for code, name in NAMES.items()}
PAGE = b'\x0f\x05\x0f\x04'
# raw bytes first: "[x00]" is a byte, "[x=10]" the pen-move code
TOKEN = re.compile(r'\[(?:x((?:[0-9A-F]{2}){1,2})|([a-z0-9]+)(?:=([0-9a-f]{2}))?)\]')
# the end of every string: an optional wait-and-clear (which skips the NUL after it), 0F 00, then padding
TAIL = re.compile(rb'(?:\x0f\x11\x00)?\x0f\x00\x00*\Z')


def split_tail(s):
    """(body, tail). The script holds the body; the tail is the game's end-of-string marker, kept as it was."""
    m = TAIL.search(s)
    return (s[:m.start()], s[m.start():]) if m else (s, b'')


def decode(s):
    """Bytes of a string as script text. encode(decode(s)) == s."""
    out = []
    i = 0
    toks = list(tokens(s))
    while i < len(toks):
        t = toks[i]
        if t[0] == 'code':
            code, arg = t[1], t[2]
            if code == 0x05 and i + 1 < len(toks) and toks[i + 1][:2] == ('code', 0x04):
                out.append('[p]')
                i += 2
                continue
            if code in NAMES and len(arg) == (code in ONE_ARG):
                out.append(f'[{NAMES[code]}={arg.hex()}]' if arg else f'[{NAMES[code]}]')
            else:  # an unnamed code, or one cut off before its argument
                out.append(f'[x0F{code:02X}]' + ''.join(f'[x{b:02X}]' for b in arg))
        elif t[0] == 'char':
            try:
                c = t[1].decode('cp932')
                same = c.encode('cp932') == t[1]
            except UnicodeError:
                same = False
            out.append(c if same else f'[x{t[1].hex().upper()}]')
        else:
            b = t[1][0]
            if b == 0:
                out.append('[x00]')
            elif 0x20 <= b <= 0x7e and b != 0x5b:  # "[" starts a token
                out.append(chr(b))
            else:
                out.append(f'[x{b:02X}]')
        i += 1
    return ''.join(out)


def encode(text):
    """Script text as the game's bytes. Raises ValueError on an unknown token or a character cp932 lacks."""
    out = bytearray()
    i = 0
    while i < len(text):
        if text[i] == '[':
            m = TOKEN.match(text, i)
            if not m:
                raise ValueError(f'bad token at {text[i:i + 12]!r}')
            raw, name, arg = m.groups()
            if raw:
                out += bytes.fromhex(raw)
            elif name == 'p' and arg is None:
                out += PAGE
            elif name in CODES and (arg is not None) == (CODES[name] in ONE_ARG):
                out += bytes([0x0f, CODES[name]]) + bytes.fromhex(arg or '')
            else:
                raise ValueError(f'unknown token {m[0]}')
            i = m.end()
        else:
            c = text[i]
            if c < ' ':
                raise ValueError(f'control character {c!r}')
            out += c.encode('cp932')
            i += 1
    return bytes(out)
