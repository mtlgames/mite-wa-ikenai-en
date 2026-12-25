"""Phase 1 proof: the facts in docs/re/ hold on the dump.

    python -X utf8 tools/recon_check.py

Every archive unpacks, the text-block counts match docs/re/text.md, every text byte tokenises with the recorded
control-code widths (only the known stray bytes are left over), and the recon notes exist.
"""
import collections
import re
import sys
from pathlib import Path

import ndspy.rom

import textfmt
from check_rom import check as check_rom
from packfile import read_packfile

ROOT = Path(__file__).resolve().parents[1]
# archive -> (text blocks, strings)
EXPECT = {'evt_eventlist': (1013, 2124), 'mainlist': (8, 474), 'kanlist': (3, 129), 'evt_event_test_list': (5, 29)}
MAX_STRAY = 30
SJIS = re.compile(rb'(?:\x82[\x9f-\xf1]){3}')  # three hiragana in a row: Japanese prose


def main():
    check_rom()  # exits on a missing or wrong dump
    rom = ndspy.rom.NintendoDSRom.fromFile(ROOT / 'rom/Mite wa Ikenai.nds')
    got, stray, missed, edt = {}, collections.Counter(), [], 0
    for fid, data in enumerate(rom.files):
        name = rom.filenames.filenameOf(fid)
        if not name.startswith('packfile/'):
            continue
        arc = Path(name).stem
        for i, block in enumerate(read_packfile(data)):
            if textfmt.offsets(block) is None:
                if block[:4] == b'EDT\x00':
                    edt += bool(SJIS.search(block))
                elif block[:1] != b'R' and SJIS.search(block):
                    missed.append(f'{arc} {i}')
                continue
            ss = textfmt.strings(block)
            n, s = got.get(arc, (0, 0))
            got[arc] = (n + 1, s + len(ss))
            for string in ss:
                toks = list(textfmt.tokens(string))
                stray.update(t[1] for t in toks if t[0] == 'byte' and t[1] != b'\0')
    print('text blocks', got)
    print('EDT blocks with Japanese strings', edt, '| stray bytes', sum(stray.values()), '| unexplained', missed)
    bad = [f'{a}: {got.get(a)} != {e}' for a, e in EXPECT.items() if got.get(a) != e]
    if sum(stray.values()) > MAX_STRAY:
        bad.append(f'stray bytes {stray.most_common(5)}')
    if missed:
        bad.append('Japanese outside the recorded containers')
    bad += [f'missing {p}' for p in ('docs/re/files.md', 'docs/re/text.md', 'docs/re/graphics.md')
            if not (ROOT / p).exists()]
    if bad:
        sys.exit('recon check failed: ' + '; '.join(bad))
    print('recon ok')


if __name__ == '__main__':
    main()
