"""Independent chronological replay of private regimes on synthetic bits only."""
import math
import unittest

import numpy as np

from judge.regimes import bank


def stream(width, changes):
    value = [0] * width
    y = value.copy()
    for group in changes:
        value = [x ^ c for x, c in zip(value, group, strict=True)]
        y.extend(value)
    return np.array(y)


def reference(y, width, retain=True):
    """Reconstruct each profile from a log of its allocated groups.

    Each permission uses its own posterior. Only the unrestricted one
    writes to the archive. Rebuild recency order using timestamps.
    """
    y = y.tolist()
    out = np.full((len(y), 5), 32768, np.int32)
    keys = np.full((len(y), 2), 8, np.int8)
    stats = np.zeros(8, np.int64)
    log = {0: []}
    times = {0: 0}
    flags = {0: False}
    since_switch = []
    for g in range(1, (len(y) + width - 1) // width):
        ids = sorted(times, key=times.get, reverse=True)
        stop = min((g + 1) * width, len(y))
        for i, slot in enumerate(ids[1:]):
            keys[g * width:stop, i] = (int(flags[slot]) << 2 |
                                      int(g - times[slot] >= 4) << 1 |
                                      int(len(log[slot]) >= 4))
        options = ids + [None]
        masses = [[4 if i == 0 else (2 if permit >> (i - 1) & 1 else 0)
                   for i in range(len(ids))] + [1] for permit in range(4)]
        events = []
        for tick in range(g * width, stop):
            def estimate(history):
                return (sum(row[tick % width] for row in history) + 0.5) / (len(history) + 1)

            prior = y[tick - width]
            p = [estimate(log[slot]) for slot in ids] + [0.5]
            predictions = []
            for weights in masses:
                total = numerator = 0.0
                for w, q in zip(weights, p, strict=True):
                    total += w
                    numerator += w * q
                predictions.append(numerator / total)
            predictions.append(estimate(since_switch))
            for i, change in enumerate(predictions):
                q = (1.0 - change) if prior else change
                out[tick, i] = min(max(1, math.floor(65536 * q + .5)), 65535)
            event = int(prior != y[tick])
            events.append(event)
            for weights in masses:
                for k, q in enumerate(p):
                    weights[k] *= q if event else 1 - q

        if len(events) != width:
            continue
        ranking = masses[3]
        winner = options[ranking.index(max(ranking))]
        stats[0] += 1
        stats[4 if winner is None else 1 + ids.index(winner)] += 1
        stats[6:8] += [len(ids) > 1, len(ids) == 3]
        for i, slot in enumerate(ids):
            flags[slot] = ranking[i] / (2 if i else 4) > 2.0 ** (-width)
        if winner != ids[0]:
            since_switch.clear()
        if winner is None:
            winner = g
            log[winner] = []
            flags[winner] = False
            if len(ids) == (3 if retain else 1):
                del times[ids[-1]]
                del log[ids[-1]]
                stats[5] += 1
        times[winner] = g
        log[winner].append(events)
        since_switch.append(events)
    return out, keys, stats


class RegimeBank(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.y = np.random.default_rng(91882).integers(2, size=407)
        cls.row = bank(cls.y)

    def test_independent_replay(self):
        row = self.row
        for i, s in enumerate(range(2, 34)):
            q, keys, stats = reference(self.y, s)
            shadow = reference(self.y, s, retain=False)[0]
            np.testing.assert_array_equal(row['codes'][:, i], q[:, :4])
            np.testing.assert_array_equal(row['cells'][:, i], keys)
            np.testing.assert_array_equal(row['extra'][:, i, 0], q[:, 4])
            np.testing.assert_array_equal(row['extra'][:, i, 1], shadow[:, 0])
            np.testing.assert_array_equal(row['stats'][i], stats)
        self.assertTrue(np.all(row["stats"].sum(axis=0) > 0))
        self.assertIn(8, row["cells"])
        self.assertTrue(np.any(row["cells"][:, :, 1] < 8))

    def test_return_before_relearning(self):
        s = 8
        a, b = [0] * s, [1] * s
        # Five periods of no change, four of complete reversal, then A returns.
        y = stream(s, [a] * 5 + [b] * 4 + [a] * 2)
        row = bank(y)
        t = 10 * s
        i = s - 2
        self.assertEqual(y[t-s], 0)
        np.testing.assert_array_equal(row['cells'][t, i], [3, 8])
        blocked, recent, older, both = row['codes'][t, i]
        self.assertEqual(blocked, older)
        self.assertEqual(recent, both)
        self.assertEqual(recent, round(65536 * (4 * .9 + 2 / 12 + .5) / 7))
        self.assertLess(recent, blocked)
        # Within this group the return becomes likely before any write.
        self.assertLess(row['codes'][t + 4, i, 3], 10000)
        self.assertGreater(row['codes'][t + 4, i, 0], 30000)
        self.assertEqual(row['stats'][i, 2], 1)
        # After the group the six observations of A are available together.
        self.assertEqual(row['codes'][t + s, i, 0], round(65536 * (4 / 14 + .5) / 5))
        self.assertEqual(row['extra'][t + s, i, 0], 16384)

    def test_suffix_and_truncated_group(self):
        for t in (3, 246, 384):
            other = self.y.copy()
            other[t:] ^= 1
            changed = bank(other)
            partial = bank(self.y[:t+1])
            for k in ('codes', 'cells', 'extra'):
                expected = self.row[k][:t+1]
                np.testing.assert_array_equal(changed[k][:t+1], expected)
                np.testing.assert_array_equal(partial[k], expected)
            np.testing.assert_array_equal(partial['stats'][:, 0],
                                          np.maximum((t+1) // np.arange(2,34) - 1, 0))

    def test_tie_priority_and_eviction(self):
        # Active mass after two mismatches at 1/4 is 4/16, exactly fresh.
        tied = bank(stream(2, [[0, 0], [1, 1]]))
        np.testing.assert_array_equal(tied["stats"][0], [2,2,0,0,0,0,0,0])
        signatures = [[0]*8, [1]*8, [1,0]*4, [0,1]*4, [0]*8]
        y = stream(8, [a for a in signatures for _ in range(5)])
        r = bank(y)
        np.testing.assert_array_equal(r['stats'][6], [25,21,0,0,4,2,19,14])
        codes, cells, _ = reference(y, 8)
        np.testing.assert_array_equal(r['cells'][:, 6], cells)
        np.testing.assert_array_equal(r['codes'][:, 6], codes[:, :4])

    def test_cold_start_bounds_and_layout(self):
        cold = bank([1])
        for k in ('codes', 'extra'):
            self.assertTrue(np.all(cold[k] == 32768))
        self.assertTrue(np.all(cold['cells'] == 8))
        self.assertFalse(cold['stats'].any())
        for bad in ([], [0]*1601, [0,2], [.5], [[0]], [np.nan], ["1"]):
            with self.assertRaises(ValueError):
                bank(bad)
        for k,shape,dtype in (("codes",(407,32,4),np.int32),("cells",(407,32,2),np.int8),
                             ("extra",(407,32,2),np.int32),("stats",(32,8),np.int64)):
            self.assertEqual(self.row[k].shape, shape)
            self.assertEqual(self.row[k].dtype, dtype)
