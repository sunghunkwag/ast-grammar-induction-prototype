import unittest

import numpy as np

from edges.persistence import compare, records, render


class Persistence(unittest.TestCase):
    def test_unseen_tied_unique(self):
        support = np.zeros((48,5),dtype=np.uint64)
        support[1] = [30,3,3,9,9]
        support[2] = [2,7,7,7,7]
        query = np.zeros_like(support)
        query[0] = [7,3,1,2,9]
        query[1] = [9,8,2,1,7]
        query[2] = [9,7,3,3,7]
        rules = np.zeros((9,48),int)
        result = compare(support,query,rules)
        self.assertEqual(result["constant"],1)
        self.assertEqual(result["fit"],5)
        self.assertEqual(result["future"],-6)
        self.assertEqual(result["optimum"],13)
        self.assertEqual(result["groups"],[[1,-4,6,0],[1,0,7,1],[1,-2,6,6]])
        self.assertEqual(result["foreign"],[-7]*8)

    def test_selection_ignores_query(self):
        rng = np.random.default_rng(23)
        prices = rng.integers(1,2**61,size=(9,2,32,48,5),dtype=np.uint64)
        rules = rng.integers(0,5,size=(16,9,2,3,48))
        a,_ = records(prices,rules)
        prices[:,1] = 1
        b,_ = records(prices,rules)
        for left,right in zip(a,b,strict=True):
            for k in ("fit","width","constant"):
                self.assertEqual(left[k],right[k])
            self.assertEqual(right["future"],0)
        text = render(dict(prices=prices,rules=rules,costs=np.ones((16,9,2,49,3))))
        self.assertIn("Retain at least half of a positive support gain | Fail",text)
