from fractions import Fraction
from math import prod
import unittest

import numpy as np

from merging import veto as v


class PairReplay(unittest.TestCase):
    def test_arbitrary_bayes_starts(self):
        bank = np.array([[1,2,400],[301,199,12],[65000,8,2],[101,1002,60]])
        ceiling = v.ceiling(bank)
        factor = prod(Fraction(1+min(row),min(row)) for row in bank.tolist())
        self.assertTrue(2**(ceiling-1)<factor<=2**ceiling)
        best = max(prod(row) for row in bank.T.tolist())
        for w in ([1,1,1],[0,10,5],[1,0,0],[99,187,0]):
            value = Fraction(1)
            for row in bank.tolist():
                before = sum(w)
                w = [x*p for x,p in zip(w,row,strict=True)]
                value *= 1+Fraction(sum(w),before)
            self.assertLessEqual(value,best*2**ceiling)

    def test_unrounded_zero_and_omission(self):
        a = dict(costs=np.full((16,9,2,77,3),1200.))
        x = dict(costs=np.full((9,6),1204*v._UNIT,dtype=np.uint64),rounding=np.ones(9,dtype=np.int64))
        x["costs"][1,5] = 1198*v._UNIT
        x["costs"][1,4] = 1199*v._UNIT
        (w,m,upper),omit = v.ratios(a,x)
        self.assertEqual(w,2*m)
        self.assertEqual(upper/w,Fraction(3001,2000))
        self.assertEqual(omit[1],[0]*3)
        self.assertTrue(all(row[2]>upper for i,row in enumerate(omit) if i!=1))

    def test_fresh_gain_sign(self):
        x = dict(second=np.full((9,6),350*v._UNIT,dtype=np.uint64))
        x["second"][:,3] += 84*v._UNIT
        self.assertEqual(v.savings(x,"second",0),[-1]*10)
        x["second"][3,3] -= 168*v._UNIT
        self.assertEqual(v.savings(x,"second",0)[4],-1)
        self.assertEqual(v.savings(x,"second",0)[0],Fraction(-7,9))

    def test_reprice_synthetic(self):
        data = bytes(64)
        y = np.zeros(512,dtype=np.int64)
        row = v.merging.bank(y)
        table,grid,tags = v.screen.paths(y,row)
        info = {k:row[k] for k in ("stats","gains","work")}
        info.update(grid=grid,trace=v.home.price(y,table),tags=tags)
        x = v.replay((data,info))
        self.assertEqual(x["costs"][5],x["totals"][:,1].min())
        self.assertEqual(x["hashes"][0],tags[0])
        self.assertEqual(x["hashes"][2],tags[170])
        info["trace"][5,0] += 1
        with self.assertRaisesRegex(ValueError,"Changed trace"):
            v.replay((data,info))
