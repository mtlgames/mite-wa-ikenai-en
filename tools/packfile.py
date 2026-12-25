"""The game's packfile/*.dat archive (verified on all 9 archives, tests in phase 3).

Big-endian table of (offset, stored size, type) triples at 0; the table's length is the first offset. Type 2 is
LZ10, type 0 is raw. Entries are stored in order with zero padding between them.
"""
import struct

from ndspy import lz10


def table(data):
    count = struct.unpack_from('>I', data)[0] // 12
    return [struct.unpack_from('>III', data, i * 12) for i in range(count)]


def read_packfile(data):
    out = []
    for off, size, typ in table(data):
        raw = bytes(data[off:off + size])
        if typ == 2:
            raw = bytes(lz10.decompress(raw))
        elif typ != 0:
            raise ValueError(f'unknown entry type {typ}')
        out.append(raw)
    return out
