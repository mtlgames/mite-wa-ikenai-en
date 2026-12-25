"""Disassemble the ARM9 main section to work/re/arm9.s, with literal pools resolved.

    python -X utf8 tools/arm9dis.py
"""
from pathlib import Path

import ndspy.rom
from capstone import CS_ARCH_ARM, CS_MODE_ARM, Cs

ROOT = Path(__file__).resolve().parents[1]
BASE = 0x2000000


def main():
    code = ndspy.rom.NintendoDSRom.fromFile(ROOT / 'rom/Mite wa Ikenai.nds').loadArm9().sections[0].data
    out = ROOT / 'work/re/arm9.s'
    out.parent.mkdir(parents=True, exist_ok=True)
    md = Cs(CS_ARCH_ARM, CS_MODE_ARM)
    md.skipdata = True
    with open(out, 'w', encoding='utf-8') as f:
        for i in md.disasm(bytes(code), BASE):
            note = ''
            if i.mnemonic.startswith('ldr') and '[pc' in i.op_str:
                tail = i.op_str.split('[pc')[1]
                imm = int(tail.split('#')[1].rstrip(']!'), 0) if '#' in tail else 0
                at = i.address + 8 + imm - BASE
                note = f' ; ={int.from_bytes(code[at:at + 4], "little"):#x}'
            f.write(f'{i.address:07x} {i.mnemonic} {i.op_str}{note}\n')
    print(out)


if __name__ == '__main__':
    main()
