"""Check sparse analogy replay against exhaustive cells and the batched judge."""
from copy import deepcopy
import unittest
from unittest.mock import patch

import numpy as np

from analogy import replay
from interleave.mix import mixture
from judge import analogy


def stream(w,words,tail=''):
    return list(map(int,''.join(f"{v:0{w}b}" for v in words)+tail))


def label(w,past,v,token):
    last = past[-129:]
    xor = [a for a,b in zip(last,last[1:]) if a^b==last[-1]^v]
    add = [a for a,b in zip(last,last[1:]) if (b-a-v+last[-1])%(1<<w)==0]
    if not xor and not add:
        return 108
    op = 2 if xor and add else int(bool(add))
    votes = min(2,(len(xor)+len(add)).bit_length()-1)
    dist = min(bin(a^last[-1]).count("1") for a in xor+add)
    m = 0 if not dist else (1 if dist<=w/4 else 2)
    s = int(token>=1+(1<<(20-w)))
    return int(np.ravel_multi_index((int(v in past),op,votes,m,s),(2,3,3,3,2)))


def alphabet(w,past,prefix):
    """Expand every private word, then deduplicate by registered cell."""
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
    labels = [label(w,past,v,a+1) for v,a in enumerate(extras)]
    cells = sorted(set(labels),key=lambda x:-1 if x==108 else x)
    match,total = [0]*len(cells),[0]*len(cells)
    actual = -1
    for v,c in enumerate(labels):
        r = past.count(v)
        d = sum(x==past[-1] and y==v for x,y in zip(past,past[1:]))
        a = 1+extras[v]+4096*(r+4*d)
        total[cells.index(c)] += a
        if stream(w,[v])[:len(prefix)]==prefix:
            match[cells.index(c)] += a
            if len(prefix)==w:
                actual = c
    return cells,match,total,actual


class ReplayTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        rng = np.random.default_rng(91273)
        cls.y = rng.integers(2,size=1600)
        cls.laws = rng.integers(128,32769,size=(9,16,109),dtype=np.uint16)

    def test_exhaustive_ledgers(self):
        rng = np.random.default_rng(52188)
        for w in (2,3,4):
            words = rng.integers(1<<w,size=140 if w==2 else 52).tolist()
            y = stream(w,words,'1'*(w-1))
            result = replay.replay(y,self.laws[:1])
            event,cell,match,total,end,ids = result["groups"][w-2]
            counts = np.zeros((109,2),dtype=np.uint32)
            for i in range(len(words)+1):
                prefix = y[i*w:i*w+w]
                labels,a,t,c = alphabet(w,words[:i],prefix)
                n = len(labels)
                classes = [0 if k==108 else 1+k for k in labels]
                self.assertEqual(event[i],-1 if c==-1 else 0 if c==108 else c+1)
                self.assertEqual(end[i],i*w+len(prefix))
                self.assertEqual(ids[i].tolist(),classes+[-1]*(128-n))
                self.assertEqual(cell[i].tolist(),labels+[0]*(128-n))
                self.assertEqual(total[i].tolist(),t+[0]*(128-n))
                self.assertEqual(match[i].tolist(),a+[0]*(128-n))
                if c<0:
                    continue
                counts[c,0] += 1
                q = [v*65536//sum(t) for v in t]
                order = sorted(range(n),key=lambda k:(-(t[k]*65536%sum(t)),labels[k]))
                for j in order[:65536-sum(q)]:
                    q[j] += 1
                counts[labels,1] += np.array(q,dtype=np.uint32)
            self.assertFalse((ids[-1]==0).any())
            np.testing.assert_array_equal(result["counts"][w-2],counts)
            np.testing.assert_array_equal(replay.counts(y)[w-2],counts)

    def test_eviction_duplicates_distance_and_ties(self):
        # All three equal remainders compete for one last unit. The smallest
        # cell wins, even though the unproposed class is first in wire order.
        self.assertEqual(replay._exposure([108,3,7],[1,1,1]),[21845,21846,21845])
        r = replay._Reader(4)
        for y in [1]+[0]*129:
            r.begin(pricing=False)
            r.finish(y)
        self.assertEqual(len(r.buffer),128)
        self.assertEqual(r.edges[1][0],1)
        self.assertEqual(replay.proposals(r.buffer,0,4),{0:(2,256,0)})
        self.assertEqual(replay.proposals(r.buffer,0,4,"add"),{0:(1,128,0)})
        self.assertEqual(replay.proposals(r.buffer,0,4,"xor"),{0:(0,128,0)})
        buffer = [(1,5),(5,0)]
        self.assertEqual(replay.proposals(buffer,0,4)[4],(2,2,1))
        self.assertEqual(replay.proposals(buffer,0,4,"rotated")[4],(2,2,2))
        self.assertEqual(replay.proposals(buffer,5,4)[9],(1,1,1))
        with self.assertRaises(ValueError):
            replay.proposals([(0,0)]*129,0,4)

    def test_batched_and_scalar_agreement(self):
        for y in (self.y,np.zeros(59),np.arange(80)%2,[1]):
            out = replay.replay(y,self.laws)
            c = out["counts"]
            self.assertEqual(c.dtype,np.uint32)
            n = len(y)//np.arange(2,18)
            np.testing.assert_array_equal(c.sum(axis=1),n[:,None]*[1,65536])
            np.testing.assert_array_equal(c,replay.counts(y))
            np.testing.assert_array_equal(c,analogy.counts(y))
            q = analogy.members(analogy.features(y),self.laws)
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

        with patch("analogy.replay.deepcopy",side_effect=corrupt):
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
