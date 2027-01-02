"""Small exhaustive and disclosure tests for the external factor judge."""
from fractions import Fraction
from itertools import permutations,product
import math
import unittest

import numpy as np

from judge import factor as f


def bits(n,seed=7353):
    return np.random.default_rng(seed).integers(0,2,n,dtype=np.uint8)


def parents(w,i):
    return [p for p in range(1<<w) if not (p>>i)&1 and p.bit_count()<=2]


def brute(cost,w,mode):
    """Enumerate elimination orders and every legal choice in that order."""
    best = None
    for order in permutations(range(w)):
        legal = []
        for j,i in enumerate(order):
            rest = sum(1<<k for k in order[j+1:])
            opts = [p for p in parents(w,i) if not p&~rest]
            if mode=="ordered":
                opts = [p for p in opts if p<1<<i]
            elif mode=="forest":
                opts = [p for p in opts if p.bit_count()<=1]
            elif mode=="reverse":
                opts = [p for p in opts if p%(2<<i)==0]
            legal.append(opts)
        for masks in product(*legal):
            actions = tuple(zip(order,masks,strict=True))
            value = sum(int(cost[i,parents(w,i).index(m)]) for i,m in actions)
            best = min(best,(value,actions)) if best else (value,actions)
    return [dict(best[1])[i] for i in range(w)]


def number(x):
    return sum(int(b)<<i for i,b in enumerate(x))


def probability(history,x,i,p):
    rows = [r for r in history if (number(r)^number(x))&p==0]
    yes = sum(r[i] for r in rows)
    q = int(Fraction(32*(2*yes+1),len(rows)+1)+Fraction(1,2))
    return min(63,max(1,q))


def changes(y,w):
    return [int(b)^(int(y[t-w]) if t>=w else 0) for t,b in enumerate(y)]


def reference(y,w,masks):
    history,open_group,out = [],[],[]
    for t,b in enumerate(changes(y,w)):
        i = t%w
        prev = int(y[t-w]) if t>=w else 0
        mass = [0,0]
        for extension in product((0,1),repeat=w-i):
            x = open_group+list(extension)
            likelihood = 1
            for j,p in enumerate(masks):
                q = probability(history,x,j,int(p))
                likelihood *= q if x[j] else 64-q
            mass[extension[0]^prev] += likelihood
        if i==0 and sum(mass)!=64**w:
            raise ValueError("Invalid joint")
        raw = int(Fraction(65536*mass[1],sum(mass))+Fraction(1,2))
        out.append(min(65535,max(1,raw)))
        open_group.append(b)
        if len(open_group)==w:
            history.append(open_group)
            open_group = []
    return out


class StructureTests(unittest.TestCase):
    def test_complete_group_prices(self):
        y = bits(53)
        result = f.train(y)
        expected = np.zeros((7,8,29),np.int64)
        for w in range(2,9):
            z = changes(y,w)
            rows = [z[i:i+w] for i in range(0,len(y)-w+1,w)]
            for i in range(w):
                for k,p in enumerate(parents(w,i)):
                    for g,x in enumerate(rows):
                        q = probability(rows[:g],x,i,p)
                        loss = -math.log2((q if x[i] else 64-q)/64)
                        expected[w-2,i,k] += int((1<<20)*loss+.5)
        np.testing.assert_array_equal(result,expected)

    def test_exhaustive_small_graphs_with_ties(self):
        stats = np.random.default_rng(18).integers(0,4,(3,7,8,29))
        stats[0] = 0
        for mode in ("factor","ordered","forest","reverse"):
            graphs = f.fit(stats,mode)
            self.assertFalse(graphs[0].any())
            for w in (2,3,4):
                for k in range(len(stats)):
                    expected = brute(stats[k,w-2],w,mode)
                    np.testing.assert_array_equal(graphs[k,w-2,:w],expected)
                    self.assertFalse(graphs[k,w-2,w:].any())

    def test_graph_interventions(self):
        x = np.zeros((1,7,8),dtype=np.int64)
        x[0,6,2] = 128+2
        x[0,6,7] = 1
        expected = np.zeros_like(x)
        expected[0,6,2] = 2
        expected[0,6,7] = 1
        np.testing.assert_array_equal(f.transform(x,"strip"),expected)
        p = np.random.default_rng(73408).permutation(8)
        expected[:] = 0
        expected[0,6,p[2]] = (1<<p[7])+(1<<p[1])
        expected[0,6,p[7]] = 1<<p[0]
        np.testing.assert_array_equal(f.transform(x,"shuffle"),expected)

    def test_invalid_graphs(self):
        for m in ([2,1,0,0],[4,1,2,0],[14,0,0,0],[1,0,0,0],[16,0,0,0]):
            x = np.zeros((1,7,8),dtype=np.int64)
            x[0,2,:4] = m
            with self.assertRaises(ValueError):
                f.members(bits(17),x)
        x = np.zeros((1,7,8),dtype=np.int64)
        x[0,0,2] = 1
        with self.assertRaises(ValueError):
            f.transform(x,"shuffle")
        with self.assertRaises(ValueError):
            f.train(np.array([0,2]))


class MarginalTests(unittest.TestCase):
    def setUp(self):
        stats = np.random.default_rng(234).integers(0,1000,(3,7,8,29))
        self.maps = f.fit(stats)

    def test_against_scalar_assignments(self):
        y = bits(45)
        q = f.members(y,self.maps[:1])
        self.assertEqual(q.shape,(45,1,7))
        self.assertEqual(q.dtype,np.int32)
        for w in range(2,9):
            np.testing.assert_array_equal(q[:,0,w-2],reference(y,w,self.maps[0,w-2,:w]))

    def test_equivalent_graphs(self):
        # Two balanced completed change observations 00 and 11 make
        # either choice of root give the same joint at the third group.
        y = np.array([0,0,1,1,0,1])
        x = np.zeros((3,7,8),np.int64)
        x[1,0,0] = 2
        x[2,0,1] = 1
        q = f.members(y,x)
        np.testing.assert_array_equal(q[4:,1,0],[32768,16384])
        np.testing.assert_array_equal(q[4:,1,0],q[4:,2,0])
        self.assertEqual(q[5,0,0],32768)

    def test_disclosure_and_partial_tail(self):
        y = bits(273)
        def both(z):
            return np.concatenate((f.members(z,self.maps),f.controls(z)),axis=1)
        ref = both(y)
        for t in (0,1,6,7,8,32,63,64,65,127,128,129,254,255,256,257,271):
            changed = y.copy()
            changed[t:] ^= 1
            np.testing.assert_array_equal(both(changed)[:t+1],ref[:t+1])
            np.testing.assert_array_equal(both(y[:t+1]),ref[:t+1])

    def test_replay_boundaries(self):
        y = bits(354)
        out = f.controls(y)
        split = f.members(y,np.zeros((1,7,8),np.int64))
        np.testing.assert_array_equal(out[:,1],split[:,0])
        for w in range(2,9):
            start = 32*w
            np.testing.assert_array_equal(out[:start,0,w-2],out[:start,1,w-2])
            graphs = f.fit(f.train(y[:start])[None])
            replay = f.members(y,graphs)
            np.testing.assert_array_equal(out[start:2*start,0,w-2],replay[start:2*start,0,w-2])
        y = np.tile([0,0,1,1,1,1,0,0],10)
        codes = f.controls(y)
        self.assertTrue(np.any(codes[64:,0,0]!=codes[64:,1,0]))

    def test_joint_pseudocounts(self):
        y = bits(91)
        q = f.controls(y)[:,3,:]
        for w in range(2,9):
            z = changes(y,w)
            for t in range(len(y)):
                prev = y[t-w] if t>=w else 0
                length = t%w
                past = [z[i:i+w] for i in range(0,t-length,w)]
                matches = [x for x in past if x[:length]==z[t-length:t]]
                count = sum(x[length]!=prev for x in matches)
                total = 2*len(matches)+(1<<(w-length))
                num = 2*count+(1<<(w-length-1))
                self.assertEqual(q[t,w-2],int(Fraction(65536*num,total)+Fraction(1,2)))

    def test_large_integer_and_ties(self):
        den = np.array([1<<48,1<<48,1<<48,1<<48,1<<48],np.int64)
        num = np.array([1,(1<<48)-1,1<<47,(1<<47)+(1<<31),(1<<47)+(1<<31)-1],np.int64)
        np.testing.assert_array_equal(f._wire(num,den),[1,65535,32768,32769,32768])
