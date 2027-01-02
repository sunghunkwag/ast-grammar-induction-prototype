"""Synthetic wake, trajectory and occupancy checks for the sequential reader."""
from copy import deepcopy
import unittest
from unittest.mock import patch

import numpy as np

from interleave.mix import mixture
from judge import novelty
from novelty import replay


def _literal(w, history, prefix):
    """Distribute every token to a complete word and partition by event."""
    extra = [1 << 20]
    for j in reversed(range(w)):
        bits = [(x >> j) & 1 for x in history]
        flips = sum(a != b for a,b in zip(bits, bits[1:]))
        m = max(0, len(bits)-1)
        a = 1 + 2 * (m-flips if bits and bits[-1] else flips)
        split = []
        for n in extra:
            q,r = divmod(n*a, 2*m+2)
            one = q + (r >= m+1)
            split.extend((n-one, one))
        extra = split
    total, match = [0]*5, [0]*5
    for x,n in enumerate(extra):
        if x not in history:
            event = 0
        elif x == history[-1]:
            event = 1
        elif x in history[-4:]:
            event = 2
        else:
            event = 4 if history.count(x) == 1 else 3
        total[event] += n+1
        if f"{x:0{w}b}".startswith(prefix):
            match[event] += n+1
    return total, match


class NoveltyReplay(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        rng = np.random.default_rng(74188)
        cls.y = rng.integers(2, size=1600)
        cls.laws = rng.integers(1, 256, size=(9,16,32,4), dtype=np.uint8)

    def test_small_alphabets(self):
        for w in range(2,6):
            for h in ([], [1,1,1,2], list(range(1<<w)), [2,2,3,0,1,0,1,0]):
                for x in range(1 << w):
                    reader = replay._Reader(w)
                    for before in h:
                        for bit in f"{before:0{w}b}":
                            reader.disclose(int(bit), reader.choices()[int(bit)])
                    prefix = ""
                    for bit in f"{x:0{w}b}":
                        choices = reader.choices()
                        for b in (0,1):
                            total, match = _literal(w,h,prefix + str(b))
                            self.assertEqual(choices[b], match)
                            self.assertEqual(reader.total, total)
                        prefix += bit
                        reader.disclose(int(bit), choices[int(bit)])

    def test_group_events_context_and_partial_tail(self):
        words = [0,1,2,3,4,0,0,1,4,4,4,4,4,0]
        y = list(map(int,''.join(f"{x:03b}" for x in words) + "00"))
        out = replay.replay(y,self.laws[:2])
        events,match,total,ctx = out["groups"][1]
        self.assertEqual(events.tolist(), [0,0,0,0,0,4,1,4,2,1,1,1,1,3,-1])
        self.assertEqual(ctx[:9].tolist(), [0,8,16,16,24,24,30,26,30])
        self.assertEqual(ctx[-1],7)
        self.assertTrue(np.all(match[:-1].astype(bool).sum(1) == 1))
        self.assertTrue(np.all(match[:-1].argmax(1) == events[:-1]))
        np.testing.assert_array_equal(out["counts"][1], replay.counts(y[:-2])[1])
        for i, row in enumerate(total):
            prefix = ''.join(map(str,y[3*i:3*i+3]))
            expected, part = _literal(3,words[:i],prefix)
            self.assertEqual(row.tolist(),expected)
            self.assertEqual(match[i].tolist(),part)

    def test_forced_nodes_are_free(self):
        # Four unseen words, one immediate repeat after the dictionary is full.
        y = list(map(int,"0001101111"))
        c = replay.counts(y)[0]
        self.assertEqual(c.sum(axis=0).tolist(),[[3,0],[0,0],[1,0],[0,0]])
        self.assertEqual(replay.counts([1])[0].sum(),0)
        for n in range(1,32):
            # Exhaust nonempty leaf occupancy combinations. Zero probability
            # must coincide exactly with a missing leaf, also at extreme priors.
            present = [(n >> i) & 1 for i in range(5)]
            totals = np.tile(present,(16,1))
            p = replay._priors(self.laws,np.arange(16),totals)
            self.assertTrue(np.all(p.sum(axis=-1) == 1))
            self.assertTrue(np.all((p > 0) == totals))

    def test_batch_and_training_agreement(self):
        for y in (self.y, np.zeros(51,dtype=int), np.arange(124)%2, [1]):
            out = replay.replay(y,self.laws)
            self.assertEqual(out["counts"].dtype,np.uint16)
            np.testing.assert_array_equal(out["counts"],replay.counts(y))
            np.testing.assert_array_equal(out["counts"],novelty.counts(y))
            bank = novelty.members(novelty.features(y),self.laws)
            codes = np.column_stack([mixture(y,q) for q in bank.transpose(1,0,2)])
            for name, want in (("members",bank),("codes",codes)):
                self.assertEqual(out[name].dtype,np.int32)
                np.testing.assert_array_equal(out[name],want)
            for w,(events,match,total,ctx) in enumerate(out["groups"],2):
                n = (len(y)+w-1)//w
                self.assertEqual(events.shape,(n,))
                self.assertEqual(ctx.shape,(n,))
                self.assertEqual(total.shape,(n,5))
                self.assertTrue(np.all(match <= total))
                self.assertTrue(np.all(total.sum(1) == (1<<20)+(1<<w)))
                self.assertEqual(events[-1] == -1, len(y)%w != 0)

    def test_suffix_and_wake_state(self):
        y = self.y[:649]
        changed = y.copy()
        changed[-1] ^= 1
        a = replay.replay(y,self.laws[:2])
        b = replay.replay(changed,self.laws[:2])
        for name in ("members","codes"):
            np.testing.assert_array_equal(a[name],b[name])
        def corrupt(state):
            self.assertEqual(state.t,648)
            restored = deepcopy(state)
            restored.readers[0].decisions.clear()
            return restored
        with patch("novelty.replay.deepcopy",side_effect=corrupt):
            with self.assertRaisesRegex(ArithmeticError,"Wake changed final state"):
                replay.replay(y,self.laws[:1])

    def test_invalid_inputs(self):
        for bits in ([], [1,-1], [0,.5], [[1]], np.zeros(1601)):
            with self.assertRaises(ValueError):
                replay.counts(bits)
            with self.assertRaises(ValueError):
                replay.replay(bits,self.laws)
        bad = self.laws[:1].copy()
        bad[0,0,0,0] = 0
        for tables in (bad, self.laws[0], self.laws[:0], self.laws.astype(int)):
            with self.assertRaises(ValueError):
                replay.replay([0,1],tables)
