"""Synthetic chronological and counterfactual tests for the fixed writer."""
import unittest

import numpy as np

from judge.regimes import bank
from regimes.shadow import replay


def returning():
    # Five unchanged groups, four reversals, two unchanged, two reversals.
    deltas = np.repeat([0, 1, 0, 1], [6, 4, 2, 2])
    return np.repeat(np.bitwise_xor.accumulate(deltas), 8)


class ShadowTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.y = np.random.default_rng(143281).integers(2, size=409)
        cls.row = replay(cls.y)

    def test_independent_archive(self):
        primary = bank(self.y)
        for k in ('stats', 'codes', 'cells'):
            np.testing.assert_array_equal(self.row[k], primary[k])
        np.testing.assert_array_equal(self.row["extra"], primary["extra"][:, :, 0])
        self.assertTrue((self.row["stats"].sum(axis=0) > 0).all())
        self.assertTrue(np.any(self.row["codes"] != self.row["erased"]))
        # A mask which is zero for every absent slot never reads a missing profile.
        for k in (0, 1, 42, 173, 255):
            flags = np.array([(k >> b) & 1 for b in range(9)])
            choice = flags[self.row["cells"]] @ [1, 2]
            q = np.take_along_axis(self.row["codes"], choice[:, :, None], axis=2)[:, :, 0]
            cells = primary["cells"].astype(int)
            selected = ((k >> cells[:, :, 0]) & 1) + 2 * ((k >> cells[:, :, 1]) & 1)
            np.testing.assert_array_equal(q, primary["codes"][np.arange(len(self.y))[:, None],
                                                             np.arange(32)[None, :], selected])

    def test_first_return_cannot_change_the_returning_group(self):
        row = replay(returning())
        i = 8 - 2
        kept, erased = row['codes'][:, i], row['erased'][:, i]
        self.assertEqual(row['stats'][i, 2], 2)
        np.testing.assert_array_equal(kept[:88], erased[:88])
        # At group 11, A has six complete assignments vs one since return.
        self.assertEqual(kept[88, 0], round(65536 * (4 / 14 + .5) / 5))
        self.assertEqual(erased[88, 0], round(65536 * (4 / 4 + .5) / 5))
        self.assertEqual(row['extra'][88, i], 16384)
        # At group 13, original A has seven assignments, shadow A has two.
        # Only the original A can supply the access cell. B reversed the bit.
        self.assertEqual(row['cells'][104, i, 0], 1)
        self.assertEqual(kept[104, 1], round(65536 * (1 - (4 * 11/12 + 2/16 + .5) / 7)))
        self.assertEqual(erased[104, 1], round(65536 * (1 - (4 * .75 + 2/6 + .5) / 7)))
        self.assertEqual(row["extra"][104, i], 16384)

    def test_suffix_invariance_and_partial_last_group(self):
        t = 238
        altered = self.y.copy()
        altered[t:] ^= 1
        different = replay(altered)
        partial = replay(self.y[:t+1])
        for k in ("codes", "erased", "cells", "extra"):
            np.testing.assert_array_equal(self.row[k][:t+1], different[k][:t+1])
            np.testing.assert_array_equal(self.row[k][:t+1], partial[k])
        np.testing.assert_array_equal(partial["stats"][:, 0], (t+1) // np.arange(2, 34) - 1)

    def test_no_return_and_bounds(self):
        cold = replay(np.zeros(100))
        self.assertFalse(cold["stats"][:, 2:].any())
        np.testing.assert_array_equal(cold["codes"], cold["erased"])
        self.assertEqual(cold["erased"].dtype, np.int32)
        self.assertEqual(cold["extra"].dtype, np.int32)
        for invalid in ([], [[0]], [np.nan], ['1'], [3], [0] * 1601):
            with self.assertRaises(ValueError):
                replay(invalid)
