"""Synthetic checks of the independent integer alignment replay."""
from collections import defaultdict
from fractions import Fraction
from math import floor, log2
import unittest

import numpy as np

from align import direct


def bits(n=96):
    return np.random.default_rng(411).integers(0, 2, size=n, dtype=np.uint8)


def scalar_context(y, t):
    def wrong(d, a, b):
        return sum(int(y[s] != y[s - d]) for s in range(t - a, t - b))
    v, j = min((wrong(d, 16, 4), d) for d in range(1, 49))
    r = wrong(j, 4, 0)
    return (8 * (12 - v >= 10) + 4 * (r >= 2)
            + 2 * (j < 48 and wrong(j + 1, 4, 0) < r)
            + (j > 1 and wrong(j - 1, 4, 0) < r))


def exhaustive(y, t0, laws, shuffle):
    """Keep distinct paths, splitting each rounded cell among its ancestors."""
    def lag(d):
        return (17 * (d - 1)) % 48 + 1 if shuffle else d
    paths = {}
    for d in range(1, 49):
        hits = sum(y[j] == y[j - lag(d)] for j in range(t0 - 16, t0))
        paths[((0, d),)] = Fraction(3 ** int(hits))
    for t, a in enumerate(laws, start=t0):
        o, e = (16, 0, 4, 64, 112)[a // 4], (128, 0, 64, 224)[a % 4]
        one = total = 0
        next_paths = defaultdict(Fraction)
        for path, weight in paths.items():
            m, d = path[-1]
            for mode, p in enumerate(((256 - 2 * o, o, o), (256 - e, e, 0), (256 - e, 0, e))[m]):
                if not p:
                    continue
                target = d + (0, 1, -1)[mode]
                if not 1 <= target <= 48:
                    mode, target = 0, d
                prob = 4 if mode == 1 else 7 if y[t - lag(target)] else 1
                total += weight * p * 8
                one += weight * p * prob
                next_paths[path + ((mode, target),)] += weight * p * (prob if y[t] else 8 - prob)
        yield floor(65536 * one / total + Fraction(1, 2))
        totals = defaultdict(Fraction)
        for path, mass in next_paths.items():
            totals[path[-1]] += mass
        norm = sum(totals.values())
        rounded = {k: floor(v * (1 << 20) / norm + Fraction(1, 2)) for k, v in totals.items()}
        paths = {k: v * rounded[k[-1]] / totals[k[-1]]
                 for k, v in next_paths.items() if rounded[k[-1]]}


class DirectAlignment(unittest.TestCase):
    def test_enumerate_all_paths_and_rescale(self):
        y = bits()
        rules = np.arange(16, dtype=np.int64)[None, :] + 4
        for shuffle in (False, True):
            q = direct.predict(y, rules, "shuffle" if shuffle else "align")[:, 0]
            for t in (64, 80):
                laws = [int(rules[0, scalar_context(y, j)]) for j in range(t, t + 4)]
                self.assertEqual(q[t:t + 4].tolist(), list(exhaustive(y.tolist(), t, laws, shuffle)))

    def test_context_and_action_choice(self):
        y = bits(272)
        c = [0] * 64 + [scalar_context(y, j) for j in range(64, len(y))]
        np.testing.assert_array_equal(direct.context(y), c)
        rules = np.array([np.arange(16), np.arange(15, -1, -1)])
        a = direct.actions(y, rules)
        np.testing.assert_array_equal(a[:64], 0)
        np.testing.assert_array_equal(a[64:], rules[:, c[64:]].T)
        np.testing.assert_array_equal(direct.context(np.ones(96, dtype=np.uint8))[64:], 8)

    def test_boundary_folds_and_mass(self):
        # M opens, I extends and D extends at opposite edges of the band.
        m = np.zeros((1, 1, 48), dtype=np.int64)
        i, d = m.copy(), m.copy()
        m[0, 0, [0, -1]] = 1
        i[0, 0, -1] = 2
        d[0, 0, 0] = 3
        stay, ins, delete = direct._flow((m, i, d), np.array([[0]]))
        self.assertEqual(stay[0, 0, 0], 240 + 3 * 256)
        self.assertEqual(stay[0, 0, -1], 240 + 2 * 256)
        self.assertEqual(ins[0, 0, 1], 16)
        self.assertEqual(delete[0, 0, -2], 16)
        self.assertEqual(sum(x.sum() for x in (stay, ins, delete)), 7 * 256)
        # All matches exercise the largest possible initial mass.
        for bit in (0, 1):
            y = np.full(96, bit)
            q = direct.predict(y, np.full((1, 16), 5))
            np.testing.assert_array_equal(q[64:], 57344 if bit else 8192)

    def test_mode_lag_priority_and_copy(self):
        state = tuple(np.ones((1, 1, 48), dtype=np.int64) for _ in range(3))
        m, i, d = direct._prune(state)
        self.assertEqual(m[0, 0, 0], 1)
        self.assertEqual(m.sum() + i.sum() + d.sum(), 1)
        y = bits()
        q = direct.controls(y)
        for t in (64, 80):
            lag = min(range(1, 49), key=lambda d: sum(y[j] != y[j - d] for j in range(t - 16, t)))
            expected = 8192 + 49152 * y[t - lag:t + 16 - lag].astype(int)
            np.testing.assert_array_equal(q[t:t + 16, 3], expected)

    def test_causal_control_and_ablations(self):
        y = bits()
        z = y.copy()
        z[70:] ^= 1
        rules = np.vstack((np.arange(16), np.full(16, 19)))
        for mode in ("align", "shuffle", "single", "short", "teacher", "flat"):
            np.testing.assert_array_equal(direct.predict(y, rules, mode)[:71],
                                          direct.predict(z, rules, mode)[:71])
        np.testing.assert_array_equal(direct.controls(y)[:71], direct.controls(z)[:71])
        short = direct.predict(y, rules, "short")
        np.testing.assert_array_equal(short, direct.predict(y, rules // 4 * 4 + 1))

    def test_fit_and_fixed_counterfactual_prices(self):
        y = bits()
        tables = np.repeat(np.arange(20)[:, None], 16, axis=1)
        q = direct.predict(y, tables, "teacher")
        np.testing.assert_array_equal(q[:, 0], direct.controls(y)[:, 2])
        fees = np.zeros((16, 20), dtype=np.int64)
        for j in range(64, len(y)):
            for k, pred in enumerate(q[j]):
                code = int(pred) if y[j] else 65536 - int(pred)
                fees[scalar_context(y, j), k] += int((16 - log2(code)) * 2**20 + .5)
        np.testing.assert_array_equal(direct.train(y), fees)
        rows = direct.fit(np.stack((fees, fees * 0)))
        np.testing.assert_array_equal(rows[0], fees.argmin(axis=1))
        np.testing.assert_array_equal(rows[1], 0)

    def test_grid_and_leader_across_block_boundary(self):
        y = bits()
        rules = np.repeat(np.arange(20)[:, None], 16, axis=1)
        q = direct.predict(y, rules)
        controls = direct.controls(y)
        likelihoods = [Fraction(1, 20)] * 20
        loss = [0] * 20
        for t in range(64, len(y)):
            weighted = sum(p * int(code) for p, code in zip(likelihoods, q[t]))
            self.assertEqual(controls[t, 4], floor(weighted / sum(likelihoods) + Fraction(1, 2)))
            self.assertEqual(controls[t, 5], q[t, loss.index(min(loss))])
            for k, pred in enumerate(q[t]):
                code = int(pred) if y[t] else 65536 - int(pred)
                likelihoods[k] *= Fraction(code, 65536)
                loss[k] += int((16 - log2(code)) * 2**20 + .5)

    def test_replay_uses_only_previous_losses_from_same_context(self):
        y = bits(128)
        tables = np.repeat(np.arange(20)[:, None], 16, axis=1)
        q = direct.predict(y, tables, "teacher")
        stats = [[0] * 20 for _ in range(16)]
        policy = np.zeros((len(y), 1), dtype=np.int64)
        for j in range(64, len(y)):
            row = stats[scalar_context(y, j)]
            policy[j, 0] = row.index(min(row))
            for k, pred in enumerate(q[j]):
                code = int(pred) if y[j] else 65536 - int(pred)
                row[k] += int((16 - log2(code)) * 2**20 + .5)
        self.assertGreater(np.count_nonzero(policy), 0)
        np.testing.assert_array_equal(direct.controls(y)[:, 0],
                                      direct._run(direct._bits(y), policy)[:, 0])

    def test_permuted_rule_order(self):
        rng = np.random.default_rng(765)
        batch = rng.integers(0, 20, size=(136, 16))
        y = bits()
        q = direct.predict(y, batch)
        np.testing.assert_array_equal(q[:, [67, 0, 135]], direct.predict(y, batch[[67, 0, 135]]))

    def test_malformed_input(self):
        with self.assertRaises(ValueError):
            direct.context(np.full(80, 2))
        with self.assertRaises(ValueError):
            direct.train(bits(81))
        with self.assertRaises(ValueError):
            direct.fit(np.ones((16, 21), dtype=int))
        with self.assertRaises(ValueError):
            direct.predict(bits(), np.full((1, 16), 20))
        with self.assertRaises(ValueError):
            direct.predict(bits(), np.zeros((1, 16), dtype=int), "unknown")
