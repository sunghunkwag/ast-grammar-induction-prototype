"""Brute-force checks of deletion thresholds, panel effects and code changes."""
from itertools import combinations
import unittest

import numpy as np

from lift import stability as s


class Stability(unittest.TestCase):
    def test_removals(self):
        rng = np.random.default_rng(897)
        for n in range(1,9):
            for _ in range(12):
                prices = rng.integers(0,5,(n,7))
                win = prices.sum(axis=0).argmin()
                answer = next((n-k for k in range(n-1,0,-1)
                               for rows in combinations(range(n),k)
                               if prices[list(rows)].sum(axis=0).argmin()!=win),None)
                self.assertEqual(answer,s.removals(prices))
        self.assertIsNone(s.removals(np.zeros((64,36),np.int64)))

    def test_tie_direction(self):
        a = np.array([[0,0],[3,1]])
        self.assertEqual(1,s.removals(a))
        self.assertIsNone(s.removals(a[:,::-1]))

    def test_order_revisit(self):
        ids = s.inventory()
        z = np.array([i.bit_count() for i in range(256)])
        self.assertEqual(s.transitions(ids,z)["distinct"],2520)
        z[z==6] = 2
        a = s.transitions(ids,z)
        self.assertEqual(a["distinct"],0)
        self.assertEqual(a["all_changed"],2520)
        z[z==4] = 2
        self.assertEqual(s.transitions(ids,z)["same_step"],[2520,2520,0])

    def test_saturation(self):
        data = np.ones((9,8,3,36),np.int64)
        data[:,0,:,1] = 0
        data[:,1:,:,0] = 0
        tags = np.array([[s.screen.sha(np.full(3,int(m==1)),"<i8")
                          for m in s.screen.SUBSETS] for _ in range(9)],dtype="S64")
        rates = dict(policy=tags,training=data,tags=tags)
        result = s.analyze(rates)
        self.assertTrue(all(e["stable"]==2 and e["remove"]==49 and e["unique"]==2
                            for e in result["details"]))
        self.assertEqual(result["groups"][0][1]["distinct"],0)
        self.assertIn("2 of eight panels",s.render(dict(analysis=result,cpu_s=1.,elapsed_s=1.)))
        tags[1,6] = b"bad"
        with self.assertRaises(ValueError):
            s.ranking(rates)
