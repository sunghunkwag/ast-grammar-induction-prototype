"""Synthetic checks of the external private-history metric."""
import unittest

import numpy as np

from judge.neighborhood import histogram, local


def _scalar(y, metrics):
    n = np.zeros((len(y), 257), dtype=np.int64)
    k = np.zeros_like(n)
    history = 0
    earlier = []
    for t, bit in enumerate(y.tolist()):
        if t % 200 == 0:
            active = [(1 << j, w) for j, w in enumerate(metrics[t // 200].tolist()) if w]
        for key, label in earlier:
            xor = key ^ history
            d = sum(w for mask, w in active if xor & mask)
            n[t, d] += 1
            k[t, d] += label
        earlier.append((history, bit))
        history = ((history << 1) | bit) & ((1 << 64) - 1)
    return n, k


class NeighborhoodMetric(unittest.TestCase):
    def test_scalar_and_reweighting_past_keys(self):
        rng = np.random.default_rng(12)
        y = rng.integers(2, size=417)
        metrics = np.zeros((3, 64), dtype=np.int64)
        metrics[0, [0, 7, 8, 31, 62, 63]] = [3, 41, 27, 109, 55, 21]
        metrics[1, 63] = 256
        metrics[2] = rng.multinomial(256, np.full(64, 1/64))
        n, k = histogram(y, metrics)
        expected_n, expected_k = _scalar(y, metrics)
        np.testing.assert_array_equal(n, expected_n)
        np.testing.assert_array_equal(k, expected_k)
        np.testing.assert_array_equal(n.sum(axis=1), np.arange(len(y)))
        np.testing.assert_array_equal(k.sum(axis=1), np.cumsum(y) - y)

    def test_zero_padding_and_full_distance(self):
        y = np.zeros(66, dtype=np.uint8)
        y[0] = 1
        metrics = np.zeros((1, 64), dtype=np.uint16)
        metrics[0, 63] = 256
        n, k = histogram(y, metrics)
        np.testing.assert_array_equal(n[:64, 0], np.arange(64))
        np.testing.assert_array_equal(k[1:64, 0], np.ones(63))
        self.assertEqual((n[64, 256], k[64, 256]), (64, 1))
        self.assertEqual((n[65, 0], n[65, 256]), (64, 1))

    def test_changed_suffix_cannot_change_current_query(self):
        rng = np.random.default_rng(19)
        y = rng.integers(2, size=555)
        metrics = rng.multinomial(256, np.full(64, 1/64), size=3)
        baseline = histogram(y, metrics)
        for cut in (0, 199, 200, 327, 400):
            changed = y.copy()
            changed[cut:] ^= 1
            for a, b in zip(baseline, histogram(changed, metrics)):
                np.testing.assert_array_equal(a[:cut+1], b[:cut+1])
            blocks = cut // 200 + 1
            np.testing.assert_array_equal(local(y)[:blocks], local(changed)[:blocks])

    def test_local_uses_only_complete_histories_and_prior_labels(self):
        y = np.random.default_rng(41).integers(2, size=613)
        observed = local(y)
        self.assertEqual(observed.shape, (4, 64))
        self.assertEqual(observed.dtype, np.float64)
        np.testing.assert_array_equal(observed[0], np.zeros(64))
        for b in range(1, 4):
            end = 200 * b
            targets = y[64:end]
            targets = targets - targets.mean()
            for lag in range(1, 65):
                x = y[64-lag:end-lag]
                x = x - x.mean()
                expected = (x @ targets)**2 / ((x @ x) * (targets @ targets))
                self.assertAlmostEqual(observed[b, lag-1], expected, places=14)
        np.testing.assert_array_equal(local(np.ones(401)), np.zeros((3, 64)))
        np.testing.assert_array_equal(local(np.arange(401) % 2)[1:], np.ones((2, 64)))

    def test_empty_and_singleton(self):
        self.assertEqual(local([]).shape, (0, 64))
        for counts in histogram([], np.zeros((0, 64))):
            self.assertEqual(counts.shape, (0, 257))
        for counts in histogram([1], np.full((1, 64), 4)):
            np.testing.assert_array_equal(counts, np.zeros((1, 257)))

    def test_invalid_inputs(self):
        weights = np.full((1, 64), 4.0)
        for y in ([0, 2], [[1]], [np.nan]):
            with self.assertRaises(ValueError):
                local(y)
            with self.assertRaises(ValueError):
                histogram(y, weights)
        for row in (weights[0], weights + 1, weights[:, :-1]):
            with self.assertRaises(ValueError):
                histogram([1], row)
        for pair in ((-1, 9), (0.5, 7.5), (np.nan, 8)):
            weights[0, :2] = pair
            with self.assertRaises(ValueError):
                histogram([1], weights)
