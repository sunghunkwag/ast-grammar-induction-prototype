"""Known third groups and independent agreement checks on synthetic bits."""
from fractions import Fraction
import unittest

import numpy as np

from consolidation.probe import replay
from judge import consolidation


def stream(changes):
    return np.bitwise_xor.accumulate(
        np.array([[0] * len(changes[0]), *changes]), axis=0).ravel()


def wire(prob):
    return int(65536 * prob + Fraction(1, 2))


class ThirdGroup(unittest.TestCase):
    def test_drop_second_last_not_validation(self):
        # With both changes inverted the validation group ties fresh.
        # The original active profile wins by first tie.
        y = stream([[1, 0], [0, 1], [0, 1], [0, 0]])
        d = replay(y, 2, [240])
        self.assertEqual(d["cells"][0], 8)
        self.assertEqual(d["cells"][1], 0)
        np.testing.assert_array_equal(d["immediate"][:6], d["removed"][:6])
        self.assertEqual(d["immediate"][6], 32768)
        # The newly validated vector [0,1] alone predicts a 1/4
        # change. Mix with fresh and invert the previous one.
        self.assertEqual(d["removed"][6], wire(Fraction(7, 10)))
        # At the next probe drop group two alone. The counterfactual
        # did not persist, so groups one and three give equal counts.
        self.assertEqual(d["removed"][8], 32768)
        self.assertNotEqual(d["immediate"][8], d["removed"][8])

    def test_return_followed_by_switch(self):
        z, o = [0] * 8, [1] * 8
        y = stream([z, z, o, o, z, o, o])
        d = replay(y, 8, [0, 240, 255, 176])
        self.assertEqual(d["cells"][4], 6)
        self.assertEqual(d["cells"][5], 6)
        # Group five returned to the zero profile after two intervening
        # groups. The other profile keeps both observations in the probe.
        for key, active in (("immediate", Fraction(1, 8)), ("removed", Fraction(1, 6))):
            p = (4 * active + 2 * Fraction(5, 6) + Fraction(1, 2)) / 7
            self.assertEqual(d[key][48], wire(p))
        # A fresh win receives no verdict, so its next forecast is unchanged.
        np.testing.assert_array_equal(d["immediate"][32:40], d["removed"][32:40])

    def test_suffix_and_incomplete_probe(self):
        z, o = [0] * 8, [1] * 8
        y = stream([z, z, o, o, z, o, z])
        changed = y.copy()
        changed[48:] ^= 1
        a, b = [replay(v, 8, [240, 109]) for v in (y, changed)]
        np.testing.assert_array_equal(a["cells"][:5], b["cells"][:5])
        for k in ("immediate", "removed", "codes"):
            np.testing.assert_array_equal(a[k][:49], b[k][:49])
        self.assertNotEqual(a["immediate"][48], a["removed"][48])
        self.assertTrue(np.any(a["removed"][49:56] != b["removed"][49:56]))
        short = replay(y[:55], 8, [240, 109])
        np.testing.assert_array_equal(short["immediate"], a["immediate"][:55])
        np.testing.assert_array_equal(short["removed"][48:], short["immediate"][48:])
        np.testing.assert_array_equal(short["cells"], a["cells"][:5])

    def test_independent_mask_prices_and_credit(self):
        y = np.random.default_rng(818551).integers(2, size=303)
        masks = [0, 240, 255, 171, 171]
        for s in (2, 5, 8, 13, 23, 33):
            expected = consolidation.width(y, s)
            d = replay(y, s, masks)
            np.testing.assert_array_equal(d["codes"], expected["codes"][:, masks])
            np.testing.assert_array_equal(d["immediate"], expected["immediate"])
            np.testing.assert_array_equal(d["cells"], expected["cells"])
            self.assertEqual(d["removed"].dtype, np.int32)
            self.assertEqual(d["cells"].dtype, np.int8)
            self.assertEqual(len(d["cells"]), len(y) // s - 1)

    def test_cold_start_and_rejection(self):
        d = replay([0, 1], 3, [])
        self.assertEqual(d["codes"].shape, (2, 0))
        self.assertFalse(d["cells"].size)
        self.assertTrue(np.all(d["removed"] == 32768))
        for y, s, masks in (([0, 1], 34, [12]), ([0, 2], 3, [16]), ([0], 4, [256])):
            with self.assertRaises(ValueError):
                replay(y, s, masks)
