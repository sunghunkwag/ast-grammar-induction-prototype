from fractions import Fraction
from math import floor,fsum,log2
import unittest

import numpy as np

from innovation.count import measure
from innovation.filters import switches


class CountTests(unittest.TestCase):
    def test_prior_only_against_scalar(self):
        rng=np.random.default_rng(13)
        raw=rng.integers(2,size=1600)
        mask=rng.integers(2,size=1600)
        costs,q=measure(raw,mask)
        ones=0
        prices=[]
        for t,(y,flip) in enumerate(zip(raw,mask)):
            code=floor(Fraction(32768*(2*ones+1),t+1)+Fraction(1,2))
            self.assertEqual(q[t],65536-code if flip else code)
            bit=int(y)^int(flip)
            prices.append(16-log2(code if bit else 65536-code))
            ones+=bit
        self.assertEqual(costs[0],ones)
        np.testing.assert_array_equal(costs[1:],[fsum(prices[:i]) for i in (200,800,1600)])

    def test_changed_suffix_at_block_edge(self):
        rng=np.random.default_rng(9)
        y=rng.integers(2,size=1600)
        weights=rng.integers(-1000,1000,size=64)
        def decoded(bits):
            return measure(bits,switches(np.packbits(bits).tobytes(),weights))
        costs,q=decoded(y)
        y[800:]^=1
        changed,r=decoded(y)
        np.testing.assert_array_equal(q[:801],r[:801])
        np.testing.assert_array_equal(costs[1:3],changed[1:3])
