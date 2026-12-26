"""EDT event scripts: the choice labels, the only text they carry (docs/re/text.md).

Header: "EDT\\0", then little-endian u32 size, code start, operand start, string area start, section count, and one
offset per section (from the code start). A section is u32 kind, byte length, count, then count (opcode, operand)
pairs; operand is a word index into the operand area. Opcode 31 is a two-way choice and 33 a three-way one: their
operand words are word offsets into the string area. Labels are NUL-terminated, each padded to 4 bytes.
"""
import struct

CHOICE_OPS = {31: 2, 33: 3}


def is_edt(data):
    return data[:4] == b'EDT\x00'


def _groups(data):
    """Per choice opcode, the offsets in data of the operand words that point at its labels."""
    code, args, _, sections = struct.unpack_from('<4I', data, 8)
    out = []
    for off in struct.unpack_from(f'<{sections}I', data, 24):
        start = code + off
        count = struct.unpack_from('<I', data, start + 8)[0]
        for k in range(count):
            op, arg = struct.unpack_from('<II', data, start + 12 + 8 * k)
            if op in CHOICE_OPS:
                out.append([args + 4 * (arg + i) for i in range(CHOICE_OPS[op])])
    return out


def _slots(data):
    return [slot for group in _groups(data) for slot in group]


def choices(data):
    """The word offsets of each choice's labels, in button order."""
    return [[struct.unpack_from('<I', data, slot)[0] for slot in group] for group in _groups(data)]


def labels(data):
    """{word offset in the string area: label bytes, without the NUL}, in file order."""
    strings = struct.unpack_from('<I', data, 16)[0]
    out = {}
    for slot in _slots(data):
        at = struct.unpack_from('<I', data, slot)[0]
        start = strings + 4 * at
        out[at] = bytes(data[start:data.index(0, start)])
    return dict(sorted(out.items()))


def set_labels(data, new):
    """data with the labels at the word offsets in `new` replaced; the string area is laid out again."""
    old = labels(data)
    unknown = set(new) - set(old)
    if unknown:
        raise KeyError(f'no label at {sorted(unknown)}')
    if not old:
        return bytes(data)
    strings = struct.unpack_from('<I', data, 16)[0]
    area, moved = bytearray(), {}
    for at, label in old.items():
        moved[at] = len(area) // 4
        label = new.get(at, label)
        if 0 in label:
            raise ValueError('NUL inside a label')
        area += label + bytes(4 - len(label) % 4)
    out = bytearray(data[:strings]) + area
    for slot in set(_slots(data)):
        struct.pack_into('<I', out, slot, moved[struct.unpack_from('<I', data, slot)[0]])
    struct.pack_into('<I', out, 4, len(out))
    return bytes(out)
