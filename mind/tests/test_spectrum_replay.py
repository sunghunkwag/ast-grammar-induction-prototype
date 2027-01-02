"""Synthetic certificates for chronological frequency-spectrum pricing."""
from collections import Counter
from copy import deepcopy
import unittest
from unittest.mock import patch

import numpy as np

from interleave.mix import mixture
from judge import spectrum
from spectrum import replay


def alphabet(w,past,prefix):
    """Enumerate all values and reconstruct both lagged histograms from scratch."""
    words = list(range(1<<w))

    def populations(history):
        return Counter(history.count(v) for v in words)

    now = populations(past)
    ago = [populations(past[:-h]) for h in (8,32)]
    ids = sorted(now)
    cells = []
    for r in ids:
        digits = [sum(r>=j for j in (1,2,4,8,16)),sum(now[r]>=j for j in (2,5))]
        for old in ago:
            digits.append(1+int(now[r]>old[r])-int(now[r]<old[r]))
        b,p,s,l = digits
        cells.append(((b*3+p)*3+s)*3+l)
    extras = [1<<20]
    for j in reversed(range(w)):
        bits = [(v>>j)&1 for v in past]
        flips = sum(x!=y for x,y in zip(bits,bits[1:]))
        n = max(0,len(bits)-1)
        numer = 2*(n-flips if bits and bits[-1] else flips)+1
        children = []
        for a in extras:
            q,rem = divmod(a*numer,2*n+2)
            one = q+int(rem>=n+1)
            children.extend([a-one,one])
        extras = children
    match,total = [0]*len(ids),[0]*len(ids)
    for v in words:
        r = past.count(v)
        d = sum(x==past[-1] and y==v for x,y in zip(past,past[1:]))
        a = 1+extras[v]+4096*(r+4*d)
        total[ids.index(r)] += a
        if f"{v:0{w}b}".startswith(prefix):
            match[ids.index(r)] += a
    return ids,cells,match,total


class ReplayTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        rng = np.random.default_rng(44742)
        cls.y = rng.integers(2,size=1600)
        cls.laws = rng.integers(128,32769,size=(9,16,162),dtype=np.uint16)

    def test_group_ledger_and_exhausted_alphabet(self):
        for w in (2,3,4):
            words = list(range(1<<w))+[1]*17+[0,2,3,1]*7+[1,0]
            text = ''.join(f"{v:0{w}b}" for v in words)+'1'*(w-1)
            y = list(map(int,text))
            result = replay.replay(y,self.laws[:1])
            event,cell,match,total,end,ids = result["groups"][w-2]
            for i in range(len(words)+1):
                past = words[:i]
                prefix = text[i*w:i*w+w]
                classes,labels,a,t = alphabet(w,past,prefix)
                n = len(classes)
                self.assertEqual(event[i],past.count(words[i]) if i<len(words) else -1)
                self.assertEqual(end[i],i*w+len(prefix))
                self.assertEqual(ids[i].tolist(),classes+[-1]*(41-n))
                self.assertEqual(cell[i].tolist(),labels+[0]*(41-n))
                self.assertEqual(total[i].tolist(),t+[0]*(41-n))
                self.assertEqual(match[i].tolist(),a+[0]*(41-n))
            self.assertFalse((ids[-1]==0).any())
            np.testing.assert_array_equal(result["counts"][w-2],
                                          replay.counts(y[:len(words)*w])[w-2])

    def test_population_relabeling_and_ties(self):
        self.assertEqual(replay._exposure([1,1,1]),[1366,1365,1365])
        rng = np.random.default_rng(5003)
        perm = rng.permutation(16).tolist()
        a,b = replay._Reader(4),replay._Reader(4)
        for i,v in enumerate(rng.integers(16,size=200).tolist()):
            a.begin()
            b.begin()
            self.assertEqual(a.ids,b.ids)
            self.assertEqual(a.cells,b.cells)
            self.assertEqual(sum(a.history[-1].values()),16)
            self.assertEqual(sum(r*n for r,n in a.history[-1].items()),i)
            self.assertEqual(a.finish(v),b.finish(perm[v]))
        self.assertEqual(len(a.history),33)

    def test_batched_and_scalar_agreement(self):
        for y in (self.y,np.zeros(59),np.arange(80)%2,[1]):
            out = replay.replay(y,self.laws)
            c = out["counts"]
            self.assertEqual(c.dtype,np.uint32)
            n = len(y)//np.arange(2,18)
            np.testing.assert_array_equal(c.sum(axis=1),n[:,None]*[1,4096])
            np.testing.assert_array_equal(c,replay.counts(y))
            np.testing.assert_array_equal(c,spectrum.counts(y))
            q = spectrum.members(spectrum.features(y),self.laws)
            expected = np.column_stack([mixture(y,row) for row in q.transpose(1,0,2)])
            np.testing.assert_array_equal(out["members"],q)
            np.testing.assert_array_equal(out["codes"],expected)
            for w,(events,cells,match,total,end,ids) in enumerate(out["groups"],2):
                np.testing.assert_array_equal(end,np.minimum(len(y),np.arange(0,len(y),w)+w))
                self.assertEqual(events[-1]==-1,len(y)%w!=0)
                self.assertEqual(cells.shape,(len(end),41))
                self.assertTrue(np.all((ids<0)==(total==0)))
                self.assertTrue(np.all(match<=total))
                self.assertTrue(np.all(match.sum(axis=1)>0))
                complete = events>=0
                np.testing.assert_array_equal(match[complete]>0,
                                              ids[complete]==events[complete,None])

    def test_suffix_and_damaged_restart(self):
        a = self.y[:649]
        b = a.copy()
        b[-1] ^= 1
        x,z = (replay.replay(y,self.laws[:1]) for y in (a,b))
        for key in ("members","codes"):
            np.testing.assert_array_equal(x[key],z[key])

        def corrupt(state):
            self.assertEqual(state.t,648)
            other = deepcopy(state)
            other.readers[0].stats[0][0] += 1
            return other

        with patch("spectrum.replay.deepcopy",side_effect=corrupt):
            with self.assertRaisesRegex(ArithmeticError,"Wake changed final state"):
                replay.replay(a,self.laws[:1])

    def test_bad_inputs(self):
        for y in ([],[0,.5],[-1],[[1]],np.zeros(1601)):
            with self.assertRaises(ValueError):
                replay.counts(y)
            with self.assertRaises(ValueError):
                replay.replay(y,self.laws)
        for tables in (self.laws[:0],self.laws[0],self.laws.astype(int),
                       np.full_like(self.laws,127),np.full_like(self.laws,32769)):
            with self.assertRaises(ValueError):
                replay.replay([0,1],tables)
