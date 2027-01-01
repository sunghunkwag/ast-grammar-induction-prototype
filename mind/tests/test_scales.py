"""Scalar checks of the external lag statistics on synthetic bit streams."""
import unittest

import numpy as np

from plasticity.scales import adaptive, bank


def _half(bits):
    signs = [1 if bit else -1 for bit in bits]
    y = signs[64:]
    sy = sum(y)
    # The centered target sums to zero, cancelling the predictor mean.
    centered = [len(y) * value - sy for value in y]
    return [sum(signs[t-lag] * value for t, value in enumerate(centered, start=64))
            for lag in range(1, 65)]


def _add(total, bits):
    split = len(bits) // 2
    first, second = _half(bits[:split]), _half(bits[split:])
    for j in range(64):
        total[j] += first[j] * second[j]


def _scale(total):
    positive = [max(0, v) for v in total]
    mass = sum(positive)
    return [0.25 + 48*v/mass for v in positive] if mass else [1.] * 64


def _reference(segments):
    total = [0] * 64
    for segment in segments:
        bits = [int(c) for b in segment for c in f"{b:08b}"]
        _add(total, bits)
    return _scale(total)


class Scales(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        rng = np.random.default_rng(417)
        cls.data = [rng.bytes(1071) for _ in range(9)]
        cls.w, cls.seed = 3, 12
        cls.y = rng.integers(2, size=1600, dtype=np.uint8)

    def test_bank_scalar_and_shared_permutation(self):
        result = bank(self.data, self.w, self.seed)
        self.assertEqual(result.shape, (3, 64))
        self.assertEqual(result.dtype, np.float64)
        foreign = _reference([d[384:512] for i, d in enumerate(self.data) if i != self.w])
        local = _reference([self.data[self.w][i:i+128] for i in range(0, 1024, 128)])
        np.testing.assert_array_equal(result[:2], [foreign, local])
        for seed in (self.seed, self.seed + 8):
            values = bank(self.data, self.w, seed)
            perm = np.random.default_rng(seed).permutation(64)
            np.testing.assert_array_equal(values[:2], result[:2])
            np.testing.assert_array_equal(values[2], np.asarray(foreign)[perm])
        np.testing.assert_allclose(result.sum(axis=1), 64, rtol=0, atol=1e-12)
        self.assertTrue(np.all(result >= 0.25))

    def test_isolation_of_sources_and_unused_bytes(self):
        foreign, local, shuffled = bank(self.data, self.w, self.seed)
        changed = self.data.copy()
        changed[self.w] = bytes(1024)
        np.testing.assert_array_equal(bank(changed, self.w, self.seed),
                                      [foreign, np.ones(64), shuffled])
        changed = [d if i == self.w else bytes(1024) for i, d in enumerate(self.data)]
        np.testing.assert_array_equal(bank(changed, self.w, self.seed),
                                      [np.ones(64), local, np.ones(64)])
        unused = [d[:1024] if i == self.w else bytes(384) + d[384:512] + bytes(512)
                  for i, d in enumerate(self.data)]
        np.testing.assert_array_equal(bank(unused, self.w, self.seed), [foreign, local, shuffled])

    def test_adaptive_scalar_chronology(self):
        result = adaptive(self.y)
        self.assertEqual(result.shape, (1600, 64))
        self.assertEqual(result.dtype, np.float64)
        total = [0] * 64
        expected = []
        for t in range(len(self.y)):
            if t % 256 == 0:
                if t:
                    _add(total, self.y[t-256:t].tolist())
                scale = _scale(total)
            expected.append(scale)
        np.testing.assert_array_equal(result, expected)
        for cut in (0, 127, 128, 255, 256, 1023, 1535, 1536, 1599):
            changed = self.y.copy()
            changed[cut:] ^= 1
            end = 256 * (cut // 256 + 1)
            np.testing.assert_array_equal(adaptive(changed)[:end], result[:end])

    def test_independent_constant_halves_and_periodic_histories(self):
        halves = (bytes(64) + b"\xff" * 64) * 8
        np.testing.assert_array_equal(bank([halves] * 9, 0, 1), np.ones((3, 64)))
        y = np.repeat([0, 1], 128)
        np.testing.assert_array_equal(adaptive(np.resize(y, 1600)), np.ones((1600, 64)))
        # 1100 has zero covariance at odd lags, maximal magnitude at even lags.
        periodic = bank([b"\xcc" * 1024] * 9, 0, 1)
        np.testing.assert_array_equal(periodic[:2], np.tile([0.25, 1.75], (2, 32)))

    def test_invalid_inputs(self):
        with self.assertRaises(ValueError):
            bank([bytes(1023)] * 9, 0, 1)
        with self.assertRaises(ValueError):
            adaptive(self.y[:-1])
        with self.assertRaises(ValueError):
            adaptive(np.full(1600, 2))
