"""Synthetic checks of chronological return clocks and pre-factor mass ledgers."""
from bisect import bisect_right
from copy import deepcopy
from statistics import median_high
import unittest
from unittest.mock import patch

import numpy as np

from gaps import replay
from interleave.mix import mixture
from judge import gaps


def stream(w,words,tail=''):
    return list(map(int,''.join(f"{v:0{w}b}" for v in words)+tail))


def label(past,word):
    positions = [j for j,v in enumerate(past) if v==word]
    if len(positions)<2:
        return 0
    gaps = [j-i for i,j in zip(positions,positions[1:])][-3:]
    g = median_high(gaps)
    age = len(past)-positions[-1]
    d = bisect_right([2,4,8,16],age)
    s = 0 if len(set(gaps))==1 else 1 if max(gaps)<=2*min(gaps) else 2
    u = next(i for i,test in enumerate((2*age<g,age<g,age==g,age<=2*g,True)) if test)
    return 1+75*(len(positions)>=4)+15*d+5*s+u


def alphabet(w,past,prefix):
    """Rebuild all masses by exhaustive expansion on small alphabets."""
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
    labels = [label(past,v) for v in range(1<<w)]
    ids = sorted(set(labels))
    match,total = [0]*len(ids),[0]*len(ids)
    for v,k in enumerate(labels):
        r = past.count(v)
        d = sum(x==past[-1] and y==v for x,y in zip(past,past[1:]))
        a = 1+extras[v]+4096*(r+4*d)
        total[ids.index(k)] += a
        if stream(w,[v])[:len(prefix)]==prefix:
            match[ids.index(k)] += a
    return ids,[v-1 if v else 150 for v in ids],match,total


class ReplayTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        rng = np.random.default_rng(51463)
        cls.y = rng.integers(2,size=1600)
        cls.laws = rng.integers(128,32769,size=(9,16,151),dtype=np.uint16)
        cls.laws[...,150] = 2048

    def test_group_ledger_and_exhausted_alphabet(self):
        for w in (2,3,4):
            words = list(range(1<<w))*2+[1]*17+[0,2,3,1]*7+[1,0]
            y = stream(w,words,'1'*(w-1))
            result = replay.replay(y,self.laws[:1])
            event,cell,match,total,end,ids = result["groups"][w-2]
            for i in range(len(words)+1):
                past = words[:i]
                prefix = y[i*w:i*w+w]
                classes,labels,a,t = alphabet(w,past,prefix)
                n = len(classes)
                self.assertEqual(event[i],label(past,words[i]) if i<len(words) else -1)
                self.assertEqual(end[i],i*w+len(prefix))
                self.assertEqual(ids[i].tolist(),classes+[-1]*(128-n))
                self.assertEqual(cell[i].tolist(),labels+[0]*(128-n))
                self.assertEqual(total[i].tolist(),t+[0]*(128-n))
                self.assertEqual(match[i].tolist(),a+[0]*(128-n))
            self.assertFalse((ids[-1]==0).any())
            np.testing.assert_array_equal(result["counts"][w-2],
                                          replay.counts(y[:len(words)*w])[w-2])

    def test_censored_waits_and_relabeling(self):
        # One return after the second 0, then two further exposures at
        # ages 1 and 2. A trailing bit cannot add an exposure or a hit.
        expected = np.zeros((151,2),dtype=np.uint32)
        expected[2] = [1,2]
        expected[18] = [0,1]
        for tail in ('','0','1'):
            y = stream(2,[0,0,0,2,1],tail)
            np.testing.assert_array_equal(replay.counts(y)[0],expected)
            np.testing.assert_array_equal(replay.replay(y,self.laws)["counts"][0],expected)
        rng = np.random.default_rng(575)
        words = rng.integers(16,size=300)
        relabeled = rng.permutation(16)[words]
        np.testing.assert_array_equal(replay.counts(stream(4,words))[2],
                                      replay.counts(stream(4,relabeled))[2])

    def test_batched_and_scalar_agreement(self):
        for y in (self.y,np.zeros(59),np.arange(80)%2,[1]):
            out = replay.replay(y,self.laws)
            c = out["counts"]
            self.assertEqual(c.dtype,np.uint32)
            self.assertFalse(c[:,150].any())
            np.testing.assert_array_equal(c,replay.counts(y))
            np.testing.assert_array_equal(c,gaps.counts(y))
            q = gaps.members(gaps.features(y),self.laws)
            expected = np.column_stack([mixture(y,row) for row in q.transpose(1,0,2)])
            np.testing.assert_array_equal(out["members"],q)
            np.testing.assert_array_equal(out["codes"],expected)
            for w,(events,cells,match,total,end,ids) in enumerate(out["groups"],2):
                np.testing.assert_array_equal(end,np.minimum(len(y),np.arange(0,len(y),w)+w))
                self.assertEqual(events[-1]==-1,len(y)%w!=0)
                self.assertEqual(cells.shape,(len(end),128))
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

        with patch("gaps.replay.deepcopy",side_effect=corrupt):
            with self.assertRaisesRegex(ArithmeticError,"Wake changed final state"):
                replay.replay(a,self.laws[:1])

    def test_bad_inputs(self):
        for y in ([],[0,.5],[-1],[[1]],np.zeros(1601)):
            with self.assertRaises(ValueError):
                replay.counts(y)
            with self.assertRaises(ValueError):
                replay.replay(y,self.laws)
        for tables in (self.laws[:0],self.laws[0],self.laws.astype(int),
                       np.full_like(self.laws,127),np.full_like(self.laws,32769),
                       np.full_like(self.laws,2047)):
            with self.assertRaises(ValueError):
                replay.replay([0,1],tables)
