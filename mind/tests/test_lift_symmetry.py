"""Enumerate permutations of tiny alphabets to check both counting algorithms."""
from itertools import permutations,product
import unittest

import numpy as np

from lift import symmetry as s


def exhaustive(tokens):
    reorders = set(permutations(tokens))
    raw = {tuple(table[z] for z in tokens) for table in permutations(range(4))}
    tree = {tuple(2*((z//2)^change)+((z%2)^flags[z//2]) for z in tokens)
            for change in range(2) for flags in product(range(2),repeat=2)}
    def both(arrays):
        return len({tuple(row) for vals in arrays for row in permutations(vals)})
    return len(raw),len(reorders),both(raw),len(tree),both(tree)


class Symmetry(unittest.TestCase):
    def test_exhaustive_binary(self):
        for n in range(1,5):
            for tokens in product(range(4),repeat=n):
                y = np.array([divmod(z,2) for z in tokens])
                actual = exhaustive(tokens)
                self.assertEqual(actual,s.sizes(y,2))
                self.assertEqual(actual,s.orbit_check.counts(y,2))

    def test_deeper(self):
        rng = np.random.default_rng(82)
        for k in (4,8,16):
            for d in range(1,5):
                y = rng.integers(0,k,(200,d))
                v = s.sizes(y,k)
                self.assertEqual(v,s.orbit_check.counts(y,k))
                self.assertEqual(v,s.sizes(y[::-1],k))
                self.assertEqual(v,s.sizes((y+1)%k,k))
                if d==1:
                    self.assertEqual(v[0],v[3])
                    self.assertEqual(v[2],v[4])

    def test_identical_blocks(self):
        y = np.zeros((200,4),np.int64)
        self.assertEqual(s.sizes(y,16),(65536,1,65536,65536,65536))
        y[0,0] = -1
        with self.assertRaises(ValueError):
            s.sizes(y,16)

    def test_aggregate(self):
        cells = s.measure(np.zeros(1600,np.uint8))
        panel = {k:np.stack([v]*9) for k,v in cells.items()}
        a = dict(costs=np.full((16,9,2,377,3),8.))
        d = s.analyze(panel,a)
        self.assertEqual(d["totals"],[[9,0]]*3)
        self.assertEqual(d["rates"][0][0],d["rates"][0][3])
        self.assertGreater(d["rates"][0][1],d["rates"][0][0])
        panel["ties"][0,0,2] -= 1
        with self.assertRaises(ValueError):
            s.analyze(panel,a)
