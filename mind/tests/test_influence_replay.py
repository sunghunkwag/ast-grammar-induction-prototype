"""Synthetic cross-checks of the scalar prefix and wake implementation."""
from copy import deepcopy
import unittest
from unittest.mock import patch

import numpy as np

from influence.replay import replay
from judge.influence import components, features, fit, moments, paths, variants


class InfluenceReplay(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        rng = np.random.default_rng(519)
        train = features(rng.integers(2, size=1024))
        cls.weights = variants(fit(*moments(train), 1024), 4)
        cls.y = rng.integers(2, size=1600)

    def test_against_uninterrupted_batch(self):
        for y in (self.y, np.zeros(701, dtype=np.int64), np.arange(89) % 2, [1]):
            f = features(y)
            actual = replay(y, self.weights)
            np.testing.assert_array_equal(actual["components"], components(y))
            for key in ("base", "trace", "D"):
                np.testing.assert_array_equal(actual[key], f[key])
            self.assertEqual(actual["codes"].dtype, np.int32)
            np.testing.assert_array_equal(actual["codes"], paths(f, self.weights))

    def test_wake_does_not_see_next_bit(self):
        flipped = self.y.copy()
        flipped[648:] ^= 1
        a = replay(self.y[:701], self.weights)
        b = replay(flipped[:701], self.weights)
        for key in a:
            np.testing.assert_array_equal(a[key][:649], b[key][:649])
        self.assertFalse(np.array_equal(a["components"][649], b["components"][649]))

    def test_detect_corruption_in_copied_state(self):
        def corrupt(original):
            self.assertEqual(original.t, 648)
            self.assertEqual(original.count[0], 648)
            restored = deepcopy(original)
            restored.ones[0] += 1
            return restored

        with patch("influence.replay.deepcopy", side_effect=corrupt):
            with self.assertRaisesRegex(ArithmeticError, "Wake changed"):
                replay(self.y[:649], self.weights)

    def test_invalid_input(self):
        for bits in ([], [0, 0, 3], np.ones(1601), [[1, 0]]):
            with self.assertRaises(ValueError):
                replay(bits, self.weights)
        for invalid in (self.weights[0], self.weights.astype(np.float64)):
            with self.assertRaises(ValueError):
                replay(self.y, invalid)


if __name__ == "__main__":
    unittest.main()
