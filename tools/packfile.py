"""The game's packfile/*.dat archive (verified on all 9 archives: tests/test_identity.py).

Big-endian table of (offset, stored size, type) triples at 0; the table's length is the first offset. Type 2 is
LZ10, type 0 is raw. Entries are stored in order, each in a slot of about 1.2 x its stored size, zero padded.
"""
import struct
from collections.abc import Sequence
from concurrent.futures import ProcessPoolExecutor

from ndspy import lz10

WINDOW, MIN_MATCH, MAX_MATCH = 4096, 3, 18


def compress(data):
    """LZ10 as the game's packer wrote it: greedy longest match, farthest first, distance >= 2 (VRAM safe).
    ndspy.lz10.compress picks other matches."""
    data = bytes(data)
    n = len(data)
    out = bytearray(b'\x10' + n.to_bytes(3, 'little'))
    i = 0
    while i < n:
        flags = len(out)
        out.append(0)
        for bit in range(8):
            if i >= n:
                break
            length, found = MIN_MATCH, max(0, i - WINDOW)
            best, at = 0, 0
            while length <= min(MAX_MATCH, n - i):
                # a longer match can't start before the leftmost shorter one, so the search moves on from there
                found = data.find(data[i:i + length], found, i + length - 2)
                if found < 0:
                    break
                best, at = length, found
                length += 1
            if best:
                out[flags] |= 0x80 >> bit
                out += ((best - MIN_MATCH) << 12 | (i - at - 1)).to_bytes(2, 'big')
                i += best
            else:
                out.append(data[i])
                i += 1
    return bytes(out)


def table(data):
    count = struct.unpack_from('>I', data)[0] // 12
    return [struct.unpack_from('>III', data, i * 12) for i in range(count)]


class Archive(Sequence):
    """An archive's entries, each unpacked on first use: most callers need a few of mainlist's 800."""

    def __init__(self, data):
        self.data, self.table, self.unpacked = data, table(data), {}

    def __len__(self):
        return len(self.table)

    def __getitem__(self, i):
        i = range(len(self.table))[i]
        if i not in self.unpacked:
            off, size, typ = self.table[i]
            raw = bytes(self.data[off:off + size])
            if typ == 2:
                raw = bytes(lz10.decompress(raw))
            elif typ != 0:
                raise ValueError(f'unknown entry type {typ}')
            self.unpacked[i] = raw
        return self.unpacked[i]


def read_packfile(data):
    return list(Archive(data))


def write_packfile(orig, changes=None, recompress=False):
    """orig rebuilt with {entry index: new decompressed bytes}. Entries keep their type.

    An unchanged entry keeps its stored bytes; recompress=True packs every LZ10 entry again (the identity test).
    An entry keeps its original slot while it fits, so later entries only move when one before them outgrows its slot.
    """
    changes = changes or {}
    entries = table(orig)
    unknown = set(changes) - set(range(len(entries)))
    if unknown:
        raise IndexError(f'no entry {sorted(unknown)} in an archive of {len(entries)}')
    ends = [off for off, _, _ in entries[1:]] + [len(orig)]
    stored = [bytes(changes[i]) if i in changes else bytes(orig[off:off + size])
              for i, (off, size, _) in enumerate(entries)]
    todo = [i for i, (_, _, typ) in enumerate(entries) if typ == 2 and (recompress or i in changes)]
    raw = [stored[i] if i in changes else bytes(lz10.decompress(stored[i])) for i in todo]
    for i, packed in zip(todo, _compress_all(raw)):
        stored[i] = packed
    head, body = bytearray(), bytearray()
    for data, (off, _, typ), end in zip(stored, entries, ends):
        slot = end - off
        if len(data) > slot:
            slot = (len(data) * 6 // 5 + 3) & ~1
        head += struct.pack('>III', entries[0][0] + len(body), len(data), typ)
        body += data + bytes(slot - len(data))
    return bytes(head + body)


def _compress_all(raw):
    if sum(map(len, raw)) < 1 << 20:  # a handful of text blocks: starting workers costs more than it saves
        return [compress(d) for d in raw]
    with ProcessPoolExecutor() as pool:
        return list(pool.map(compress, raw, chunksize=4))
