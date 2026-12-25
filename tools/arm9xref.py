"""Query work/re/arm9.s (tools/arm9dis.py) and ARM9 data.

    python -X utf8 tools/arm9xref.py ref 0x2046198        # who loads this literal, or stores it in a data table
    python -X utf8 tools/arm9xref.py calls 0x200542c      # bl/b sites targeting an address
    python -X utf8 tools/arm9xref.py fn 0x20052ec [n]     # the function containing an address
    python -X utf8 tools/arm9xref.py words 0x2045774 16   # data words, with the string each points at
"""
import re
import struct
import sys
from pathlib import Path

import ndspy.rom

ROOT = Path(__file__).resolve().parents[1]
BASE = 0x2000000


def load():
    data = bytes(ndspy.rom.NintendoDSRom.fromFile(ROOT / 'rom/Mite wa Ikenai.nds').loadArm9().sections[0].data)
    lines = (ROOT / 'work/re/arm9.s').read_text(encoding='utf-8').splitlines()
    return data, lines


def word(data, a):
    return struct.unpack_from('<I', data, a - BASE)[0]


def cstr(data, p):
    if not BASE <= p < BASE + len(data):
        return ''
    s = data[p - BASE:p - BASE + 40].split(b'\0')[0]
    return s.decode('cp932', 'replace') if s and all(c >= 0x20 for c in s) else ''


def is_start(line):
    return bool(re.match(r'\w+ (push|stmdb sp!)', line))


def func_start(lines, i):
    while i > 0 and not is_start(lines[i]):
        i -= 1
    return i


def main():
    cmd, addr = sys.argv[1], int(sys.argv[2], 0)
    n = int(sys.argv[3], 0) if len(sys.argv) > 3 else 0
    data, lines = load()
    index = (addr - BASE) // 4
    if cmd == 'ref':
        for i, line in enumerate(lines):
            if line.endswith(f'; ={addr:#x}'):
                print('code', line.split()[0], 'in fn', lines[func_start(lines, i)].split()[0])
        for off in range(0, len(data) - 3, 4):
            if struct.unpack_from('<I', data, off)[0] == addr:
                print('data', hex(BASE + off))
    elif cmd == 'calls':
        pattern = re.compile(rf'^\w+ (bl|b|blx|bleq|blne|blgt|blt|bge|ble|blls|blhi|beq|bne) #{addr:#x}$')
        for i, line in enumerate(lines):
            if pattern.match(line):
                print(line.split()[0], line.split()[1], 'in fn', lines[func_start(lines, i)].split()[0])
    elif cmd == 'fn':
        start = func_start(lines, index)
        for i in range(start, min(start + (n or 120), len(lines))):
            if i > start and is_start(lines[i]):
                break
            line = lines[i]
            m = re.search(r'; =(0x\w+)$', line)
            if m and cstr(data, int(m.group(1), 16)):
                line += f' "{cstr(data, int(m.group(1), 16))}"'
            print(line)
    elif cmd == 'words':
        for k in range(n or 16):
            a = addr + 4 * k
            v = word(data, a)
            print(hex(a), hex(v), cstr(data, v))


if __name__ == '__main__':
    main()
