"""Check the sparse verifier on synthetic bits and compare the dense implementation."""
import unittest

import numpy as np
from numpy.testing import assert_array_equal, assert_allclose

from judge import setread
from setread import direct


class IndependentSetRead(unittest.TestCase):
    def setUp(self):
        self.rng = np.random.default_rng(2885)
        self.y = self.rng.integers(0, 2, 555, dtype=np.uint8)

    def test_word_boundaries_and_eviction(self):
        u = self.y.astype(int)*2 - 1
        for width in (2, 3, 17):
            def context(i):
                return [u[i-width] if i >= width else 0,
                        u[i-2*width] if i >= 2*width else 0,
                        u[i-1] if i % width else 0,
                        u[i-2] if i % width >= 2 else 0]

            now, old, labels = direct._records(u, width, 32)
            _, _, rotated = direct._records(u, width, 32, True)
            for t in (0, 1, width, width+2, 32*width, 32*width+1, 554):
                idx = list(range(t % width, t, width))[-32:]
                k = len(idx)
                assert_array_equal(now[t, :, 0], context(t))
                assert_array_equal(old[t, :, :32-k], 0)
                assert_array_equal(old[t, :, 32-k:].T,
                                   np.asarray([context(i) for i in idx]).reshape(k, 4))
                assert_array_equal(labels[t], np.pad(u[idx], (32-k, 0)))
                assert_array_equal(rotated[t], np.pad(np.roll(u[idx], 1), (32-k, 0)))

    def test_gradient_and_fit(self):
        y = self.y[:147]
        x = direct.initial()
        assert_array_equal(x, setread.initial())
        part = direct._Cases(y).portion(0, len(y))
        for additive in (True, False):
            _, grad = direct._differentiate(part, x, additive)
            for start, end in ((0, 40), (40, 104), (104, 112), (112, 120)):
                delta = np.zeros_like(x)
                delta[start:end] = self.rng.normal(size=end-start)
                eps = 1e-5
                plus = direct._differentiate(part, x + eps*delta, additive)[0]
                minus = direct._differentiate(part, x - eps*delta, additive)[0]
                self.assertAlmostEqual((plus-minus)/(2*eps), grad @ delta, places=8)
            model, trace = direct.fit(y, additive)
            bank, losses = setread.fit(y, additive)
            if additive:
                assert_array_equal(model[112:], 0)
            assert_array_equal(model, bank)
            assert_allclose(trace, losses, rtol=0, atol=1e-11)

    def test_forecasts_and_suffix(self):
        y = self.y[:128]
        changed = y.copy()
        changed[81:] ^= 1
        laws = self.rng.integers(-4000, 4001, (9, 120), dtype=np.int16)
        for mode in direct._MODES:
            with self.subTest(mode=mode):
                p = direct.members(y, laws, mode)
                self.assertEqual(p.dtype, np.int32)
                assert_array_equal(p, setread.members(y, laws, mode))
                assert_array_equal(p[:82], direct.members(changed, laws, mode)[:82])
                q = direct.members(1-y, laws, mode)
                self.assertLessEqual(np.max(abs(p+q-65536)), 1)
        assert_array_equal(direct.baselines(y), setread.baselines(y))
        counts = direct.members(y, np.zeros((1, 120), dtype=np.int16))
        assert_array_equal(direct.baselines(y)[:, 2], counts[:, 0])

    def test_replay_and_online_boundaries(self):
        wire, schedule = direct.scratch(self.y)
        other_wire, other_schedule = setread.scratch(self.y)
        assert_array_equal(schedule, other_schedule)
        assert_array_equal(wire, other_wire)
        self.assertEqual(schedule.shape, (2, 2, 120))
        self.assertEqual(direct.scratch(self.y[:256])[1].shape, (2, 0, 120))
        assert_array_equal(schedule[0, 1], direct.fit(self.y[:512])[0])
        assert_array_equal(schedule[1, 0], direct.fit(self.y[:256], steps=1)[0])
        assert_array_equal(wire[512:], direct.members(self.y, schedule[:, 1])[512:])

    def test_reject_bad_observations_and_parameters(self):
        ties = np.tile([-1.5, -.5, .5, 1.5], 30)
        assert_array_equal(direct.quantize(ties/4096.), ties+.5)
        for y in ([], [0, 1, 2], [0, np.nan], [0]*1601):
            with self.assertRaises(ValueError):
                direct.baselines(y)
        for x in (np.nan, np.inf, -2.01):
            with self.assertRaises(ValueError):
                direct.quantize(np.full(120, x))
        with self.assertRaises(ValueError):
            direct.members(self.y, np.full((1, 120), 8193, dtype=np.int16))
