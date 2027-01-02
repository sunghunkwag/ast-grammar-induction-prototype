import math
from unittest import TestCase

import numpy as np
from copula import bound, wire


class WireSensitivity(TestCase):
    def test_exact_diagonal(self):
        a = np.eye(8, dtype=int)*256
        b = np.eye(8, dtype=int)
        h,d = bound.factors(a,b,3)
        low,gap = wire.relaxed(h,d,bound.witness(h))
        exact = -sum(math.log2(1/(i+4)+2**-16) for i in range(8))
        self.assertLessEqual(low / 1e6,exact)
        self.assertLess(exact - low / 1e6, .002)
        self.assertGreaterEqual(gap,0)

    def test_large_denominators(self):
        for w in (2,8,17):
            n = (1599+w)//w
            a = np.full((n,8),32)
            b = np.zeros_like(a)
            b[:,0] = (np.arange(n)+4)*max(8,2**(w-2))//8
            h,d = bound.factors(a,b,w)
            low,gap = wire.relaxed(h,d,np.full((8,8),bound.Q//8))
            exact = -n*math.log2(.125+2**-16)
            self.assertLessEqual(low/1e6,exact)
            self.assertLess(exact - low/1e6,.001)
            self.assertLess(gap,8*n)

    def test_group_and_mixture_inequalities(self):
        rng = np.random.default_rng(7487)
        delta = 2**-16
        for k in range(1,18):
            p = rng.uniform(size=(500,k))
            self.assertTrue(np.all((p+delta).prod(1) <=
                                   (p.prod(1)+delta)*(1+delta)**(k-1)+1e-15))
        grid = np.geomspace(delta,1,65536)
        self.assertTrue(np.all(grid+delta <= (1+delta)*grid**(15/16)))
        self.assertLess(1600*math.log2(1+delta),.037)
        self.assertEqual(wire.wire_floor(0),0)
        self.assertEqual(wire.wire_floor(1037000),899500)

    def test_unbalanced_witness(self):
        a = np.full((2,8),32)
        b = np.ones_like(a)
        h,d = bound.factors(a,b,3)
        with self.assertRaises(ValueError):
            wire.relaxed(h,d,np.ones((8,8),int))
