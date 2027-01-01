"""Synthetic cross-checks for the independent fixed-scale neutral scorer."""

import unittest

import numpy as np

from judge.plasticity import LABELS, paths
from plasticity.neutral import neutral


class NeutralTests(unittest.TestCase):
    def test_exact_wire_paths(self):
        rng = np.random.default_rng(39)
        bits = rng.integers(2, size=1600, dtype=np.uint8)
        native = rng.integers(1, 65536, size=(1600, 6))
        weights = rng.random((2, 64)) ** 3
        foreign, local = 0.25 + 48 * weights / weights.sum(axis=1, keepdims=True)
        shuffled = rng.permutation(foreign)
        spike = np.full(64, 0.25)
        spike[-1] += 48
        bank = np.stack((foreign, local, shuffled))
        full = paths(native, bits, bank, np.broadcast_to(spike, (1600, 64)))

        scales = np.stack((np.ones(64), spike, foreign, shuffled, local))
        got = neutral(bits, scales)
        self.assertEqual(got.shape, (1600, 5, 8))
        self.assertEqual(got.dtype, np.int64)
        for i, group in enumerate(("uniform", "adaptive", "foreign", "shuffled", "local_long")):
            columns = [j for j, label in enumerate(LABELS) if label.startswith(group + "_neutral_")]
            self.assertEqual(len(columns), 8)
            np.testing.assert_array_equal(got[:, i], full[:, columns])

    def test_current_and_future_observations_are_hidden(self):
        rng = np.random.default_rng(253)
        y = rng.integers(2, size=1600)
        scales = 0.25 + 48 * rng.dirichlet(np.ones(64), size=13)
        changed = y.copy()
        changed[781:] ^= 1
        first = neutral(y, scales)
        second = neutral(changed, scales)
        np.testing.assert_array_equal(first[:782], second[:782])
        self.assertTrue(np.any(first[782] != second[782]))
        np.testing.assert_array_equal(first[0], 32768)
        # Only the intercept can have changed after a single reveal.
        np.testing.assert_array_equal(first[1], np.broadcast_to(first[1, 0], (13, 8)))
        np.testing.assert_array_equal(first[1, :, :4], first[1, :, 4:])

    def test_invalid_inputs(self):
        y = np.zeros(1600, dtype=int)
        for scales in (np.ones(64), np.ones((1, 63)), np.ones((0, 64)),
                       np.zeros((1, 64)), np.full((1, 64), np.nan)):
            with self.assertRaises(ValueError):
                neutral(y, scales)
        y[-1] = 2
        with self.assertRaises(ValueError):
            neutral(y, np.ones((1, 64)))


if __name__ == "__main__":
    unittest.main()
