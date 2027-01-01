from itertools import product
from math import log2
import unittest

import numpy as np

from roles.tables import block_costs,fit,optimal,private,totals


def units(q,bit):
    return int((16-log2(q if bit else 65536-q))*(1<<49))


class RankedTables(unittest.TestCase):
    def test_groups_and_causal_updates(self):
        rng = np.random.default_rng(829)
        y = rng.integers(2,size=1600)
        q = rng.integers(1,65536,size=(1600,64),dtype=np.uint16)
        cells = np.array([3,0,2,3,3,4,0,2,4,2,3,1,1])
        costs = block_costs(y,q)
        self.assertEqual((costs.dtype,costs.shape),(np.uint64,(13,64)))
        chosen = private(costs,cells)
        self.assertEqual(chosen.dtype,np.uint8)
        accrued = [[0]*64 for _ in range(16)]
        for b,cell in enumerate(cells):
            row = accrued[cell]
            self.assertEqual(chosen[b],row.index(min(row)))
            for m in range(64):
                value = sum(units(int(q[t,m]),y[t]) for t in range(128*b,min(len(y),128*(b+1))))
                self.assertEqual(int(costs[b,m]),value)
                row[m] += value
        pooled = totals(costs,cells)
        self.assertEqual(pooled.dtype,np.uint64)
        np.testing.assert_array_equal(pooled,accrued)
        y[3*128:] ^= 1
        changed = private(block_costs(y,q),cells)
        np.testing.assert_array_equal(changed[:4],chosen[:4])

    def test_exhaustive_repeated_cell(self):
        rng = np.random.default_rng(72)
        y = rng.integers(2,size=293)
        cells = np.array([7,1,7])
        delayed = rng.integers(1,65536,size=len(y),dtype=np.uint16)
        # Only three distinct masks, with 61 duplicates of mask zero.
        q = rng.integers(1,65536,size=(len(y),64),dtype=np.uint16)
        q[:,3:] = q[:,:1]
        codes,actions = optimal(y,q,cells,delayed)
        self.assertEqual((codes.shape,codes.dtype),((len(y),6),np.int64))
        self.assertEqual((actions.shape,actions.dtype),((6,3),np.uint8))
        for k in range(6):
            def replay(masks):
                result = [int(q[t,masks[t//128]]) for t in range(len(y))]
                if k%2:
                    result = [(v+int(d)+1)//2 for v,d in zip(result,delayed,strict=True)]
                return sum(units(v,b) for v,b in zip(result,y,strict=True)),masks,result
            choices = (m for m in product(range(3),repeat=3)
                       if k>=4 or (m[0]==m[2] and (k>=2 or m[0]==m[1])))
            _,best,path = min(map(replay,choices))
            np.testing.assert_array_equal(actions[k],best)
            np.testing.assert_array_equal(codes[:,k],path)

    def test_widen_before_adding(self):
        loss = np.zeros((9,8,4,16,64),dtype=np.uint64)
        # Mask 0 would win by wrapping to zero in uint64.
        loss[:,:,:,1] = 1<<62
        loss[:,:,:,1,0] = 1<<61
        loss[:,:,:,1,4] = (1<<61)-1
        table,constant = fit(loss,0,1)
        self.assertEqual(table.dtype,np.uint8)
        self.assertEqual(constant,4)
        np.testing.assert_array_equal(table[[0,1,2,4,5],1],4)
        self.assertFalse(table[[0,1,2,4,5],0].any())

    def test_exclusion_and_permutation(self):
        rng = np.random.default_rng(23)
        loss = rng.integers(1,100000,size=(9,8,4,16,64),dtype=np.uint64)
        w = 3
        for seed in range(1,17):
            result,constant = fit(loss,w,seed)
            panel = sum(loss[j,(seed-1)%8] for j in range(9) if j!=w)
            masks = panel.argmin(axis=2)
            order = np.random.Generator(np.random.PCG64(seed)).permutation(16)
            np.testing.assert_array_equal(result[[0,1,2,5]],masks[[1,2,0,3]])
            np.testing.assert_array_equal(result[3],masks[0,order])
            np.testing.assert_array_equal(result[4],loss[w,:,0].sum(axis=0).argmin(axis=1))
            self.assertEqual(constant,panel[0].sum(axis=0).argmin())
        changed = loss.copy()
        changed[w] = 0
        other,new_constant = fit(changed,w,16)
        np.testing.assert_array_equal(other[[0,1,2,3,5]],result[[0,1,2,3,5]])
        self.assertFalse(other[4].any())
        self.assertEqual(constant,new_constant)

    def test_extreme_wire_and_first_ties(self):
        y = np.zeros(1600,dtype=int)
        q = np.full((1600,64),65535,dtype=np.uint16)
        cells = np.full(13,15)
        costs = block_costs(y,q)
        self.assertEqual(int(totals(costs,cells)[15,0]),1600*16*(1<<49))
        self.assertFalse(private(costs,cells).any())
        codes,actions = optimal(y,q,cells,np.full(len(y),65534,dtype=np.uint16))
        self.assertFalse(actions.any())
        self.assertTrue((codes==65535).all())
        single,choices = optimal(y[:1],q[:1],[0],[65532])
        np.testing.assert_array_equal(single[0],[65535,65534]*3)
        self.assertFalse(choices.any())

    def test_invalid(self):
        q = np.ones((1,64),dtype=int)
        for y,bank in (([0],q-1),([0],q*65536),([2],q),([1],q[:,:5])):
            with self.assertRaises(ValueError):
                block_costs(y,bank)
        for cells in ([-1],[16],[1,2]):
            with self.assertRaises(ValueError):
                totals(block_costs([0],q),cells)
        with self.assertRaises(ValueError):
            private(np.full((1,64),2**61,dtype=np.uint64),[0])
        with self.assertRaises(ValueError):
            optimal([0],q,[0],[0])
        with self.assertRaises(ValueError):
            fit(np.zeros((9,8,4,16,64),dtype=np.uint64),4,17)
