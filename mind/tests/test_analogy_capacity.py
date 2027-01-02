"""Analytic bounds for synthetic proposal classes and fixed cell factors."""
from math import log2
import unittest

import numpy as np

from analogy import capacity


MICRO = 10**6
DELTA = 1/65536


def ledger(*rows):
    """Rows give the realized class, then tuples of class, cell, match, total."""
    n = len(rows)
    events = np.empty(n,dtype=np.int64)
    cells = np.zeros((n,128),dtype=np.int64)
    match = np.zeros_like(cells)
    total = np.zeros_like(cells)
    ids = np.full_like(cells,-1)
    end = np.arange(1,n+1,dtype=np.int64)*8
    for i,(event,*entries) in enumerate(rows):
        events[i] = event
        for j,entry in enumerate(entries):
            ids[i,j],cells[i,j],match[i,j],total[i,j] = entry
    if rows[-1][0]==-1:
        end[-1] -= 3
    return events,cells,match,total,end,ids


def wire(loss):
    return max(0,((loss-.037)*15/16-.038)*MICRO)


class AnalogyCapacity(unittest.TestCase):
    def solve(self,*rows):
        floors,gaps,weights = capacity.solve(ledger(*rows))
        self.assertEqual(floors.shape,(3,2))
        self.assertEqual(floors.dtype,np.int64)
        self.assertEqual(gaps.shape,(2,))
        self.assertEqual(gaps.dtype,np.int64)
        self.assertEqual(weights.shape,(2,162))
        self.assertIn(weights.dtype.kind,"iu")
        self.assertTrue(((weights>=128)&(weights<=32768)).all())
        self.assertTrue((floors>=0).all() and (gaps>=0).all())
        self.assertTrue((floors[0]<=floors[2]).all())
        return floors,gaps

    def close_floor(self,actual,target,allowance=4):
        self.assertLessEqual(int(actual),target+1e-6)
        self.assertLessEqual(target-int(actual),int(allowance)+1e-6)

    def test_repeated_cells_with_conflicting_optima(self):
        # Choosing opposite classes on equally weighted rows maximizes the
        # product at equal factors. Each word has half its class's mass.
        floors,gaps = self.solve((0,(0,22,2,4),(1,27,0,4)),
                                 (1,(0,22,0,4),(1,27,2,4)))
        self.close_floor(floors[0,0],2*MICRO)
        np.testing.assert_array_equal(floors[0],floors[1])
        self.close_floor(floors[2,0],4*MICRO,gaps[0]+4)
        # Each chord is minimized jointly at -log2(c) = 1 by symmetry.
        intercept = -log2(.5+DELTA)
        slope = (-log2(.5/257+DELTA)-intercept)/log2(257)
        self.close_floor(floors[2,1],wire(2*(intercept+slope)),gaps[1]+6)
        self.assertLessEqual(floors[2,1],wire(-2*log2(.25+DELTA)))

    def test_shared_cell_and_unique_boundary_optimum(self):
        # Classes 2 and 3 share the multiplier. Their combined mass can
        # only tie the residual mass even at the full allowed odds ratio.
        floors,gaps = self.solve((2,(0,0,0,512),(2,54,1,1),(3,54,0,1)))
        self.close_floor(floors[0,0],0)
        self.close_floor(floors[1,0],MICRO)
        self.close_floor(floors[2,0],2*MICRO,gaps[0]+4)
        self.assertLessEqual(floors[2,1],wire(-log2(.25+DELTA)))

    def test_constant_cells_and_negative_shifted_intercept(self):
        # Here m = T on both rows. The first shifted probability exceeds
        # one. Clipping its loss to zero before summation breaks the bound.
        floors,_ = self.solve((0,(0,22,7,7)),(2,(2,54,1,2),(3,54,0,2)))
        self.close_floor(floors[0,0],MICRO)
        self.close_floor(floors[2,0],2*MICRO)
        self.close_floor(floors[2,1],wire(-log2((1+DELTA)*(.25+DELTA))))
        np.testing.assert_allclose(floors[1],floors[2],atol=4,rtol=0)

    def test_partial_prefers_one_class_to_proposed_union(self):
        # The final prefix has conditional probability 3/4 within class 2,
        # 1/2 across proposed values and 1/4 among residual values.
        floors,gaps = self.solve((0,(0,22,1,4)),
                                 (-1,(0,0,1,4),(1,27,2,8),(2,54,6,8)))
        exact = (2-log2(.75))*MICRO
        self.close_floor(floors[0,0],exact)
        self.close_floor(floors[1,0],3*MICRO)
        self.close_floor(floors[2,0],exact,gaps[0]+4)
        self.close_floor(floors[0,1],wire(-log2((.25+DELTA)*(.75+DELTA))))
        self.close_floor(floors[1,1],wire(-log2((.25+DELTA)*(.50+DELTA))))

    def test_invalid_ledgers(self):
        for field,index,value in ((0,0,-1),(1,(0,1),109),(2,(1,0),-1),
                                  (2,(0,0),5),(2,(1,1),0),(3,(0,0),0)):
            group = ledger((0,(0,22,2,4),(1,27,0,4)),(1,(0,22,0,4),(1,27,2,4)))
            group[field][index] = value
            with self.subTest(field=field,index=index,value=value),self.assertRaises(ValueError):
                capacity.solve(group)
