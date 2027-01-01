"""Synthetic checks of causal cursor births, movement and reliability."""
import unittest

import numpy as np

from judge.cursor import counts, events, private


def _brute(y):
    bits = y.tolist()
    cells = np.full((len(y), 8), -1, dtype=np.int64)
    proposals = np.zeros_like(cells)
    h, n = np.zeros_like(cells), np.zeros_like(cells)
    totals = np.zeros((2, 96), dtype=np.int64)
    births = {}
    for t in range(1, len(y)):
        best = (-1, -1)
        for j in range(t):
            length = 0
            while length < min(j, 64) and bits[t-1-length] == bits[j-1-length]:
                length += 1
            best = max(best, (length, j))
        births[t] = best
        for i, age in enumerate((0, 1, 2, 4, 8, 16, 32, 64)):
            s = t - age
            if s < 1:
                continue
            length, j = births[s]
            bucket = sum(length >= boundary for boundary in (4, 8, 16))
            errors = sum(bits[s+k] != bits[j+k] for k in range(max(0, age-8), age))
            cell = 12*i + 3*bucket + min(errors, 2)
            cells[t, i] = cell
            proposals[t, i] = bits[j+age]
            h[t, i], n[t, i] = totals[:, cell]
        for cell, bit in zip(cells[t], proposals[t]):
            if cell >= 0:
                totals[0, cell] += bit == bits[t]
                totals[1, cell] += 1
    return cells, proposals, h, n, totals


class Cursor(unittest.TestCase):
    def test_all_events_and_counts_against_brute_force(self):
        rng = np.random.default_rng(6425)
        for y in (np.zeros(1), np.ones(2), np.zeros(105), np.arange(170) % 2,
                  rng.integers(2, size=310, dtype=np.uint8)):
            expected = _brute(y)
            cells, proposals = events(y)
            h, n = private(cells, proposals, y)
            totals = counts(cells, proposals, y)
            for actual, truth in zip((cells, proposals, h, n, totals), expected, strict=True):
                self.assertEqual(actual.dtype, np.int64)
                np.testing.assert_array_equal(actual, truth)

    def test_most_recent_tie_after_capping_at_64(self):
        suffix = np.random.default_rng(97).integers(2, size=64).tolist()
        # The older occurrence matches at least 65 bits. The newer matches 64.
        y = np.array([0] + suffix + [0, 1] + suffix + [1, 0] + suffix + [0])
        cells, proposals = events(y)
        self.assertEqual(cells[-1, 0], 9)
        self.assertEqual(proposals[-1, 0], 1)
        np.testing.assert_array_equal(proposals, _brute(y)[1])

    def test_old_errors_expire_while_cursor_keeps_advancing(self):
        y = np.zeros(66, dtype=np.int64)
        y[1] = 1
        cells, proposals = events(y)
        # A pointer born at s=1 has lag one. It survives both early errors.
        self.assertEqual((cells[2, 1], proposals[2, 1]), (13, 1))
        self.assertEqual((cells[3, 2], proposals[3, 2]), (26, 0))
        self.assertEqual((cells[65, 7], proposals[65, 7]), (84, 0))
        np.testing.assert_array_equal(cells[:65, 7], np.full(65, -1))

    def test_changed_suffix_preserves_current_forecast_and_counts(self):
        rng = np.random.default_rng(6625)
        for size in (1024, 1600):
            y = rng.integers(2, size=size)
            original = events(y)
            reference = original + private(*original, y)
            totals = counts(*original, y)
            expected = [size - 1 - age for age in (0, 1, 2, 4, 8, 16, 32, 64)]
            np.testing.assert_array_equal(totals[1].reshape(8, 12).sum(axis=1), expected)
            for cut in (0, 1, 64, 65, 517, size-1):
                changed = y.copy()
                changed[cut:] ^= 1
                event = events(changed)
                result = event + private(*event, changed)
                for a, b in zip(reference, result, strict=True):
                    np.testing.assert_array_equal(a[:cut+1], b[:cut+1])

    def test_malformed_bits_and_cells(self):
        for bad in ([], [1, 2], [np.nan], [[0]], np.zeros(1601)):
            with self.assertRaises(ValueError):
                events(bad)
        cells, proposals = events([0, 1])
        cells[1, 0] = 12
        for fn in (counts, private):
            with self.assertRaises(ValueError):
                fn(cells, proposals, [0, 1])
