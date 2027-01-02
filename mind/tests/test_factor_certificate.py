"""Synthetic graph enumeration for the independent price certificate."""
from functools import lru_cache
from itertools import permutations,product
import unittest

import numpy as np

from factor import certificate as c


@lru_cache(None)
def fee(k):
    v = k**4096
    e = v.bit_length()-1
    if (1<<e)<v:
        e += 1
    return 6*4096-e


def graphs(w):
    # Construct all topological orders, permitting only previously placed parents.
    found = set()
    for order in permutations(range(w)):
        actions = [[] for _ in order]
        present = 0
        for node in order:
            actions[node] = [x for x in range(1<<w) if not x&~present and x.bit_count()<=2]
            present |= 1<<node
        found.update(product(*actions))
    return found


def enumerate_bounds(y,w):
    history = []
    prices,adjusted = [],[]
    for t in range(0,len(y)-w+1,w):
        x = [int(y[j])^(int(y[j-w]) if j>=w else 0) for j in range(t,t+w)]
        word = sum(b<<i for i,b in enumerate(x))
        group = []
        for i in range(w):
            entry = {}
            for m in range(1<<w):
                if m>>i&1 or m.bit_count()>2:
                    continue
                prior = [z>>i&1 for z in history if not (word^z)&m]
                q,r = divmod(32*(1+2*sum(prior)),1+len(prior))
                q = min(63,max(1,q+int(2*r>=1+len(prior))))
                entry[m] = fee(q if x[i] else 64-q)
            group.append(entry)
        history.append(word)
        prices.append(group)
        u = -(-sum(max(p.values()) for p in group)//4096)
        # Obtain the exact floor using a comparison with powers of two.
        m = (65536**w>>u)+65537**w-65536**w
        v = m**256
        k = 4096*w-v.bit_length()
        if v==1<<(v.bit_length()-1):
            k += 1
        adjusted.append([{mask:p*k//(256*u) for mask,p in row.items()} for row in group])
    def price(g,group):
        return sum(group[i][m] for i,m in enumerate(g))
    options = graphs(w)
    costs = {g:sum(price(g,grp) for grp in prices) for g in options}
    return (min(costs.values()),
            min(costs[g] for g in options if all(m<1<<i for i,m in enumerate(g))),
            sum(min(price(g,grp) for g in options) for grp in prices),
            min(sum(price(g,grp) for grp in adjusted) for g in options)-len(prices))


class PriceCertificate(unittest.TestCase):
    def test_rounding(self):
        for j in range(1,64):
            self.assertEqual(c._fees()[j],fee(j))
        for w in range(2,9):
            for u,k in enumerate(c._slope_numerators(w).tolist()[1:],1):
                m = (1<<(16*w-u))+65537**w-65536**w
                v = m**256
                self.assertLessEqual(v<<k,1<<(4096*w))
                self.assertGreater(v<<(k+1),1<<(4096*w))

    def test_exhaustive_small_graphs(self):
        y = np.random.default_rng(676).integers(0,2,53,dtype=np.uint8)
        observed = c.bounds(y)
        self.assertEqual(observed.shape,(7,4))
        self.assertEqual(observed.dtype,np.int64)
        for w in range(2,5):
            self.assertEqual(tuple(observed[w-2]),enumerate_bounds(y,w))

    def test_first_group_and_incomplete_suffix(self):
        self.assertFalse(c.bounds([1]).any())
        y = np.zeros(8,dtype=np.uint8)
        row = c.bounds(y)[6]
        self.assertEqual(list(row[:3]),[8*4096]*3)
        self.assertLess(row[3],row[0])
        for tail in ([1],[1,1,0,1,0,1,1]):
            np.testing.assert_array_equal(c.bounds(np.r_[y,tail])[6],row)

    def test_dominance(self):
        y = np.random.default_rng(177).integers(0,2,144,dtype=np.uint8)
        for data in (y,np.zeros_like(y)):
            fixed,ordered,switch,adjusted = c.bounds(data).T
            self.assertTrue((switch<=fixed).all())
            self.assertTrue((fixed<=ordered).all())
            self.assertTrue((adjusted<fixed).all())
