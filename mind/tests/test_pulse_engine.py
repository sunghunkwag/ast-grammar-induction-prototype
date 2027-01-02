"""Synthetic conservation, chronology and raw-suffix tests for Pulse."""
import unittest

import numpy as np

from judge import pulse


def _nearest(n, d):
    q, r = divmod(n, d)
    return q + int(2*r >= d)


def _enumerate(y, w, law, independent):
    """Enumerate every possible completion of each raw block, including tails."""
    k = 1 << w
    grid = np.indices((k,)*4).reshape(4, -1)
    previous = [0]*4
    prior = [512]*(4 if independent else 1)
    codes = []
    for start in range(0, len(y), 4*w):
        likelihood = np.stack([law[:, j, (values-previous[j]) % k]
                               for j, values in enumerate(grid)], axis=1)
        if independent:
            # Four 16-bit probability denominators require Python integers.
            measure = np.ones(k**4, dtype=object)
            for j, h in enumerate(prior):
                measure *= (1024-h)*likelihood[0, j]+h*likelihood[1, j]
            expected = 65536**4
        else:
            low, high = likelihood.prod(axis=1)
            measure = (1024-prior[0])*low + prior[0]*high
            expected = 1024*64**4
        if measure.sum() != expected:
            raise AssertionError("Unnormalized block")
        index = 0
        for bit in y[start:start+4*w].tolist():
            left, right = np.split(measure, 2)
            codes.append(_nearest(65536*int(right.sum()), int(measure.sum())))
            measure = right if bit else left
            index = index*2 + bit
        if len(measure) == 1:
            previous = grid[:, index].tolist()
            for j, h in enumerate(prior):
                l, r = ((likelihood[:, j, index] if independent else
                         likelihood[:, :, index].prod(axis=1)).tolist())
                low, high = (1024-h)*l, h*r
                a, b = law[:, 4, 1].tolist()
                prior[j] = _nearest(16*(low*a+high*b), low+high)
    return codes


class PulseEngine(unittest.TestCase):
    def setUp(self):
        r = np.random.default_rng(100913)
        self.stats = np.stack([pulse.train(r.integers(0, 2, 1024)) for _ in range(3)])
        self.laws = pulse.fit(self.stats)
        self.y = r.integers(0, 2, 1600, dtype=np.uint8)

    def test_training(self):
        # Width two displacements are 0000, 1300, 1000, 2210, 0000.
        # A displacement of 1 or 3 is exactly on the large-movement boundary.
        raw = "00000000 01110000 10110000 00010100 00010100 11"
        y = np.array(list(raw.replace(" ", "")), dtype=np.uint8)
        counts = pulse.train(y)
        self.assertEqual(counts.dtype, np.int64)
        self.assertEqual(counts.shape, (3, 2, 6, 16))
        np.testing.assert_array_equal(counts[0, 0, 0, :4], [2, 1, 0, 0])
        np.testing.assert_array_equal(counts[0, 1, 1, :4], [0, 0, 1, 1])
        np.testing.assert_array_equal(counts[0, :, 4, :2], [[0, 2], [2, 0]])
        np.testing.assert_array_equal(counts[0, :, 5, :2], [[2, 1], [0, 1]])
        for i, w in enumerate((2, 3, 4)):
            n = len(y)//(4*w)
            np.testing.assert_array_equal(counts[i, :, :4].sum(axis=(0, 2)), [n]*4)
            np.testing.assert_array_equal(counts[i, :, 4:].sum(axis=(0, 2)), [n-1]*2)
            np.testing.assert_array_equal(pulse.train(y[:n*4*w])[i], counts[i])
        self.assertFalse(pulse.train(y[:7]).any())

    def test_quantization_and_controls(self):
        # All remainders tie. The first entry receives the spare unit.
        np.testing.assert_array_equal(pulse._units(np.array([1, 1, 1])), [22, 21, 21])
        modes = {m:pulse.transform(self.stats, self.laws, m) for m in pulse.CONTROLS}
        np.testing.assert_array_equal(modes["independent"], self.laws)
        for m in ("shuffled", "reset"):
            np.testing.assert_array_equal(modes[m][..., :4, :], self.laws[..., :4, :])
        np.testing.assert_array_equal(modes["reset"][:, :, 0, 4], modes["reset"][:, :, 1, 4])
        np.testing.assert_array_equal(modes["pooled"][:, :, 0], modes["pooled"][:, :, 1])
        np.testing.assert_array_equal(modes["shared"][..., 4, :], self.laws[..., 4, :])
        for j in range(1, 4):
            np.testing.assert_array_equal(modes["shared"][..., 0, :], modes["shared"][..., j, :])
        for law in (self.laws, *modes.values()):
            self.assertEqual(law.dtype, np.int64)
            self.assertEqual(law.shape, (3, 3, 2, 5, 16))
            self.assertTrue((law.sum(axis=-1) == 64).all())
            self.assertTrue((law[..., 4, :2] > 0).all())
            self.assertFalse(law[..., 4, 2:].any())
            for i, w in enumerate((2, 3, 4)):
                self.assertTrue((law[:, i, :, :4, :1 << w] > 0).all())
                self.assertFalse(law[:, i, :, :4, 1 << w:].any())

    def test_exhaustive_small_and_larger_tails(self):
        for mode in ("pulse", "independent"):
            # Cover every raw 8-bit block and every prefix at width two.
            for blocks in np.split(np.arange(256, dtype=np.uint8), 2):
                y = np.unpackbits(blocks)
                q = pulse.members(y, self.laws, mode)
                self.assertEqual(q.dtype, np.int32)
                self.assertEqual(q.shape, (len(y), 3, 3))
                expected = _enumerate(y, 2, self.laws[0, 0], mode == "independent")
                np.testing.assert_array_equal(q[:, 0, 0], expected)
            y = self.y[:43]
            q = pulse.members(y, self.laws, mode)
            for i, w in enumerate((2, 3, 4)):
                expected = _enumerate(y, w, self.laws[1, i], mode == "independent")
                np.testing.assert_array_equal(q[:, 1, i], expected)

    def test_private_chronology(self):
        for w in (2, 3, 4):
            x = pulse._symbols(self.y[:83], w)
            e, t = pulse._private(x, 1 << w)
            self.assertTrue((e.sum(axis=-1) == 64).all())
            np.testing.assert_array_equal(t[0], [[32, 32], [8, 56], [32, 32], [32, 32], [32, 32]])
            self.assertTrue((e[0, [0, 2, 3, 4]] == 64//(1 << w)).all())
            for b in range(1, len(x)):
                history = pulse.train(self.y[:b*4*w])
                law = pulse.fit(history[None])[0, w-2]
                np.testing.assert_array_equal(e[b, 0], law[:, :4, :1 << w])
                np.testing.assert_array_equal(t[b, 0], law[:, 4, 1])
                np.testing.assert_array_equal(e[b, 1], e[0, 1])
                self.assertTrue((e[b, 3] == e[b, 3, 0, 0]).all())

    def test_suffix_isolation(self):
        def forecasts(y):
            return np.concatenate([pulse.members(y, self.laws),
                                   pulse.members(y, self.laws, "independent"),
                                   pulse.controls(y)], axis=1)
        y = self.y[:79]
        expected = forecasts(y)
        for t in (0, 1, 7, 8, 11, 12, 15, 16, 22, 47, 48, 78):
            other = y.copy()
            other[t:] ^= 1
            np.testing.assert_array_equal(forecasts(other)[:t+1], expected[:t+1])
            np.testing.assert_array_equal(forecasts(y[:t+1]), expected[:t+1])

    def test_extremes_and_rejection(self):
        for y in (self.y, np.zeros(1600, np.uint8), np.ones(1600, np.uint8)):
            for q in (pulse.controls(y), pulse.members(y, self.laws)):
                self.assertTrue(((q >= 1024) & (q <= 64512)).all())
        for y in ([], [2], [1.0], [1]*1601):
            with self.assertRaises(ValueError):
                pulse.train(y)
        with self.assertRaises(ValueError):
            pulse.transform(self.stats, self.laws, "unused")
        bad = self.laws.copy()
        bad[0, 0, 0, 0, 0] = 0
        with self.assertRaises(ValueError):
            pulse.members(self.y, bad)
        with self.assertRaises(ValueError):
            pulse.fit(-self.stats)
