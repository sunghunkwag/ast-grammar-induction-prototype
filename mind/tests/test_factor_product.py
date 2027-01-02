"""Synthetic checks of graph products and the adaptive wire certificate."""
from fractions import Fraction
from itertools import permutations,product
from math import prod
import unittest

import numpy as np

from factor import product as p


def all_graphs(w):
    tables = set()
    for order in permutations(range(w)):
        placed = 0
        parents = [None]*w
        for node in order:
            parents[node] = [m for m in range(1<<w) if m.bit_count()<=2 and not m&~placed]
            placed |= 1<<node
        tables.update(product(*parents))
    return tables


def brute(y,w):
    graphs = all_graphs(w)
    history = []
    out = []
    for t in range(0,len(y)-w+1,w):
        x = sum((int(y[j])^(int(y[j-w]) if j>=w else 0))<<(j-t) for j in range(t,t+w))
        scores = {}
        for i in range(w):
            for m in range(1<<w):
                if m.bit_count()>2 or m>>i&1:
                    continue
                labels = [(z>>i)&1 for z in history if not (x^z)&m]
                r = Fraction(64*sum(labels)+32,1+len(labels))
                q = max(1,min(int(r+Fraction(1,2)),63))
                scores[i,m] = q if (x>>i)&1 else 64-q
        out.append(max(prod(scores[i,m] for i,m in enumerate(g)) for g in graphs))
        history.append(x)
    return out


class AdaptiveProduct(unittest.TestCase):
    def test_all_structures(self):
        y = np.random.default_rng(701).integers(0,2,71,dtype=np.uint8)
        for w in range(2,5):
            exact = p.maximum(y,w)
            self.assertEqual(exact.dtype,np.int64)
            self.assertEqual(exact.tolist(),brute(y,w))

    def test_incomplete_suffix(self):
        y = np.random.default_rng(570).integers(0,2,75,dtype=np.uint8)
        for w in range(2,9):
            n = len(y)//w*w
            np.testing.assert_array_equal(p.maximum(y,w),p.maximum(y[:n],w))
            self.assertEqual(p.floors(p.maximum(y[:w-1],w),w),(0,0))
            self.assertEqual(p.maximum(y[:w],w).tolist(),[32**w])
            self.assertEqual(p.floors([32**w],w),(w,w-1))

    def test_price_floor(self):
        eps = Fraction(1,65536)
        for w in range(2,9):
            for a in ([63**w]*5,[1,1,2,8**w,32**w],[41**w,3,9,11**w]):
                ideal = prod(Fraction(v,64**w) for v in a)
                wire = prod((1+eps)**(w-1)*(Fraction(v,64**w)+eps) for v in a)
                for value,k in zip((ideal,wire),p.floors(a,w),strict=True):
                    self.assertLessEqual(value*(1<<k),1)
                    self.assertGreater(value*(1<<(k+1)),1)

    def test_product_inequality(self):
        eps = Fraction(1,65536)
        for w in range(2,6):
            for terms in product((Fraction(0),eps,Fraction(1,2),Fraction(1)),repeat=w):
                lhs = prod(t+eps for t in terms)
                upper = (1+eps)**(w-1)*(prod(terms)+eps)
                self.assertLessEqual(lhs,upper)

    def test_malformed(self):
        for x in ([0],[1.5],[64**3],[[8]]):
            with self.assertRaises(ValueError):
                p.floors(x,3)
        for w in (1,9):
            with self.assertRaises(ValueError):
                p.maximum([0,1],w)
