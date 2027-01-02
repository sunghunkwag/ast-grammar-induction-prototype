"""Specification checks on generated bits only."""
from collections import defaultdict
from fractions import Fraction
from io import BytesIO
import unittest

import numpy as np

from judge import align
from judge.cycle import LOSS


def round_up(x):
    return (2*x.numerator+x.denominator)//(2*x.denominator)


def tiny_step(states, previous, observed, action):
    """Enumerate all outgoing one-tick paths, including boundary folds."""
    opening = [16, 0, 4, 64, 112][action//4]
    extend = [128, 0, 64, 224][action%4]
    after = defaultdict(int)
    for (mode, d), count in states.items():
        insert = [opening, extend, 0][mode]
        delete = [opening, 0, extend][mode]
        for new, lag, rate in ((0, d, 256-insert-delete), (1, d+1, insert), (2, d-1, delete)):
            if not 1 <= lag <= 48:
                new, lag = 0, d
            after[new, lag] += count*rate
    before = 0
    posterior = {}
    for (mode, d), count in after.items():
        one = 4 if mode == 1 else (7 if previous[-d] else 1)
        before += count*one
        posterior[mode, d] = count*(one if observed else 8-one)
    norm = sum(posterior.values())
    scaled = {s:round_up(Fraction(2**20*p, norm)) for s,p in posterior.items()}
    return round_up(Fraction(8192*before, sum(after.values()))), {s:p for s,p in scaled.items() if p}


def array(states):
    result = np.zeros((1,1,3,48), dtype=np.int64)
    for (mode, d), n in states.items():
        result[0,0,mode,d-1] = n
    return result


class AlignTest(unittest.TestCase):
    def setUp(self):
        self.y = np.random.default_rng(21988).integers(0, 2, 160, dtype=np.uint8)
        self.rules = np.random.default_rng(11).integers(0, 20, (6,16))

    def test_mass_folding_and_enumeration(self):
        for d in (1, 31, 48):
            state = {(0,d):5, (1,d):1, (2,d):2}
            m = array(state)
            for t, action in enumerate((19, 11, 5, 16, 0), 64):
                q, moved = align.step(m, self.y[:t], action)
                self.assertEqual(moved.sum(), 256*m.sum())
                self.assertEqual(moved[0,0,1,0], 0)
                self.assertEqual(moved[0,0,2,-1], 0)
                m = align.observe(moved, self.y[:t], self.y[t])
                expected, state = tiny_step(state, self.y[:t], self.y[t], action)
                self.assertEqual(expected, q)
                np.testing.assert_array_equal(m, array(state))

    def test_maximum_initial_mass_and_band(self):
        x = np.ones(64, dtype=np.uint8)
        m = align.initial(x)
        self.assertEqual(m.sum(), 48*3**16)
        self.assertLess(int(m.sum())*256*7*(2**20+1), 2**63)
        for a in range(20):
            q, moved = align.step(m, x, a)
            self.assertTrue(32768 < q <= 57344)
            self.assertEqual(int(moved.sum()), 256*48*3**16)
            restored = align.observe(moved, x, 1)
            self.assertLessEqual(abs(restored.sum()-2**20), 72)
            self.assertTrue((restored >= 0).all())

    def test_exact_half_and_no_share_adjustment(self):
        x = np.zeros(64, dtype=np.uint8)
        x[-1] = 1
        q, _ = align.step(array({(0,1):1, (0,2):32767}), x, 5)
        self.assertEqual(q, 8194)
        x[-1] = 0
        m = align.observe(array({(0,1):1, (0,2):2**21-1}), x, 0)
        self.assertEqual(m[0,0,0,0], 1)
        self.assertEqual(m.sum(), 2**20+1)
        tie = array({(0,21):1, (0,39):1, (2,1):1})
        np.testing.assert_array_equal(align._prune(tie), array({(0,21):1}))

    def test_context_by_direct_suffix_comparison(self):
        y = self.y
        actual = align.context(y)
        self.assertFalse(actual[:64].any())
        for t in range(64, len(y)):
            count = [sum(int(y[s] == y[s-d]) for s in range(t-16, t-4)) for d in range(1,49)]
            d = count.index(max(count))+1
            recent = [5]+[sum(int(y[s] != y[s-lag]) for s in range(t-4, t))
                          for lag in range(1,49)]+[5]
            expected = (8*(max(count) >= 10) + 4*(recent[d] >= 2)
                        + 2*(recent[d+1] < recent[d]) + (recent[d-1] < recent[d]))
            self.assertEqual(actual[t], expected)

    def test_suffix_isolation(self):
        y = self.y.copy()
        y[91:] ^= 1
        for mode in ("align","single","shuffle","flat","short","teacher"):
            np.testing.assert_array_equal(align.predict(y, self.rules, mode)[:92],
                                          align.predict(self.y, self.rules, mode)[:92])
        np.testing.assert_array_equal(align.controls(y)[:92], align.controls(self.y)[:92])

    def test_mid_block_wake(self):
        y, rules = self.y, self.rules[:1]
        scheduled = align.actions(y, rules)
        for mode in ("align", "shuffle", "single"):
            single, shuffle = mode == "single", mode == "shuffle"
            issued = align.predict(y, rules, mode)
            m = align.initial(y[:80], single, shuffle)
            history = y[16:80]
            for t in range(80, 96):
                if t == 87:
                    buf = BytesIO()
                    np.savez(buf, state=m, history=history, table=rules)
                    buf.seek(0)
                    with np.load(buf, allow_pickle=False) as saved:
                        m, history, rules = saved["state"], saved["history"], saved["table"]
                c = align.context(np.r_[history, np.zeros(16, np.uint8)])[64]
                self.assertEqual(rules[0,c], scheduled[t,0])
                q, moved = align.step(m, history, rules[0,c], shuffle)
                self.assertEqual(q, issued[t,0])
                m = align.observe(moved, history, y[t], single, shuffle)
                history = np.r_[history[1:], y[t]]

    def test_teacher_and_replay(self):
        y = self.y
        codes = align.predict(y, np.repeat(np.arange(20)[:, None], 16, axis=1), "teacher")
        c = align.context(y)
        controls = align.controls(y)
        np.testing.assert_array_equal(codes[:, 0], controls[:, 2])
        totals = np.zeros((16,20), dtype=np.int64)
        for t in range(64, len(y)):
            if t%16 == 0:
                m = align.initial(y[:t])
            action = totals[c[t]].argmin()
            q, moved = align.step(m, y[:t], action)
            self.assertEqual(q, controls[t,0])
            m = align.observe(moved, y[:t], y[t])
            actual = codes[t] if y[t] else 65536-codes[t]
            totals[c[t]] += np.floor((2**20)*LOSS[actual]+0.5).astype(np.int64)
        np.testing.assert_array_equal(totals, align.train(y))
        np.testing.assert_array_equal(totals.argmin(axis=1), align.fit(totals))
        np.testing.assert_array_equal(align.fit(np.zeros((3,16,20), int)), np.zeros((3,16), int))

    def test_opening_and_grid(self):
        y = self.y
        controls = align.controls(y)
        self.assertTrue((controls[:64] == 32768).all())
        member = align.predict(y, np.repeat(np.arange(20)[:, None], 16, axis=1))
        np.testing.assert_array_equal(member[:,5], controls[:,1])
        np.testing.assert_array_equal(member[:,0], controls[:,2])
        weights = [Fraction(1,20)]*20
        totals = np.zeros(20, dtype=np.int64)
        for t in range(64, len(y)):
            mean = sum(w*int(q) for w,q in zip(weights, member[t], strict=True))/sum(weights)
            self.assertEqual(round_up(mean), controls[t,4])
            self.assertEqual(member[t,totals.argmin()], controls[t,5])
            outcome = member[t] if y[t] else 65536-member[t]
            weights = [w*Fraction(int(x), 65536) for w,x in zip(weights, outcome, strict=True)]
            totals += align.UNITS[outcome-1]

    def test_interventions_can_act_in_both_windows(self):
        y = np.random.default_rng(21988).integers(0, 2, 1600, dtype=np.uint8)
        rules = self.rules[:1]
        q = align.predict(y, rules)
        choices = np.column_stack([align.controls(y), align.predict(y, self.rules[1:2]),
                                   align.predict(y, np.full((1,16), 9), "flat"),
                                   *[align.predict(y, rules, mode)
                                     for mode in ("shuffle","single","short","teacher")]])
        for window in (slice(0,200), slice(800,1600)):
            self.assertTrue((choices[window] != q[window]).any(axis=0).all())

    def test_invalid_inputs(self):
        for x in (np.full(160, 2), self.y[:-1], self.y[:64]):
            with self.assertRaises(ValueError):
                align.train(x)
        with self.assertRaises(ValueError):
            align.step(array({(0,1):2**60}), self.y, 1)
        with self.assertRaises(ValueError):
            align.predict(self.y, self.rules+20)
        with self.assertRaises(ValueError):
            align.predict(self.y, self.rules, "modified")
