"""Independent filter checks using only synthetic bit streams."""
from itertools import product
from math import prod
import unittest

import numpy as np

from pulse import direct


def bits(values):
    return np.unpackbits(np.asarray(values, np.uint8))


def exhaustive(data, laws, independent):
    """Enumerate 256 raw block completions and all latent state assignments."""
    prev = [0]*4
    n = 4 if independent else 1
    weights = [[512, 512] for _ in range(n)]
    result = []
    for byte, law in zip(data, laws, strict=True):
        def likelihood(coord, state, x):
            return law[state][coord][(x-prev[coord]) % 4]

        costs = []
        for raw in product(range(4), repeat=4):
            p = 0
            for states in product(range(2), repeat=n):
                prior = prod(pair[s] for pair, s in zip(weights, states, strict=True))
                p += prior * prod(likelihood(i, states[i % n], x) for i, x in enumerate(raw))
            costs.append(p)
        if sum(costs) != 1024**n * 64**4:
            raise ArithmeticError("Invalid raw mass")
        for bit in bits([byte]):
            half = len(costs)//2
            num = sum(costs[half:])*65536
            den = sum(costs)
            result.append((num+den//2)//den)
            costs = costs[half:] if bit else costs[:half]
        current = [(byte >> offset) % 4 for offset in (6, 4, 2, 0)]
        for j in range(n):
            posterior = [weights[j][s] * prod(likelihood(i, s, current[i])
                                              for i in range(j, 4, n)) for s in range(2)]
            num = 16*sum(posterior[s]*law[s][4][1] for s in range(2))
            den = sum(posterior)
            high = (num+den//2)//den
            weights[j] = [1024-high, high]
        prev = current
    return result


class Direct(unittest.TestCase):
    def setUp(self):
        self.data = [0x23, 0x23, 0x87, 0x8B, 0x14, 0x14]
        self.y = bits(self.data)
        self.stats = direct.train(bits([0, 0x50, 0x50, 5, 5]))[None]
        self.laws = direct.fit(self.stats)

    def test_counts_and_shuffled_order(self):
        c = self.stats[0, 0]
        self.assertEqual(c[:, 4, :2].tolist(), [[0, 2], [2, 0]])
        self.assertEqual(c[:, 5, :2].tolist(), [[2, 1], [0, 1]])
        self.assertEqual(c[0, :4, 0].tolist(), [3]*4)
        self.assertEqual(c[1, 0, :4].tolist(), [0, 1, 0, 1])
        self.assertEqual(c[1, 2, :4].tolist(), [1, 1, 0, 0])
        np.testing.assert_array_equal(direct.train(self.y[:40])[0], direct.train(self.y[:47])[0])
        self.assertFalse(direct.train([1]).any())

    def test_normalization_ties_and_transformations(self):
        self.assertEqual(direct._apportion(np.array([1, 1, 1, 5])).tolist(), [9, 9, 8, 38])
        laws = self.laws.copy()
        for mode in ('shuffled', 'independent', 'reset', 'pooled', 'shared'):
            after = direct.transform(self.stats, self.laws, mode)
            self.assertTrue((after.sum(axis=-1) == 64).all())
            if mode in ('shuffled', 'independent', 'reset'):
                np.testing.assert_array_equal(after[..., :4, :], laws[..., :4, :])
            if mode in ('pooled', 'reset'):
                np.testing.assert_array_equal(after[:, :, 0, 4], after[:, :, 1, 4])
            if mode == 'pooled':
                np.testing.assert_array_equal(after[:, :, 0], after[:, :, 1])
            if mode == 'shared':
                self.assertTrue((after[..., :4, :] == after[..., :1, :]).all())
            if mode == 'independent':
                np.testing.assert_array_equal(after, laws)
            else:
                self.assertFalse(np.array_equal(after, laws))
        np.testing.assert_array_equal(laws, self.laws)

    def test_full_marginal_and_adaptive_refit(self):
        fixed = [self.laws[0, 0].tolist()]*len(self.data)
        for mode in ('pulse', 'independent'):
            q = direct.members(self.y, self.laws, mode)
            expected = exhaustive(self.data, fixed, mode == 'independent')
            np.testing.assert_array_equal(q[:, 0, 0], expected)
        history = [np.zeros_like(self.stats[0])]
        history += [direct.train(self.y[:j]) for j in range(8, len(self.y), 8)]
        varying = direct.fit(np.stack(history))[:, 0].tolist()
        expected = exhaustive(self.data, varying, False)
        np.testing.assert_array_equal(direct.controls(self.y)[:, 0, 0], expected)

    def test_private_levels_and_movements(self):
        # After 0x80 the first coordinate has level 2 and last movement 2.
        # At the next block that movement implies symbol zero, the opposite MSB.
        q = direct.controls(bits([0x80, 0]))
        self.assertEqual(q.shape, (16, 5, 3))
        self.assertTrue((q[:8, [0, 2, 3, 4], 0] == 32768).all())
        self.assertEqual(q[8, 2, 0], 26*1024)
        self.assertEqual(q[8, 4, 0], 38*1024)
        self.assertGreater(q[8, 3, 0], 32768)

    def test_suffix_and_restart(self):
        y = np.random.default_rng(738).integers(2, size=693, dtype=np.uint8)
        q = direct.members(y, self.laws)[:, 0]
        for at in (0, 17, 648, 653, 692):
            np.testing.assert_array_equal(q, direct.wake(y, self.laws[0], at))
        z = y.copy()
        z[79:] ^= 1
        for predict in (direct.controls, lambda x: direct.members(x, self.laws)):
            a = predict(y[:105])
            np.testing.assert_array_equal(a[:80], predict(z[:105])[:80])
            np.testing.assert_array_equal(a[:79], predict(y[:79]))
            self.assertTrue(((a >= 1024) & (a <= 64512)).all())

    def test_invalid_inputs(self):
        bad = self.laws.copy()
        bad[0, 0, 0, 0, 0] += 1
        with self.assertRaises(ValueError):
            direct.members(self.y, bad)
        with self.assertRaises(ValueError):
            direct.controls([0, 2])
        with self.assertRaises(ValueError):
            direct.transform(self.stats, self.laws, 'other')
        with self.assertRaises(ValueError):
            direct.wake(self.y, self.laws[0], len(self.y))
