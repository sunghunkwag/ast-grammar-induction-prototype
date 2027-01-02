from fractions import Fraction
from math import log2
import unittest

import numpy as np

from displacement import diagnostic as diag
from interleave.mix import mixture
from judge import displacement,home


class IdealBounds(unittest.TestCase):
    def test_exact_ratio(self):
        for a,b in ((0,0),(2,2),(3,2),(512,17),(1,799)):
            table = np.array([[a,b],[1,0]],dtype=np.int64)
            loss = sum(n*log2((a+b)/n) for n in (a,b) if n)
            bits = diag.entropy_floor(table)/diag.MICRO
            self.assertLessEqual(bits,loss+1e-10)
            self.assertLess(loss-bits,1.0001e-6)

    def test_uniform_within_band_and_tail(self):
        n = 103
        c = displacement.counts(np.zeros(n,dtype=int))
        for i in range(32):
            w = 2+i//2
            c[i,0,w-1] = c[i,0,0]
            c[i,0,0] = 0
        x = diag.floors(c,n)
        for w,uniform,cond,marginal in x:
            self.assertEqual(uniform,(w-2)*(n//w-1))
            self.assertEqual(cond,marginal)
            self.assertEqual(cond,(w+uniform)*diag.MICRO)
        c[0,0,7] += 1
        with self.assertRaises(ValueError):
            diag.floors(c,n)

    def test_actual_paths(self):
        rng = np.random.default_rng(100)
        data = rng.bytes(11)
        y = np.unpackbits(np.frombuffer(data,dtype=np.uint8)).astype(np.int64)
        laws = np.stack([displacement.counts(rng.integers(2,size=233)) for _ in range(10)])
        members = displacement.members(displacement.features(y),laws)
        q = np.column_stack([mixture(y,np.ascontiguousarray(row)) for row in members.transpose(1,0,2)])
        ref = dict(tables=laws,tags=np.array([diag.sha(col,"<u2") for col in q.T],dtype="S64"),
                   member_tags=np.array([[diag.sha(c,"<u2") for c in row.T]
                                         for row in members.transpose(1,0,2)[:9]],dtype="S64"),
                   trace=home.price(y,q))
        result = diag.replay(data,ref)
        np.testing.assert_array_equal(result["counts"],displacement.counts(y))
        ref["member_tags"][0,0] = b"f"*64
        with self.assertRaises(ValueError):
            diag.replay(data,ref)

    def test_single_omissions_and_charge(self):
        a = dict(costs=np.full((16,9,2,147,3),1000.))
        a["costs"][:,8,1,140,2] = 40.
        x = dict(floor=np.full((9,32,4),900*diag.MICRO,dtype=np.int64))
        total,omitted,by_home = diag.ratios(a,x)
        self.assertEqual(total[0],100*800/(9*(1000+Fraction(diag.CHARGE))))
        self.assertEqual(omitted[8][0],100*100/(1000+Fraction(diag.CHARGE)))
        self.assertEqual(by_home[8][0],0)
