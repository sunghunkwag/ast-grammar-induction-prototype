"""Synthetic capacity checks with no observations or stored receipts."""
from fractions import Fraction
import unittest

import numpy as np

from ridge import capacity

S = capacity.S


def uniform():
    return np.full((1600,16,17),32768,dtype=np.int32)


def archive(y,q):
    grid,free = capacity.measure(y,q)
    return dict(grid=np.stack([grid]*9),free=np.stack([free]*9))


class Capacity(unittest.TestCase):
    def test_direct_enumeration(self):
        rng = np.random.default_rng(791)
        y = rng.integers(2,size=1600)
        q = rng.choice([512,12345,24576,32768,50000,65024],size=(1600,16,17))
        for i,w in enumerate(range(2,18)):
            q[:w,i] = 32768
        x = archive(y,q)
        floors = capacity.floors(x["grid"],x["free"])
        self.assertEqual(floors.shape,(9,16,3))
        self.assertTrue((floors==floors[:1]).all())
        for i,w in enumerate(range(2,18)):
            paid = np.where(y[:,None],q[:,i],65536-q[:,i])
            costs = 16-np.log2(paid)
            fixed = split = 0.
            for j in range(w):
                slot = sum(range(2,w))+j
                full = costs[j::w].sum(axis=0)
                fixed += full.min()
                for k,(a,b) in enumerate(((0,200),(200,800),(800,1600))):
                    begin = a+(j-a)%w
                    position = costs[begin:b:w].sum(axis=0)
                    np.testing.assert_allclose(x["grid"][0,slot,k]/S,position,
                                               atol=1e-8,rtol=0)
                    split += position.min()
            free = costs.min(axis=1).sum()
            np.testing.assert_allclose(floors[0,i]/S,[fixed,split,free],atol=1e-8,rtol=0)

    def test_strictly_changing_best_action_and_last_tick(self):
        y = np.ones(1600,dtype=int)
        q = uniform()
        # Width 17. Only the final tick's position benefits. Its best
        # action changes at a registered boundary and again within a window.
        j = 1599%17
        q[j+17,-1,0] = 49152
        q[1599-17,-1,1] = 49152
        q[1599,-1,2] = 49152
        x = archive(y,q)
        prices = capacity.floors(x["grid"],x["free"])
        delta = S-capacity.low(65536,49152)
        np.testing.assert_array_equal(prices[0,15],1600*S-delta*np.arange(1,4))
        np.testing.assert_array_equal(prices[0,:15],np.full((15,3),1600*S))

    def test_base_boundary_fallback_and_omissions(self):
        x = archive(np.zeros(1600),uniform())
        a = dict(costs=np.full((16,9,2,242,3),1700.))
        query = a["costs"][:,:,1,:,2]
        query[:,:,233:] = 1.
        query[:,1:,232] = 1500.
        query[0,0,232] = 1599.
        ideal,rows = capacity.limits(x,a)
        self.assertEqual(ideal.shape,(9,3))
        self.assertTrue((ideal==1600*S).all())
        self.assertEqual(len(rows),10)
        denominator = 16*(1700+5504+Fraction(51200,65536))
        wire = 1600*Fraction(219,220)-Fraction(38,1000)
        for k in range(3):
            self.assertEqual(rows[0][k][0],100*1500/(9*denominator))
            self.assertEqual(rows[0][k][1],100*(15*(1700-wire)+(1599-wire))/(9*denominator))
            self.assertEqual(rows[1][k],[0,0])
            self.assertEqual(rows[-1][k][0],100*1500/(8*denominator))

    def test_invalid_queries(self):
        y,q = np.zeros(1600),uniform()
        for code in (511,65025):
            q[1599,0,0] = code
            with self.assertRaises(ValueError):
                capacity.measure(y,q)
        q[1599,0,0] = 32768
        q[16,15,16] = 32769
        with self.assertRaises(ValueError):
            capacity.measure(y,q)
        for bad in (y[:-1],y+2):
            with self.assertRaises(ValueError):
                capacity.measure(bad,uniform())
        for bad in (q[:,:-1],q.astype(float)):
            with self.assertRaises(ValueError):
                capacity.measure(y,bad)

    def test_corrupt_envelopes(self):
        x = archive(np.zeros(1600),uniform())
        grid,free = x["grid"],x["free"]
        for a,b in ((grid[:8],free),(grid,free.astype(float)),(grid,-free),
                    (grid,free+1),(grid*8,free)):
            with self.assertRaises(ValueError):
                capacity.floors(a,b)
        grid[8,151,0,0] = S-1
        with self.assertRaises(ValueError):
            capacity.floors(grid,free)
