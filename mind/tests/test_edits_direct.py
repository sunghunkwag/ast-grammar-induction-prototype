"""Synthetic tests of the independent typed edit interpreter."""
from collections import defaultdict
from math import log2
import unittest

import numpy as np

from edits import direct


def scalar(y, width):
    """Uncompressed context tuples and dictionary counts for one width."""
    cells = defaultdict(lambda: [0, 0])
    result = []
    for t, bit in enumerate(y.tolist()):
        prev = y[t - width].item() if t >= width else 0
        older = y[t - 2 * width].item() if t >= 2 * width else 0
        left = y[t - 1].item() if t % width else 0
        features = [prev, older, left, prev ^ older]
        keys, values = [], []
        for node in range(585):
            parent, op = divmod(node - 1, 8)
            key = keys[parent] + (features[op % 4],) if node else (t % width,)
            keys.append(key)
            s, n = cells[node, key]
            rate = min(65024, max(512, int(65536 * (s + .5) / (n + 1) + .5)))
            event = bit
            if node:
                if op >= 4 and values[parent] >= 32768:
                    rate = 65536 - rate
                    event = 1 - bit
                rate = (values[parent] + rate + 1) // 2
            values.append(rate)
            cells[node, key] = (s + event, n + 1)
        result.append(values)
    return np.array(result)


class Interpreter(unittest.TestCase):
    def test_every_program(self):
        y = np.random.default_rng(908).integers(0, 2, size=52, dtype=np.int8)
        q = direct.bank(y)
        self.assertEqual(q.dtype, np.uint16)
        self.assertEqual(q.shape, (52, 16, 585))
        for w in (2, 5, 17):
            np.testing.assert_array_equal(q[:, w - 2], scalar(y, w))

    def test_no_current_label_and_clipping(self):
        x = np.zeros(146, dtype=np.uint8)
        y = x.copy()
        y[134:] = 1
        a, b = direct.bank(x), direct.bank(y)
        np.testing.assert_array_equal(a[:135], b[:135])
        self.assertTrue((a[135:] != b[135:]).any())
        self.assertEqual(a[-1, 0, 0], 512)
        self.assertEqual(direct.bank(1 - x)[-1, 0, 0], 65024)
        np.testing.assert_array_equal(a[0], 32768)

    def test_prices_and_short_block(self):
        y = np.random.default_rng(1).integers(2, size=143)
        q = direct.bank(y)
        g = direct.gain(y, q)
        self.assertEqual(g.shape, (2, 16, 73, 8))
        self.assertEqual(g.dtype, np.int64)
        for block, idx in enumerate((range(128), range(128, 143))):
            for w in (0, 15):
                def cost(k):
                    return sum(int((1 << 20) * (16 - log2(int(q[t, w, k]) if y[t] else
                                                          65536 - int(q[t, w, k]))) + .5)
                               for t in idx)
                for parent in (0, 1, 8, 9, 72):
                    self.assertEqual(g[block, w, parent].tolist(),
                                     [cost(parent) - cost(parent * 8 + a + 1) for a in range(8)])

    def test_delayed_bins_and_signed_rounding(self):
        g = np.zeros((2, 16, 73, 8), dtype=np.int64)
        edge = 2 << 20
        g[0] = [-edge - 1, -edge, -edge + 1, 0, 1, edge, edge + 1, edge + 2]
        g[1] = [-1, -3, 1, 3, -1, -3, 1, 3]
        s = direct.stats(g)
        bins = [0, 0, 1, 1, 2, 2, 3, 3]
        expected = np.zeros_like(s)
        for depth, size in enumerate((1, 8, 64)):
            for a, cell in enumerate(bins):
                expected[depth, a, cell] = (16 * size * g[1, 0, 0, a], 16 * size)
        np.testing.assert_array_equal(s, expected)
        np.testing.assert_array_equal(direct.stats(g[:1]), 0)
        batched = direct.fit(np.stack([s, s]))
        np.testing.assert_array_equal(batched[0], batched[1])
        np.testing.assert_array_equal(direct.fit(s, no_bin=True)[0],
                                      np.repeat([[0], [-1], [1], [2]] * 2, 4, axis=1))
        np.testing.assert_array_equal(direct.fit(s)[0, np.arange(8), bins],
                                      [0, -1, 1, 2, 0, -1, 1, 2])

    def test_schedule_delays(self):
        g = np.ones((7, 16, 73, 8), dtype=np.int64)
        g[1, :, 0] = 0
        laws = np.zeros((2, 3, 8, 4), dtype=np.int64)
        laws[1, :, 7] = 1
        act, props = direct.schedule(g, laws, return_actions=True)
        self.assertEqual(act.dtype, np.int16)
        np.testing.assert_array_equal(act[0], 0)
        np.testing.assert_array_equal(act[:, 0, 0], [0, 0, 0, 1, 9, 73, 73])
        np.testing.assert_array_equal(act[:, 1, 0], [0, 0, 0, 8, 72, 584, 584])
        np.testing.assert_array_equal(props[:, 1, 0], [7, 7, 7, 7, -1, -1, -1])
        np.testing.assert_array_equal(direct.schedule(g, laws, "unchecked")[:, 1, 0],
                                      [0, 0, 8, 72, 584, 584, 584])
        np.testing.assert_array_equal(direct.schedule(g, laws, "shallow")[:, 1, 0],
                                      [0, 0, 0, 8, 8, 8, 8])
        np.testing.assert_array_equal(direct.schedule(g, laws, "direct")[:, 1, 0], act[:, 0, 0])
        np.testing.assert_array_equal(direct.schedule(g, laws, "shuffle")[:, 1, 0],
                                      [0, 0, 0, 4, 36, 292, 292])
        for mode in ("local", "no_bin"):
            np.testing.assert_array_equal(direct.schedule(g, laws, mode), act)

    def test_nontransfer_and_last_action(self):
        g = np.zeros((5, 16, 73, 8), dtype=np.int64)
        laws = np.zeros((1, 3, 8, 4), dtype=np.int64)
        g[0, :, 0, 6] = 1
        g[1, :, 0, 5] = 1
        g[3, :, 7, 1] = 2
        active, actions = direct.schedule(g, laws, "exhaustive", return_actions=True)
        np.testing.assert_array_equal(active[:, 0, 0], [0, 7, 7, 7, 58])
        np.testing.assert_array_equal(actions[:, 0, 0], [6, 0, 0, 1, -1])
        np.testing.assert_array_equal(direct.schedule(g, laws, "greedy", return_actions=True)[1][:, 0, 0],
                                      [6, 5, 0, -1, -1])
        np.testing.assert_array_equal(direct.schedule(g, laws, "fixed", return_actions=True)[1][:, 0, 0],
                                      [0, 1, 2, -1, -1])
        np.testing.assert_array_equal(direct.schedule(g, laws, "root"), 0)
        random = direct.schedule(g, laws, "random", return_actions=True)[1]
        np.testing.assert_array_equal(random[:3, 0], np.random.default_rng(41723).integers(0, 8, (13, 16))[:3])
        np.testing.assert_array_equal(random[3:], -1)

    def test_replay_only_fits_the_disclosed_prefix(self):
        g = np.zeros((8, 16, 73, 8), dtype=np.int64)
        g[:, :, 0, 3] = 100
        laws = np.full((1, 3, 8, 4), 10, dtype=np.int64)
        a, p = direct.schedule(g, laws, "replay", return_actions=True)
        np.testing.assert_array_equal(p[:2, 0, 0], [0, 3])
        g[2:] *= -1
        b, r = direct.schedule(g, -laws, "replay", return_actions=True)
        np.testing.assert_array_equal(p[:2], r[:2])
        np.testing.assert_array_equal(a[:3], b[:3])
        self.assertNotEqual(a[3, 0, 0], b[3, 0, 0])

    def test_bad_inputs(self):
        for y in ([], [1, -1], [2], [np.nan], np.zeros(1601)):
            with self.assertRaises(ValueError):
                direct.bank(y)
        g = np.zeros((5, 16, 73, 8), dtype=np.int64)
        with self.assertRaises(ValueError):
            direct.schedule(g, np.zeros((1, 3, 8, 4), dtype=int), "unknown")
        with self.assertRaises(ValueError):
            direct.gain([0], np.zeros((1, 16, 585), dtype=np.uint16))
        with self.assertRaises(ValueError):
            direct.stats(g[:, :-1])
        with self.assertRaises(ValueError):
            direct.fit(np.zeros((3, 8, 4, 1), dtype=np.int64))
