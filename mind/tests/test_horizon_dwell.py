"""Synthetic endpoint, rounding and omission checks for free switch placement."""
from itertools import product
import unittest

import numpy as np

from horizon import boundaries,dwell as d


class DwellTests(unittest.TestCase):
    def test_short_runs_at_edges(self):
        loss = np.array([[0,10],[10,0],[10,0],[10,0],[0,10]],dtype=np.int64)
        self.assertEqual(d.ends(loss,3),0)
        self.assertEqual(d.ends(loss,4),10)
        self.assertEqual(d.ends(loss,5),10)

    def test_enumerate(self):
        rng = np.random.default_rng(7352)
        for n in range(1,8):
            price = rng.integers(0,7*d.UNIT+1,(n,3),dtype=np.int64)
            best = [None]+[7*n*d.UNIT]*n
            for path in product(range(3),repeat=n):
                times = [t for t in range(1,n) if path[t]!=path[t-1]]
                gap = min((b-a for a,b in zip(times,times[1:])),default=n)
                cost = sum(int(price[t,j]) for t,j in enumerate(path))
                for k in range(1,gap+1):
                    best[k] = min(cost,best[k])
            for k in range(1,n+1):
                self.assertEqual(best[k],d.ends(price,k))
                self.assertEqual(best[k],boundaries.solve(price,k))

    def test_invalid(self):
        for p,k in [(np.array([[-1]]),1),(np.zeros((5,2)),1),(np.ones((2,3),np.int64),3)]:
            with self.assertRaises(ValueError):
                d.ends(p,k)

    def test_bounds_and_signs(self):
        x = np.full((9,2,len(d.SPACING)+2),100*d.UNIT,dtype=np.int64)
        x[0] += 100*d.UNIT
        x[:,1] += 1600
        a = dict(bounds=x[:,0,[-1,-2,0]]/d.UNIT-1e-6,
                 costs=np.full((16,9,2,325,3),220.))
        obs = d.scores(x,a)
        self.assertFalse(obs["upper"]["passed"][0][0])
        self.assertTrue(obs["lower"]["passed"][1][0])
        self.assertLess(obs["lower"]["rates"][0][0],obs["upper"]["rates"][0][0])
        self.assertIn("Never switch",d.render(dict(analysis=obs,cpu_s=1,elapsed_s=2)))
        x[1,1,2] += 1
        with self.assertRaises(ValueError):
            d.scores(x,a)
