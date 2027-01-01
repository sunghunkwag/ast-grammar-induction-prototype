"""Synthetic chronological and exhaustive checks of context-tree routing."""
import math
import unittest

import numpy as np

from specialize.tree import adapt, apply, costs, design, solve


def stream(n):
    rng = np.random.default_rng(89)
    packets = rng.integers(1, 65536, (n, 27), dtype=np.uint16)
    packets[::5, 8] = packets[::5, 7]
    return packets, rng.integers(2, size=n, dtype=np.int64)


def chronological(packets, y, kind, seed, depth):
    """Price every node before recording the label and the competition."""
    history = [0] * depth
    rng = np.random.default_rng(seed)
    counts = {}
    for row, bit in zip(packets, y, strict=True):
        nodes = [0]
        for event in history:
            nodes.append(2 * nodes[-1] + 1 + event)
        forecasts = []
        for node in nodes:
            visits, ones = counts.get(node, (0, 0))
            q, rem = divmod((2*ones + 1)*32768, visits + 1)
            q += 2*rem >= visits + 1
            forecasts.append([int(row[0]), int(row[8]), min(65535, max(1, q))])
        yield nodes, forecasts
        for node in nodes:
            visits, ones = counts.get(node, (0, 0))
            counts[node] = visits + 1, ones + int(bit)
        if kind == "win":
            a, b = int(row[7]), int(row[8])
            event = int((b-a) * (2*int(bit)-1) > 0)
        elif kind == "raw":
            event = int(bit)
        else:
            event = int(rng.integers(2))
        history = ([event] + history)[:depth]


def alternatives(table, node, private):
    """List every legal pruned tree, including all pairs of child policies."""
    for action in range(int(private), 3):
        yield table[node, action], action
    left = 2*node + 1
    if left < len(table):
        for a, _ in alternatives(table, left, private):
            for b, _ in alternatives(table, left+1, private):
                yield a + b, 3


class SpecializationTests(unittest.TestCase):
    def test_all_contexts_forecasts_and_interval_costs(self):
        packets, y = stream(93)
        for kind in ("win", "raw", "random"):
            with self.subTest(kind=kind):
                panel = design(packets, y, 6, kind)
                self.assertEqual(panel["size"], 255)
                expected = list(chronological(packets, y, kind, 6, 7))
                nodes, votes = zip(*expected)
                np.testing.assert_array_equal(panel["nodes"], nodes)
                np.testing.assert_array_equal(panel["q"], votes)
                loss = np.empty((len(y), 8, 3))
                for t, bit in enumerate(y):
                    for level, row in enumerate(votes[t]):
                        for j, q in enumerate(row):
                            loss[t, level, j] = -math.log2((q if bit else 65536-q)/65536)
                np.testing.assert_allclose(panel["loss"], loss, rtol=0, atol=2e-14)
                for start, stop in ((0, len(y)), (13, 79), (13, 13)):
                    table = np.zeros((255, 3))
                    for t in range(start, stop):
                        for level, node in enumerate(nodes[t]):
                            table[node] += loss[t, level]
                    np.testing.assert_allclose(costs(panel, start, stop), table,
                                               rtol=0, atol=1e-11)

    def test_tied_competition_is_zero_and_newest_event_comes_first(self):
        packets = np.full((5, 27), 32768, dtype=np.uint16)
        packets[:, 8] = [49152, 49152, 32768, 16384, 16384]
        y = np.array([1, 0, 1, 0, 1])
        panel = design(packets, y, 1, depth=3)
        np.testing.assert_array_equal(panel["nodes"], [
            [0, 1, 3, 7], [0, 2, 5, 11], [0, 1, 4, 9],
            [0, 1, 3, 8], [0, 2, 5, 11],
        ])
        self.assertEqual(panel["q"][4, 3, 2], 16384)
        fresh = design(packets[4:], y[4:], 1, depth=3)
        np.testing.assert_array_equal(fresh["nodes"][0], [0, 1, 3, 7])
        np.testing.assert_array_equal(fresh["q"][0, :, 2], [32768]*4)

    def test_exact_optimum_and_action_priority_in_every_subtree(self):
        rng = np.random.default_rng(58)
        tables = [np.zeros((7, 3)), np.ones((7, 3))]
        tables.extend(rng.integers(0, 10, (7, 3)).astype(float) for _ in range(32))
        for private in (False, True):
            for table in tables:
                before = table.copy()
                value, actions = solve(table, private=private)
                expected = [min(alternatives(table, i, private)) for i in range(7)]
                self.assertEqual(value, expected[0][0])
                np.testing.assert_array_equal(actions, [action for _, action in expected])
                np.testing.assert_array_equal(table, before)
                if private:
                    self.assertNotIn(0, actions)

    def test_terminal_action_uses_its_own_depth_and_counts(self):
        packets, y = stream(128)
        panel = design(packets, y, 3, "raw", depth=2)
        actions = np.array([3, 0, 3, 2, 2, 1, 2])
        votes, chosen = apply(panel, actions)
        self.assertEqual(set(chosen), {0, 1, 2})
        for t in range(len(y)):
            previous = y[t-1] if t else 0
            earlier = y[t-2] if t >= 2 else 0
            action = 1 + earlier if previous else 0
            self.assertEqual(chosen[t], action)
            self.assertEqual(votes[t], panel["q"][t, 2 if previous else 1, action])
        with self.assertRaises(ValueError):
            apply(panel, np.full(7, 3))

    def test_no_current_outcome_or_changed_suffix_in_prediction(self):
        packets, y = stream(461)
        split = 217
        altered = y.copy()
        altered[split:] ^= 1
        other = packets.copy()
        other[split+1:] = 65536 - packets[split+1:].astype(np.int64)
        for kind in ("win", "raw", "random"):
            original = design(packets, y, 2, kind)
            changed = design(other, altered, 2, kind)
            for key in ("nodes", "q"):
                np.testing.assert_array_equal(original[key][:split+1], changed[key][:split+1])
            np.testing.assert_array_equal(original["loss"][:split], changed["loss"][:split])
            self.assertNotEqual(original["q"][split+1, 0, 2], changed["q"][split+1, 0, 2])
            prior = np.zeros((255, 3))
            for a, b in zip(adapt(original, prior), adapt(changed, prior), strict=True):
                np.testing.assert_array_equal(a[:split+1], b[:split+1])

    def test_adaptation_uses_only_completed_200_bit_blocks_and_the_prior(self):
        y = np.arange(457) % 2
        packets = np.full((len(y), 27), 32768, dtype=np.uint16)
        # Private wins block one. Pool more than recovers in block two.
        packets[:200, 8] = np.where(y[:200], 49152, 16384)
        packets[200:400, 0] = np.where(y[200:400], 63488, 2048)
        packets[200:400, 8] = np.where(y[200:400], 2048, 63488)
        panel = design(packets, y, 4, depth=0)
        for prior, expected in (([0., 0., 0.], [0, 1, 0]),
                                ([30., 80., 0.], [2, 1, 0]),
                                ([0., 130., 160.], [0, 0, 0])):
            table = np.array([prior])
            votes, chosen = adapt(panel, table)
            wanted = np.repeat(expected, [200, 200, 57])
            np.testing.assert_array_equal(chosen, wanted)
            np.testing.assert_array_equal(votes, panel["q"][np.arange(len(y)), 0, wanted])
            np.testing.assert_array_equal(table, [prior])


if __name__ == "__main__":
    unittest.main()
