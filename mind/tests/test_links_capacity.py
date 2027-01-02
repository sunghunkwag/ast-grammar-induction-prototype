"""Analytic optima, exact tangent corrections and tail coverage on synthetic ledgers."""
from math import log2
import unittest

import numpy as np

from links import capacity as c


class Capacity(unittest.TestCase):
    def sandwich(self, bounds, feasible, target, tolerance=5):
        exact = c.MICRO*target
        self.assertLessEqual(bounds[1,0],exact)
        self.assertLessEqual(exact,feasible)
        self.assertLessEqual(feasible-bounds[1,0],tolerance)

    def test_identical_proposals_and_wire(self):
        # Across all five channels the probability is 1/4 and then 1/2.
        match = np.array([[1,2,3,4,5],[6,7,8,9,10]])
        total = match*np.array([[4],[2]])
        bounds,feasible,points = c.solve(match,total,np.array([3,3]))
        self.sandwich(bounds,feasible,3)
        np.testing.assert_array_equal(bounds[0],bounds[1])
        self.assertEqual(points.shape,(2,16,5))
        self.assertTrue((points>0).all())
        self.assertTrue((points.sum(axis=-1)==c.Q).all())
        delta = 1/65536
        shifted = -log2((.25+delta)*(.5+delta))
        floor = ((shifted-.037)*15/16-.038)*1e6
        self.assertLessEqual(bounds[1,1],floor)
        self.assertLess(floor-bounds[1,1],2)
        self.assertEqual(c.wire(0),0)

    def test_winner_depends_on_context(self):
        # With the same context the optimal product is (.5)**2 by AM-GM.
        # Splitting the cell permits a different winner on the second row.
        match = np.array([[3,1,0,0,0],[1,3,0,0,0]])
        total = np.full_like(match,4)
        shared,high,_ = c.solve(match,total,np.array([0,0]))
        separate,other,_ = c.solve(match,total,np.array([0,15]))
        self.sandwich(shared,high,2)
        self.sandwich(separate,other,2*log2(4/3))
        np.testing.assert_array_equal(shared[0],separate[0])
        self.assertAlmostEqual(shared[0,0],2e6*log2(4/3),delta=1)
        self.assertGreater(shared[1,1],separate[1,1])

    def test_dominant_non_bit_proposal(self):
        match = np.array([[1,0,0,0,7],[1,1,2,0,7]])
        total = np.full_like(match,8)
        bounds,high,points = c.solve(match,total,np.array([2,2]))
        self.sandwich(bounds,high,2*log2(8/7))
        self.assertEqual(points[0,2].argmax(),4)
        self.assertLessEqual(bounds[1,1],bounds[1,0])

    def test_exact_nonstationary_tangent(self):
        p = [c.Q//t for t in (2,4,8,16,16)]
        # Mean coefficient 3/2, maximum gradient 8/3, gap 5/3 nats.
        scale = 10**35
        nums,gap = c.tangent([[scale,4*scale,0,0,0]],p)
        self.assertEqual(nums,[3*scale*c.Q//2])
        self.assertEqual(gap,(5*c.SCALE+2)//3)
        self.assertEqual(c.tangent([],p),([],0))
        self.assertEqual(c.bracket(1,8,gap)[0],int((3-5*log2(np.e)/3)*1e6))
        with self.assertRaises(ValueError):
            c.tangent([[1]*5],[c.Q,0,0,0,0])

    def test_partial_tail_is_priced(self):
        groups = []
        expected = []
        for w in range(2,18):
            complete,tail = divmod(1600,w)
            n = complete+bool(tail)
            events = np.zeros(n,dtype=np.int64)
            match = np.ones((n,5),dtype=np.int64)
            total = 2*match
            if tail:
                events[-1] = -1
                total[-1] = 4
            groups.append((events,match,total,np.zeros_like(events),np.zeros_like(events)))
            expected.append(complete+2*bool(tail))
        bounds,upper,hashes = c.floors(groups)
        self.assertEqual(hashes.shape,(16,))
        for row,hi,loss in zip(bounds,upper,expected,strict=True):
            self.sandwich(row,hi,loss)
        groups[1][0][-1] = 0
        with self.assertRaises(ValueError):
            c.floors(groups)

    def test_invalid_ledgers(self):
        match = np.ones((1,5),dtype=np.int64)
        for a,b,ctx in ((match,match,[16]),(match,match*0,[0]),
                        (match*2,match,[0]),(match*0,match,[0]),(match*1.,match,[0])):
            with self.assertRaises(ValueError):
                c.solve(a,b,np.array(ctx))
