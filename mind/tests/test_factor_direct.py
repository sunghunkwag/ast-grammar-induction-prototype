"""Synthetic checks for the independent causal graph replay."""
from fractions import Fraction
from itertools import product
from math import log2
import unittest

import numpy as np

from factor import direct as d


def bits(n=284):
    return np.random.default_rng(282).integers(0,2,n,dtype=np.uint8)


def synthetic():
    return np.random.default_rng(111).integers(0,3,(2,7,8,29))


def scalar_prices(words,i,m):
    """Individual prices with a fresh list of observations per parent assignment."""
    prior = {}
    price = 0
    for word in words.tolist():
        parents = tuple(b for j,b in enumerate(word) if (m>>j)&1)
        samples = prior.setdefault(parents,[])
        p = Fraction(32*(2*sum(samples)+1),len(samples)+1)
        code = min(63,max(1,int(p+Fraction(1,2))))
        observed = code if word[i] else 64-code
        price += int(-log2(observed/64)*(1<<20)+.5)
        samples.append(word[i])
    return price


def optimal(score,mode):
    """Enumerate complete candidate graphs and derive a reverse removal order."""
    w = len(score)
    masks = [[m for m in d._masks(w,i)
              if (mode!="forest" or m.bit_count()<2)
              and (mode!="ordered" or m<(1<<i))
              and (mode!="reverse" or m%(1<<i)==0)] for i in range(w)]
    choices = []
    for graph in product(*masks):
        left = set(range(w))
        order = []
        while left:
            sinks = [i for i in left if not any(graph[j]>>i&1 for j in left)]
            if not sinks:
                break
            i = min(sinks)
            order.append((i,graph[i]))
            left.remove(i)
        if not left:
            cost = sum(int(score[i,d._masks(w,i).index(m)]) for i,m in enumerate(graph))
            choices.append((cost,order,graph))
    return min(choices)[2]


class DirectSearch(unittest.TestCase):
    def test_scores_and_padding(self):
        y = bits(89)
        x = d.train(y)
        self.assertEqual(x.shape,(7,8,29))
        self.assertEqual(x.dtype,np.int64)
        for k,w in enumerate(range(2,9)):
            raw = y[:len(y)//w*w].reshape(-1,w)
            z = raw.copy()
            z[1:] ^= raw[:-1]
            for i in range(w):
                legal = d._masks(w,i)
                for j,m in enumerate(legal):
                    self.assertEqual(x[k,i,j],scalar_prices(z,i,m))
                self.assertFalse(x[k,i,len(legal):].any())
            self.assertFalse(x[k,w:].any())

    def test_discard_partial(self):
        y = bits(113)
        for k,w in enumerate(range(2,9)):
            complete = len(y)//w*w
            np.testing.assert_array_equal(d.train(y)[k],d.train(y[:complete])[k])

    def test_search_and_ties(self):
        x = synthetic()
        x = np.concatenate((x,x*0))
        for mode in ("factor","ordered","forest","reverse"):
            result = d.fit(x,mode)
            for k,w in enumerate(range(2,5)):
                for graph,table in zip(result[:,k,:w],x[:,k,:w],strict=True):
                    self.assertEqual(tuple(graph),optimal(table,mode))
            for k,w in enumerate(range(2,9)):
                self.assertFalse(result[:,k,w:].any())

    def test_transforms(self):
        maps = d.fit(synthetic())
        strip = d.transform(maps,"strip")
        shuffle = d.transform(maps,"shuffle")
        for w in range(2,9):
            p = np.random.default_rng(73400+w).permutation(w)
            for i,j in product(range(w),repeat=2):
                e = maps[:,w-2,i]>>j&1
                np.testing.assert_array_equal(shuffle[:,w-2,p[i]]>>p[j]&1,e)
                np.testing.assert_array_equal(strip[:,w-2,i]>>j&1,e*(j<i))

    def test_invalid_graphs(self):
        for parent in ([2,1,0,0],[0,0,4,6],[14,0,0,0],[0,0,0,16]):
            a = np.zeros((1,7,8),dtype=np.int64)
            a[0,2,:4] = parent
            with self.assertRaises(ValueError):
                d.members(bits(),a)
        with self.assertRaises(ValueError):
            d.members(bits(),np.ones((1,7,8),dtype=np.int64))
        with self.assertRaises(ValueError):
            d.train([1,1,3,0])


class DirectPredictions(unittest.TestCase):
    def test_wire_rounding_near_maximum(self):
        z = np.array([1,1<<47,(1<<48)-1,32769,1],np.int64)
        n = np.array([1<<48,1<<48,1<<48,131072,131072],np.int64)
        self.assertEqual(list(d._wire(z,n)),[1,32768,65535,16385,1])

    def test_equal_distribution_different_order(self):
        # After words 00 and 11, a single edge in either direction gives
        # P(00)=P(11)=3/8, P(01)=P(10)=1/8. Test both possible third prefixes.
        graphs = np.zeros((2,7,8),dtype=np.int64)
        graphs[0,0,1] = 1
        graphs[1,0,0] = 2
        for x in (0,1):
            q = d.members(np.array([0,0,1,1,x,0]),graphs)
            self.assertTrue((q[4,:,0]==32768).all())
            self.assertTrue((q[5,:,0]==(49152 if x else 16384)).all())
            self.assertNotEqual(q[2,0,0],q[2,1,0])

    def test_prefix_isolation_and_replay(self):
        y = bits(92)
        m = d.fit(synthetic())
        q = d.members(y,m)
        r = d.controls(y)
        for t in (0,5,63,64,65,89):
            changed = y.copy()
            changed[t:] ^= 1
            np.testing.assert_array_equal(q[:t+1],d.members(changed,m)[:t+1])
            np.testing.assert_array_equal(r[:t+1],d.controls(changed)[:t+1])

    def test_every_hidden_suffix(self):
        y = bits(19)
        m = np.zeros((1,7,8),np.int64)
        for w in range(2,9):
            m[0,w-2,w-2] = 1<<(w-1)
        p = d.members(y,m)
        for t in range(len(y)):
            z = y.copy()
            z[t:] ^= 1
            np.testing.assert_array_equal(d.members(z,m)[:t+1],p[:t+1])

    def test_replay_reconstructs_history(self):
        y = bits(274)
        q = d.controls(y)
        self.assertEqual(q.shape,(274,5,7))
        for k,w in enumerate(range(2,9)):
            length = 32*w
            np.testing.assert_array_equal(q[:length,0,k],q[:length,1,k])
            for start in range(length,len(y),length):
                graph = d.fit(d.train(y[:start])[None])[0,k,:w]
                state = d._Cursor(graph)
                for b in y[:start]:
                    state.reveal(b)
                for t in range(start,min(len(y),start+length)):
                    self.assertEqual(q[t,0,k],state.issue())
                    state.reveal(y[t])
        self.assertTrue((q[:,0]!=q[:,1]).any())

    def test_joint_prefix(self):
        y = bits(47)
        q = d.controls(y)
        for k,w in enumerate(range(2,9)):
            z = y.copy()
            z[w:] ^= y[:-w]
            for t,b in enumerate(y):
                i = t%w
                ref = y[t-w] if t>=w else 0
                prev = [z[j+i]^ref for j in range(0,t-i,w)
                        if list(z[j:j+i])==list(z[t-i:t])]
                count = 1<<(w-i-1)
                p = Fraction(2*int(sum(prev))+count,2*(len(prev)+count))
                self.assertEqual(q[t,3,k],int(65536*p+Fraction(1,2)))

    def test_restart_stream(self):
        y = bits(689)
        m = d.fit(synthetic())[:1]
        p = d.members(y,m)
        np.testing.assert_array_equal(d.wake(y,m[0]),p[:,0])
        np.testing.assert_array_equal(d.wake(y[:95],m[0],17),p[:95,0])
        for w in range(2,9):
            state = d._Cursor(m[0,w-2,:w])
            for bit in y[:17]:
                state.reveal(bit)
            self.assertEqual(len(state.save()),3+16*w)
            self.assertEqual(state.save(),d._Cursor.restore(state.graph,state.save()).save())
