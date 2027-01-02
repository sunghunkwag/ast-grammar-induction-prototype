"""Synthetic trajectory and one-decision checks for independent replay."""
from fractions import Fraction
import unittest

import numpy as np

from branching_memory.shadow import replay
from judge import branching_memory, regimes


def stream(*changes):
    groups = np.array([[0] * len(changes[0]), *changes], dtype=np.int64)
    return np.bitwise_xor.accumulate(groups, axis=0).ravel()


def wire(n, d):
    return int(Fraction(n * 65536, d) + Fraction(1, 2))


class Shadow(unittest.TestCase):
    def test_tie_and_conditioning(self):
        # Active and fresh propose the same state on the first assignment.
        # On the second they tie at 1/4. Active wins by order.
        y = stream([1, 0], [0, 1], [0, 0])
        r = replay(y, 2)
        np.testing.assert_array_equal(r["cells"][:2], [[4] * 16, [2] * 16])
        np.testing.assert_array_equal(r["stats"][0], [3, 6, 5, 1, 2, 1, 0, 0, 0, 0, 12, 1])
        np.testing.assert_array_equal(r["codes"][6:, 0], [32768, 32768])
        # The runner has two profiles (initial mass 7) and the winner
        # only one (mass 5). The first probe weights the parents equally.
        # After a continuation, surviving slot masses are (3, .5, .5)
        # and (2, .5), still on scales 5/7 and 1. Both raw bits invert.
        np.testing.assert_array_equal(r["probe"][6:],
                                      [[wire(4, 7), wire(15, 28)],
                                       [wire(11, 32), wire(5, 12)]])
        np.testing.assert_array_equal(r["probe"][6:, 1], r["codes"][6:, 4])

    def test_unequal_scores(self):
        # A repeated pattern sets the winner/runner odds to 9:1.
        r = replay(stream([1, 0], [1, 0], [0, 0]), 2)
        self.assertEqual(r["cells"][1, 0], 0)
        self.assertEqual(r["codes"][6, 0], wire(23, 30))
        np.testing.assert_array_equal(r["probe"][6], [wire(5, 7), wire(533, 700)])
        np.testing.assert_array_equal(r["probe"][6:, 1], r["codes"][6:, 1])

    def test_recovery_is_not_carried_by_the_probe(self):
        y = stream([0, 0], [1, 1], [1, 1], [0, 0])
        r = replay(y, 2)
        # Mask 4 keeps the close immature runner, which wins one group
        # later. The next probe still branches from greedy, not mask 4.
        np.testing.assert_array_equal(r["cells"][:3, 4], [4, 2, 2])
        np.testing.assert_array_equal(r["stats"][4, 7:9], [1, 1])
        np.testing.assert_array_equal(r["probe"][6:8, 1], r["codes"][6:8, 4])
        self.assertNotEqual(r["probe"][8, 1], r["codes"][8, 4])
        np.testing.assert_array_equal(r["probe"][8:, 1], r["codes"][8:, 1])

    def test_future_suffix_and_partial_probe(self):
        y = stream([1, 0], [0, 1], [0, 0], [1, 1])
        z = y.copy()
        z[6:] ^= 1
        r, altered, partial = (replay(v, 2) for v in (y, z, y[:7]))
        np.testing.assert_array_equal(r["cells"][:2], altered["cells"][:2])
        for key in ("codes", "probe"):
            np.testing.assert_array_equal(r[key][:7], altered[key][:7])
        self.assertNotEqual(r["probe"][7, 1], altered["probe"][7, 1])
        np.testing.assert_array_equal(partial["cells"], r["cells"][:2])
        np.testing.assert_array_equal(partial["codes"], r["codes"][:7])
        np.testing.assert_array_equal(partial["probe"], np.repeat(r["codes"][:7, :1], 2, axis=1))

    def test_all_masks_including_returns_merges_and_evictions(self):
        y = np.random.default_rng(94552).integers(2, size=411)
        single = regimes.bank(y)
        self.assertGreater(single["stats"][:, 2:4].sum(), 0)
        counters = np.zeros(12, dtype=np.int64)
        for s in (2, 3, 5, 8, 11, 19, 33):
            r = replay(y, s)
            counters += r["stats"].sum(axis=0)
            for k, expected in branching_memory.width(y, s).items():
                np.testing.assert_array_equal(r[k], expected)
            np.testing.assert_array_equal(r["codes"][:, 0], single["codes"][:, s - 2, 3])
            self.assertEqual(r["cells"].shape, (len(y) // s - 1, 16))
            self.assertEqual(r["probe"].dtype, np.int32)
        self.assertGreater(counters[3], 16 * 7)  # Merges beyond the first update.
        self.assertGreater(counters[9], 0)

    def test_empty_history_and_invalid_inputs(self):
        for y, s in (([1], 2), ([0, 1], 2), ([1] * 65, 33)):
            r = replay(y, s)
            self.assertEqual(r["cells"].shape, (0, 16))
            self.assertTrue(np.all(r["stats"] == 0))
            self.assertTrue(np.all(r["probe"] == 32768))
            self.assertTrue(np.all(r["codes"] == 32768))
        for y, s in (([], 3), ([0] * 1601, 2), ([1, 2], 4), ([0], 1), ([0], 34)):
            with self.assertRaises(ValueError):
                replay(y, s)
