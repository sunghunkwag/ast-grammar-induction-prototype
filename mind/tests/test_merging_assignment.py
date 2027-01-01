"""Brute-force matching and independent dual checks on tiny synthetic inputs."""
from hashlib import sha256
from itertools import permutations
import unittest

import numpy as np

from merging import assignment as a


S = 1<<29


def graph(n,edges):
    g = np.zeros((n,n),dtype=np.int64)
    for i,j,w in edges:
        g[i,j] = g[j,i] = w
    return g


def weight(g,pairs):
    return sum(int(g[i,j]) for i,j in pairs)


def brute(g,vertices,restricted=None):
    if len(vertices)<2:
        return 0
    i = min(vertices)
    tail = vertices-{i}
    best = brute(g,tail,restricted)
    for j in tail:
        if restricted is None or (i,j) in restricted:
            best = max(best,int(g[i,j])+brute(g,tail-{j},restricted))
    return best


class Assignment(unittest.TestCase):
    def test_directed_and_undirected_brute_force(self):
        rng = np.random.default_rng(4182)
        for n in range(1,8):
            for _ in range(3):
                upper = np.triu(rng.integers(-3*S,5*S,size=(n,n)),1)
                g = upper+upper.T
                doc = a.solve(g)
                rounded = [[max(0,(int(x)+S-1)//S) for x in row] for row in g]
                best = max(sum(rounded[i][j] for i,j in enumerate(p)) for p in permutations(range(n)))
                self.assertEqual(doc["objective"],best)
                self.assertEqual(doc["dual"],best)
                self.assertIs(type(doc["objective"]),int)
                self.assertIs(type(doc["dual"]),int)
                real = brute(g,set(range(n)))
                self.assertLessEqual(2*real,S*best)
                for key in ("greedy","cycle"):
                    pairs = doc[key]
                    self.assertEqual(pairs,sorted(pairs))
                    self.assertEqual(len(set(v for edge in pairs for v in edge)),2*len(pairs))
                    self.assertTrue(all(i<j and g[i,j]>0 for i,j in pairs))
                    self.assertLessEqual(weight(g,pairs),real)

    def test_odd_cycle_gap_without_roundoff(self):
        g = graph(3,[(0,1,2*S),(1,2,2*S),(0,2,2*S)])
        doc = a.solve(g)
        self.assertEqual(doc["cycles"],1)
        self.assertEqual(doc["odd"],1)
        self.assertEqual(doc["objective"],6)
        self.assertEqual(doc["greedy"],[(0,1)])
        optimum = brute(g,{0,1,2})
        self.assertEqual(weight(g,doc["cycle"]),optimum)
        self.assertLess(2*optimum,doc["dual"]*S)

    def test_every_small_cycle_decomposition(self):
        # All positive weights below S would tie after upward rounding.
        rng = np.random.default_rng(590)
        g = np.triu(rng.integers(-6,24,size=(6,6)),1)
        g += g.T.copy()
        for p in permutations(range(6)):
            edges = {(min(i,j),max(i,j)) for i,j in enumerate(p) if i!=j}
            chosen,n,odd = a._cycles(g,p)
            self.assertTrue(set(chosen)<=edges)
            self.assertEqual(weight(g,chosen),brute(g,set(range(6)),edges))
            self.assertTrue(0<=odd<=n<=2)
        # The highest-weight edge closes the cycle.
        g = graph(4,[(0,1,7),(1,2,1),(2,3,7),(3,0,15)])
        self.assertEqual(a._cycles(g,[1,2,3,0]),([(0,3),(1,2)],1,0))
        # Omitting the closing edge wins ties.
        g[0,3] = g[3,0] = 13
        self.assertEqual(a._cycles(g,[1,2,3,0]),([(0,1),(2,3)],1,0))

    def test_independent_integer_dual(self):
        # The optimal assignment does not choose the best edge in every row.
        g = graph(4,[(0,1,10),(1,2,8),(2,3,7),(0,3,6)])
        p = np.array([1,0,3,2])
        u,v,x,z = a._dual(g,p)
        self.assertEqual(x,z)
        self.assertGreater(int(v.max()),0)
        self.assertTrue(np.all(u[:,None]+v>=g))
        self.assertEqual(x,34)
        with self.assertRaises(ValueError):
            a._dual(g,np.array([3,2,1,0]))
        with self.assertRaises(ValueError):
            a._dual(g,np.array([1,1,3,2]))

    def test_signed_extremes_and_certificate(self):
        g = graph(4,[(0,1,(1<<63)-1),(2,3,1<<62),(1,3,-(1<<63))])
        doc = a.solve(g)
        self.assertEqual(doc["objective"],2*((1<<34)+(1<<33)))
        self.assertEqual(weight(g,doc["cycle"]),(1<<63)-1+(1<<62))
        g = graph(2,[(0,1,1)])
        doc = a.solve(g)
        record = [2,0,1,1,0,1,0,1,1,0,0]
        self.assertEqual(doc["certificate"],sha256(np.array(record,dtype="<i8").tobytes()).hexdigest())
        self.assertEqual(doc,a.solve(g.copy(order="F")))
        self.assertNotEqual(doc["certificate"],a.solve(g*2)["certificate"])

    def test_greedy_ties_and_invalid_inputs(self):
        g = np.ones((6,6),dtype=np.int64)-np.eye(6,dtype=np.int64)
        self.assertEqual(a.solve(g)["greedy"],[(0,1),(2,3),(4,5)])
        self.assertEqual(a.solve(-g)["cycle"],[])
        for invalid in (np.zeros((133,133),dtype=np.int64),g[:3],np.triu(g),
                        g.astype(float),g.astype(np.uint64),g+1,g[0]):
            with self.assertRaises(ValueError):
                a.solve(invalid)
