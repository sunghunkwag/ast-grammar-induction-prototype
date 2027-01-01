"""Synthetic checks of the external sparse lag filters."""
from fractions import Fraction
import unittest

import numpy as np

from innovation.filters import bank, switches


def _one(segments):
    # For each lag, count same minus different signs using integer XOR.
    scores = []
    mask = (1 << 960) - 1
    for lag in range(1, 65):
        corr = 0
        for chunk in segments:
            bits = int.from_bytes(chunk, "big")
            diff = (bits ^ (bits >> lag)) & mask
            corr += 960 - 2 * diff.bit_count()
        scores.append(corr)
    best = max(range(64), key=lambda j: abs(scores[j]))
    expected = np.zeros(64, dtype=np.int64)
    expected[best] = round(Fraction(4096 * scores[best], 8 * 960 + 64))
    return expected


def _reference(segments):
    # Direct residuals and separate dense ridge solves on synthetic random inputs.
    bits = np.array([[1 if c == "1" else -1 for b in chunk for c in f"{b:08b}"]
                     for chunk in segments], dtype=np.float64)
    y = bits[:, 64:].ravel()
    x = np.column_stack([bits[:, 64-j:1024-j].ravel() for j in range(1, 65)])
    chosen = []
    residual = y
    result = []
    for depth in range(1, 17):
        scores = abs(np.einsum("ij,i->j", x, residual))
        scores[chosen] = -1
        chosen.append(int(scores.argmax()))
        sub = x[:, chosen]
        b = np.linalg.solve(sub.T @ sub + 64 * np.eye(depth), sub.T @ y)
        residual = y - np.einsum("ij,j->i", sub, b)
        if depth in (1, 4, 16):
            row = np.zeros(64, dtype=np.int64)
            row[chosen] = np.rint(4096 * b)
            result.append(row)
    return np.asarray(result)


class InnovationFilters(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        rng = np.random.default_rng(510)
        cls.data = [rng.bytes(1100) for _ in range(9)]
        cls.w, cls.seed = 4, 11
        cls.filters = bank(cls.data, cls.w, cls.seed)

    def test_scalar_ridge_and_segment_selection(self):
        result = self.filters
        self.assertEqual(result.shape, (10, 64))
        self.assertEqual(result.dtype, np.int64)
        np.testing.assert_array_equal(result[0], np.zeros(64))
        local = [self.data[self.w][i:i+128] for i in range(0, 1024, 128)]
        foreign = [d[256:384] for i, d in enumerate(self.data) if i != self.w]
        for offset, segments in ((1, local), (4, foreign)):
            np.testing.assert_array_equal(result[offset], _one(segments))
            np.testing.assert_array_equal(result[offset:offset+3], _reference(segments))

    def test_ties_and_signed_refit(self):
        # Alternating bits make every lag equally useful in absolute value.
        filters = bank([b"\xaa" * 1024] * 9, 0, 1)
        for i, depth in enumerate((1, 4, 16)):
            weight = round(Fraction(4096 * 7680, 64 + depth * 7680))
            expected = np.zeros(64, dtype=np.int64)
            expected[:depth] = [(-1)**lag * weight for lag in range(1, depth+1)]
            np.testing.assert_array_equal(filters[i+1], expected)
            np.testing.assert_array_equal(filters[i+4], expected)

    def test_source_isolation_and_permutation(self):
        permutation = np.random.default_rng(self.seed).permutation(64)
        np.testing.assert_array_equal(self.filters[7:], self.filters[4:7, permutation])
        changed = self.data.copy()
        changed[self.w] = bytes(1100)
        other = bank(changed, self.w, self.seed)
        np.testing.assert_array_equal(self.filters[4:], other[4:])
        self.assertFalse(np.array_equal(self.filters[1:4], other[1:4]))
        unused = [d[:1024] if i == self.w else bytes(256) + d[256:384] + bytes(640)
                  for i, d in enumerate(self.data)]
        np.testing.assert_array_equal(bank(unused, self.w, self.seed), self.filters)
        foreign_changed = [d if i == self.w else bytes(1024) for i, d in enumerate(self.data)]
        other = bank(foreign_changed, self.w, self.seed)
        np.testing.assert_array_equal(self.filters[:4], other[:4])
        self.assertFalse(np.array_equal(self.filters[4:7], other[4:7]))

    def test_switches_use_disclosed_prefix_only(self):
        data = self.data[0][:55]
        signs = [1 if c == "1" else -1 for b in data for c in f"{b:08b}"]
        weights = self.filters[6]
        expected = [int(sum(int(v) * s for v, s in zip(weights, reversed(signs[:t]))) > 0)
                    for t in range(len(signs))]
        baseline = switches(data, weights)
        self.assertEqual(baseline.dtype, np.uint8)
        np.testing.assert_array_equal(baseline, expected)
        for cut in (0, 1, 7, 8, 63, 64, 257):
            flip = (1 << (len(signs) - cut)) - 1
            changed = (int.from_bytes(data, "big") ^ flip).to_bytes(len(data), "big")
            np.testing.assert_array_equal(switches(changed, weights)[:cut+1], baseline[:cut+1])
        np.testing.assert_array_equal(switches(data, self.filters[0]), np.zeros(len(signs)))
        self.assertEqual(switches(b"", weights).shape, (0,))
