"""Brute-force checks for the retrospective bound. Synthetic fragments only."""
from fractions import Fraction
from math import floor
import unittest

import numpy as np

from judge.cycle import LOSS
from judge.renewal import estimates
from renewal.optimal import optimal


def brute(y, p, native):
    # In increasing bit-mask order, ties prefer the earlier final boundary,
    # breaking any remaining tie recursively on earlier boundaries.
    records = [None] * 3
    for schedule in range(1 << (len(p)-1)):
        mask = [bool(schedule & (1 << i)) for i in range(len(p)-1)]
        for k, slot in enumerate((None, 1, 5)):
            active = 0
            total = Fraction(0)
            q = []
            for t, revealed in enumerate(y):
                if t and t % 16 == 0 and mask[t//16-1]:
                    active = t//16
                raw = p[active, t]
                if slot is not None:
                    raw = raw / 2 + int(native[t, slot])/131072
                code = min(65535, max(1, floor(raw*65536 + .5)))
                q.append(code)
                total += Fraction(float(LOSS[code if revealed else 65536-code]))
            if records[k] is None or total < records[k][0]:
                records[k] = total, q, mask
    return (np.array([r[1] for r in records]).T, np.array([r[2] for r in records]),
            np.array([float(r[0]) for r in records]))


class Optimal(unittest.TestCase):
    def test_all_short_schedules(self):
        rng = np.random.default_rng(3307)
        for n in (1, 2, 4, 7):
            y = rng.integers(2, size=n*16)
            native = rng.integers(1, 65536, size=(n*16, 6))
            for p in (estimates(y), rng.random(size=(n, n*16))):
                for actual, reference in zip(optimal(y,p,native), brute(y,p,native), strict=True):
                    np.testing.assert_array_equal(actual, reference)

    def test_independent_mixtures_and_ties(self):
        y = np.ones(32, dtype=np.int64)
        native = np.full((32, 6), 32768)
        native[16:, 1] = [1024, 64512] * 8
        native[16:, 5] = [64512, 1024] * 8
        p = np.full((2, 32), .5)
        p[0, 16:] = [.125, .875] * 8
        p[1, 16:] = [.875, .125] * 8
        q, masks, minima = optimal(y, p, native)
        np.testing.assert_array_equal(masks[:, 0], [False, True, False])
        for actual, reference in zip((q, masks, minima), brute(y,p,native), strict=True):
            np.testing.assert_array_equal(actual, reference)

    def test_maximum_loss_and_exact_ties(self):
        # Total loss of 25,600 bits in grid units exceeds signed int64.
        y = np.ones(1600, dtype=np.int64)
        native = np.ones((1600, 6), dtype=np.int64)
        q, masks, minima = optimal(y, np.zeros((100, 1600)), native)
        self.assertEqual((q.shape, masks.shape, minima.shape), ((1600,3), (3,99), (3,)))
        self.assertEqual((q.dtype, masks.dtype, minima.dtype), (np.int64, np.bool_, np.float64))
        np.testing.assert_array_equal(q, 1)
        np.testing.assert_array_equal(masks, False)
        np.testing.assert_array_equal(minima, 25600.)

    def test_reject_incomplete_or_invalid_inputs(self):
        y, p, native = np.ones(16), np.full((1, 16), .5), np.full((16, 6), 200)
        for args in ((y[:-1],p,native), (2*y,p,native), (y,p[:,:3],native),
                     (y,p*np.nan,native), (y,p,native[:,1:]), (y,p,native*0)):
            with self.assertRaises(ValueError):
                optimal(*args)


if __name__ == "__main__":
    unittest.main()
