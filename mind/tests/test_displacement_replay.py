"""Cross-check the scalar reader and wake using synthetic bits only."""
from copy import deepcopy
import unittest
from unittest.mock import patch

import numpy as np

from displacement import replay
from judge import displacement


class DisplacementReplay(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        rng = np.random.default_rng(60304)
        cls.y = rng.integers(2, size=1600)
        cls.tables = np.stack([replay.counts(rng.integers(2, size=1024)) for _ in range(9)])

    def test_small_widths_by_enumeration(self):
        for w in range(2, 6):
            size = 2**w
            for low in (False, True):
                for previous in range(size):
                    reference = {}
                    for b in range(size):
                        delta = (b - previous) % size
                        if delta >= size//2:
                            delta -= size
                        j = 0
                        while abs(delta) >= (1 << j):
                            j += 1
                        band = j + (w-1 if delta < 0 else 0)
                        s = f"{b:0{w}b}"
                        if low:
                            s = s[::-1]
                        prefix = 0
                        for used, bit in enumerate(map(int, s)):
                            rows = reference.setdefault((used, prefix), [[0, 0] for _ in range(2*w)])
                            rows[band][bit] += 1
                            prefix = prefix + (bit << used) if low else 2*prefix+bit
                    for (used, prefix), want in reference.items():
                        actual = replay._matches(w, low, used, prefix, previous)
                        self.assertEqual(list(actual), list(map(tuple, want)))

    def test_query_and_training_match_batch_kernel(self):
        for bits in (self.y, np.zeros(45), [1], np.arange(113) % 2):
            y = np.asarray(bits, dtype=np.int64)
            actual = replay.replay(y, self.tables)
            np.testing.assert_array_equal(actual["counts"], replay.counts(y))
            np.testing.assert_array_equal(actual["counts"], displacement.counts(y))
            f = displacement.features(y)
            for key, fn in (("codes", displacement.paths), ("members", displacement.members)):
                self.assertEqual(actual[key].dtype, np.int32)
                np.testing.assert_array_equal(actual[key], fn(f, self.tables))

    def test_suffix_cannot_change_first_forecast(self):
        y = self.y[:83]
        altered = y.copy()
        altered[42:] ^= 1
        a = replay.replay(y, self.tables)
        b = replay.replay(altered, self.tables)
        for key in ("members", "codes"):
            np.testing.assert_array_equal(a[key][:43], b[key][:43])
        self.assertFalse(np.array_equal(a["members"][43:], b["members"][43:]))

    def test_corruption_of_wake_detected(self):
        def corrupt(state):
            self.assertEqual(state.t, 648)
            restored = deepcopy(state)
            # A constant shift to all costs need not change the normalized mixture.
            restored.cost += 1
            return restored
        with patch("displacement.replay.deepcopy", side_effect=corrupt):
            with self.assertRaisesRegex(ArithmeticError, "Wake changed"):
                replay.replay(self.y[:649], self.tables)

    def test_invalid_inputs(self):
        for y in ([], [0, -1], [[1, 0]], np.ones(1601)):
            with self.assertRaises(ValueError):
                replay.counts(y)
            with self.assertRaises(ValueError):
                replay.replay(y, self.tables)
        padded = self.tables.copy()
        padded[0, 0, 0, 4] = 1
        for invalid in (self.tables[0], self.tables[:0], self.tables.astype(float), padded):
            with self.assertRaises(ValueError):
                replay.replay([1], invalid)
