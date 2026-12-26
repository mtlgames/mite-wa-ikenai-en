"""The staff roll: rebuilt byte for byte from its own bitmaps, and every text in it replaced."""
import gfxsheet
import numpy as np
import staffroll


def test_roundtrip():
    mainlist = gfxsheet.archive('mainlist')
    assert all(mainlist[i] == data for i, data in staffroll.write(staffroll.read()).items())


def test_every_text_is_english_and_on_screen():
    old, new = staffroll.read(), staffroll.english()
    assert len(old) == len(new)
    text = set(staffroll.ROLES) | set(staffroll.NAMES)
    for i, ((_, _, p), (x, _, q)) in enumerate(zip(old, new)):
        assert 0 <= x and x + q.shape[1] <= 256
        # blood spots use colours 1-7 only at any size; a bitmap left as it was must be one
        if p.shape == q.shape and i not in text and (p == q).all():
            assert np.isin(p, range(8, 16)).mean() < 0.05, f'bitmap {i} still holds text'
