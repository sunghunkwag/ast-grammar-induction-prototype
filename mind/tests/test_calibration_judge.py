"""Synthetic checks of the prequential reliability paths."""
import unittest

import numpy as np

from judge.calibration import LABELS, paths


def _reference(native, signs, y):
    names = ("pooled/0", "pooled/14", "pooled/7", "pooled/8", "fresh/0", "fresh/14")
    labels = [f"native/{name}" for name in names]
    outputs = native.T.tolist()
    heads, signs, y = native.T.tolist(), signs.tolist(), y.tolist()
    groups = ("bins", "local", "two-local", "foreign", "both", "shuffled", "local-plus-shuffled")
    for group in groups:
        for i, depth in enumerate((0,) if group == "bins" else (1, 4, 16)):
            local, other, foreign, null = 1+i, 1+(i+1)%3, 4+i, 7+i
            indices = {"bins": (), "local": (local,), "two-local": (local, other),
                       "foreign": (foreign,), "both": (local, foreign), "shuffled": (null,),
                       "local-plus-shuffled": (local, null)}[group]
            for h in (0, 1, 4, 5):
                for bins in (4, 16):
                    histories = {}
                    codes = {m: [] for m in (1, 8, 64)}
                    for t, q in enumerate(heads[h]):
                        guess = int(q > 32768)
                        c = q if guess else 65536 - q
                        key = (c*bins // 32768, *(signs[j][t] == guess for j in indices))
                        n, k = histories.get(key, (0, 0))
                        for m, row in codes.items():
                            numerator, denominator = 65536*k + m*c, n + m
                            code = (2*numerator + denominator) // (2*denominator)
                            code = min(65535, max(1, code))
                            row.append(code if guess else 65536-code)
                        histories[key] = n + 1, k + (guess == y[t])
                    for m, row in codes.items():
                        labels.append(f"{group}/{depth}/{names[h]}/{bins}/{m}")
                        outputs.append(row)
    return tuple(labels), np.asarray(outputs).T


class CalibrationJudge(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        rng = np.random.default_rng(5625)
        cls.native = rng.integers(1, 65536, size=(1600, 6), dtype=np.uint16)
        cls.native[0] = [1, 65535, 32768, 32767, 32769, 40960]
        cls.signs = rng.integers(2, size=(10, 1600), dtype=np.uint8)
        cls.signs[0] = 0
        cls.y = rng.integers(2, size=1600)
        cls.output = paths(cls.native, cls.signs, cls.y)

    def test_all_paths_match_tick_by_tick(self):
        labels, expected = _reference(self.native, self.signs, self.y)
        self.assertEqual(self.output.shape, (1600, 462))
        self.assertEqual(self.output.dtype, np.int64)
        self.assertEqual(len(set(LABELS)), 462)
        self.assertEqual(LABELS, labels)
        np.testing.assert_array_equal(self.output, expected)

    def test_no_current_or_future_outcome(self):
        cut = 891
        native, signs, y = self.native.copy(), self.signs.copy(), self.y.copy()
        y[cut:] ^= 1
        signs[1:, cut+1:] ^= 1
        native[cut+1:] = 1
        other = paths(native, signs, y)
        np.testing.assert_array_equal(other[:cut+1], self.output[:cut+1])
        self.assertFalse(np.array_equal(other[cut+1:], self.output[cut+1:]))

    def test_ties_reversal_and_bin_boundaries(self):
        native = np.full((1600, 6), 32768)
        native[1, 0] = 32769
        native[1, 1] = 32767
        native[2, 0] = 34816
        native[3, 0] = 40960
        q = paths(native, np.zeros((10, 1600)), np.ones(1600))
        # The first guess of zero was wrong. Round 16384.5 upward before inversion.
        self.assertEqual(q[1, LABELS.index("bins/0/pooled/0/4/1")], 16385)
        self.assertEqual(q[1, LABELS.index("bins/0/pooled/14/4/1")], 65536-16385)
        self.assertEqual(q[2, LABELS.index("bins/0/pooled/0/16/1")], 34816)
        self.assertNotEqual(q[2, LABELS.index("bins/0/pooled/0/4/1")], 34816)
        self.assertEqual(q[3, LABELS.index("bins/0/pooled/0/4/1")], 40960)

    def test_bad_inputs_rejected(self):
        with self.assertRaises(ValueError):
            paths(self.native[:, :5], self.signs, self.y)
        with self.assertRaises(ValueError):
            paths(self.native, self.signs.T, self.y)
        with self.assertRaises(ValueError):
            paths(self.native, self.signs, self.y + 1)
        for code in (0, 65536):
            with self.assertRaises(ValueError):
                paths(np.full((1600, 6), code), self.signs, self.y)
