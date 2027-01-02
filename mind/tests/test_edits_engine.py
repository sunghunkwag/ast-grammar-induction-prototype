"""Synthetic checks for private replay, delayed supervision and strict validation."""
from collections import defaultdict
from math import floor,log2
import unittest

import numpy as np

from judge import edits


def literal(y,w):
    """One independent counter dictionary per node, traversing in index order."""
    counts = [defaultdict(lambda:[0,0]) for _ in range(585)]
    out = []
    for t,bit in enumerate(y.tolist()):
        prev = y[t-w] if t>=w else 0
        old = y[t-2*w] if t>=2*w else 0
        pred = (prev,old,y[t-1] if t%w else 0,prev^old)
        keys,row = [],[]
        for j in range(585):
            p,a = divmod(j-1,8)
            key = int(2*keys[p]+pred[a%4]) if j else t%w
            keys.append(key)
            s,n = counts[j][key]
            value = max(512,min(65024,floor(65536*(s+.5)/(n+1)+.5)))
            target = bit
            if j and a>=4 and row[p]>=32768:
                value = 65536-value
                target = 1-bit
            row.append((row[p]+value+1)//2 if j else value)
            counts[j][key] = [s+target,n+1]
        out.append(row)
    return np.array(out)


def blank(n=8,k=1):
    return np.zeros((n,16,73,8),np.int64),np.zeros((k,3,8,4),np.int64)


class Grammar(unittest.TestCase):
    def test_literal_entire_bank(self):
        y = np.random.default_rng(709).integers(2,size=49)
        q = edits.bank(y)
        self.assertEqual(q.shape,(49,16,585))
        self.assertEqual(q.dtype,np.uint16)
        np.testing.assert_array_equal(q[:2],32768)
        for w in range(2,18):
            np.testing.assert_array_equal(q[:,w-2],literal(y,w))

    def test_restart_suffix_and_clipping(self):
        y = np.random.default_rng(814).integers(2,size=749)
        q = edits.bank(y)
        np.testing.assert_array_equal(q,edits.bank(y,wake=648))
        y[648:] ^= 1
        r = edits.bank(y)
        np.testing.assert_array_equal(q[:649],r[:649])
        self.assertTrue(np.any(q[649:]!=r[649:]))
        self.assertEqual(edits.bank(np.ones(150))[-1,0,0],65024)
        self.assertEqual(edits.bank(np.zeros(150))[-1,0,0],512)

    def test_prices(self):
        y = np.random.default_rng(375).integers(2,size=320)
        q = edits.bank(y)
        g = edits.gain(y,q)
        self.assertEqual(g.shape,(3,16,73,8))
        self.assertEqual(g.dtype,np.int64)
        def price(block,width,node):
            xs = slice(128*block,128*(block+1))
            return sum(floor((16-log2(int(c) if bit else 65536-int(c)))*2**20+.5)
                       for bit,c in zip(y[xs],q[xs,width,node],strict=True))
        for block,width,p in ((0,1,0),(1,12,1),(2,15,72)):
            for a in range(8):
                self.assertEqual(g[block,width,p,a],
                                 price(block,width,p)-price(block,width,8*p+1+a))

    def test_training_bins_and_delayed_targets(self):
        g,_ = blank(2)
        u = 2*edits.SCALE
        g[0,:,:,:] = [-u,-u+1,0,1,u,u+1,-u-1,-1]
        g[1,:,:,:] = np.arange(-3,5)
        s = edits.stats(g)
        for d,count in enumerate((16,128,1024)):
            for i,k in enumerate((0,1,1,2,2,3,0,1)):
                np.testing.assert_array_equal(s[d,i,k],[(i-3)*count,count])
                self.assertEqual(s[d,i,:,1].sum(),count)
        np.testing.assert_array_equal(edits.stats(g[:1]),0)
        np.testing.assert_array_equal(edits.stats(g[:0]),0)

    def test_round_once(self):
        s = np.zeros((2,3,8,4,2),np.int64)
        s[:,0,0,:,1] = 2
        s[:,0,0,:,0] = [-10,-9,8,9]
        s[1,0,0,:,0] *= -1
        np.testing.assert_array_equal(edits.fit(s)[:,0,0], [[-1,0,0,1],[1,1,0,0]])
        np.testing.assert_array_equal(edits.fit(s.sum(axis=0)),0)
        s[0,0,0,:,0] = 15
        np.testing.assert_array_equal(edits.fit(s,no_bin=True)[0,0,0],3)


class Proposal(unittest.TestCase):
    def test_delayed_and_strict(self):
        g,laws = blank()
        # The earliest possible change is block 2. A tie in block 1
        # prevents that proposal from being adopted.
        laws[0,:,2] = 1
        g[0] = 1
        g[1] = 0
        g[2:] = 1
        x,a = edits.schedule(g,laws,return_actions=True)
        np.testing.assert_array_equal(x[:,0,0],[0,0,0,3,27,219,219,219])
        np.testing.assert_array_equal(a[:,0,0],[2,2,2,2,-1,-1,-1,-1])
        self.assertTrue((x==x[:,:,:1]).all())
        for i in range(len(g)):
            y = g.copy()
            y[i:] = -3
            q = edits.schedule(y,laws)
            np.testing.assert_array_equal(x[:i+1],q[:i+1])

    def test_controls(self):
        g,laws = blank(7)
        g[:] = np.arange(1,9)
        laws[0,:,6,:] = 9
        laws[0,:,3,:] = 6
        def paths(mode):
            return edits.schedule(g,laws,mode)[:,0,0]
        for mode in ("local","edit","no_bin"):
            np.testing.assert_array_equal(paths(mode),[0,0,7,63,511,511,511])
        np.testing.assert_array_equal(paths("greedy"),[0,0,8,72,584,584,584])
        np.testing.assert_array_equal(paths("exhaustive"),[0,8,72,584,584,584,584])
        np.testing.assert_array_equal(paths("direct"),[0,0,4,36,292,292,292])
        np.testing.assert_array_equal(paths("shallow"),[0,0,7,7,7,7,7])
        np.testing.assert_array_equal(paths("shuffle"),[0,0,3,27,219,219,219])
        np.testing.assert_array_equal(paths("fixed"),[0,0,1,10,83,83,83])
        np.testing.assert_array_equal(paths("root"),0)
        # Replay has no complete training pair after block zero and ties to action zero.
        np.testing.assert_array_equal(paths("replay"),[0,0,1,16,136,136,136])
        _,a = edits.schedule(g,laws,"random",return_actions=True)
        random = np.random.default_rng(41723).integers(0,8,size=(13,16))
        np.testing.assert_array_equal(a[:3,0],random[:3])
        g.fill(-1)
        np.testing.assert_array_equal(paths("unchecked"),[0,0,7,63,511,511,511])
        np.testing.assert_array_equal(paths("edit"),0)

    def test_batch_and_causality(self):
        rng = np.random.default_rng(2748)
        g = rng.integers(-4000000,4000000,size=(13,16,73,8))
        laws = rng.integers(-1000,1000,size=(5,3,8,4))
        alt = g.copy()
        alt[6:] *= -1
        for mode in edits.MODES:
            with self.subTest(mode=mode):
                x,a = edits.schedule(g,laws,mode,return_actions=True)
                y,b = edits.schedule(alt,laws,mode,return_actions=True)
                np.testing.assert_array_equal(x[:7],y[:7])
                np.testing.assert_array_equal(a[:6],b[:6])
                np.testing.assert_array_equal(x[:,[2]],edits.schedule(g,laws[[2]],mode))
                np.testing.assert_array_equal(x[:6],edits.schedule(g[:6],laws,mode))

    def test_invalid(self):
        for y in ([],[.5],[2],[0,np.nan],np.zeros(1601)):
            with self.assertRaises(ValueError):
                edits.bank(y)
        g,laws = blank()
        with self.assertRaises(ValueError):
            edits.schedule(g,laws,"hindsight")
        with self.assertRaises(ValueError):
            edits.schedule(g,laws.astype(float))
        with self.assertRaises(ValueError):
            edits.gain([0],np.full((1,16,585),511))
        with self.assertRaises(ValueError):
            edits.fit(np.ones((3,8,4,2),float))
        with self.assertRaises(ValueError):
            edits.bank([1],wake=1)
        g[0,0,0,0] = 1<<61
        with self.assertRaises(ValueError):
            edits.stats(g)
