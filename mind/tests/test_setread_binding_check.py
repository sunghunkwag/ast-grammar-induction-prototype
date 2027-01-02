"""Synthetic independent checks for the binding and gate interventions."""
import unittest

import numpy as np

from judge import setread
from setread.binding_check import check_cross


def example():
    rng = np.random.default_rng(5001)
    y = rng.integers(0, 2, 85, dtype=np.int8)
    laws = rng.integers(-2048, 2049, (8, 120), dtype=np.int16)
    no_gate = laws.copy()
    no_gate[:, 112:] = 0
    banks = np.stack((setread.members(y, laws), setread.members(y, laws, "shuffle"),
                      setread.members(y, laws, "ungated"), setread.members(y, no_gate, "shuffle")),
                     axis=2)
    # Vectorized floating-point reference with a separate posterior per column.
    mass = np.ones((8, 4, 16))
    q = np.empty((len(y), 8, 4, 4), dtype=np.int32)
    for t, bit in enumerate(y):
        q[t] = np.floor(banks[t] @ mass.swapaxes(1, 2) / mass.sum(axis=2)[:, None, :] + .5)
        mass *= banks[t] if bit else 65536 - banks[t]
        mass /= mass.sum(axis=2, keepdims=True)
    return y, laws, banks, q


class CrossedPredictions(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = example()

    def test_all_histories_and_current_forecasts(self):
        y, laws, banks, q = self.data
        before = laws.copy()
        self.assertEqual(check_cross(y, laws, banks, q), len(y)*128)
        np.testing.assert_array_equal(laws, before)
        # Off-diagonal cells distinguish evidence in earlier and current ticks.
        self.assertTrue(np.any(abs(q-q.swapaxes(2, 3)) > 1))
        with self.assertRaises(ArithmeticError):
            check_cross(y, laws, banks, q.swapaxes(2, 3))

    def test_last_row_and_last_history(self):
        y, laws, banks, q = self.data
        damaged = banks.copy()
        damaged[-1, -1, 3, -1] += 1
        with self.assertRaises(ValueError):
            check_cross(y, laws, damaged, q)
        damaged = q.copy()
        damaged[-1, -1, 0, 3] += 3 if damaged[-1, -1, 0, 3] <= 32768 else -3
        with self.assertRaises(ArithmeticError):
            check_cross(y, laws, banks, damaged)

    def test_one_tick_tolerance_and_validation(self):
        y, laws, banks, q = self.data
        y, banks, q = y[:1], banks[:1], q[:1].copy()
        q[0, 4, 3, 0] += 1
        self.assertEqual(check_cross(y, laws, banks, q), 128)
        q[0, 4, 3, 0] += 1
        with self.assertRaises(ArithmeticError):
            check_cross(y, laws, banks, q)
        for args in (([2], laws, banks, q), (y, laws[:-1], banks, q),
                     (y, laws, banks.astype(float), q), (y, laws, banks, q[:, :, :, :3])):
            with self.assertRaises(ValueError):
                check_cross(*args)
