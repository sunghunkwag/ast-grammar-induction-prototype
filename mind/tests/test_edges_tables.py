"""Synthetic checks for pooled online edge decisions and retrospective pricing."""
from itertools import product
from math import log2
import unittest

import numpy as np

from edges.tables import fit, optimal, private, totals


def price(y,code):
    code = int(code)
    return int((16-log2(code if y else 65536-code))*(1<<49))


def sample(n=31,states=48):
    rng = np.random.default_rng(49021)
    y = rng.integers(0,2,n,dtype=np.uint8)
    cells = rng.integers(0,states,(n,32),dtype=np.uint8)
    codes = rng.integers(1,65536,(n,32,7),dtype=np.uint16)
    return y,cells,codes[:,:,:5],codes[:,:,5],codes[:,:,6]


class EdgeTableChecks(unittest.TestCase):
    def test_literal_training_and_earlier_only(self):
        y,c,q,_,_ = sample(109)
        chosen = private(y,c,q)
        expected = [[0]*5 for _ in range(48)]
        for t,bit in enumerate(y):
            for w,key in enumerate(c[t]):
                row = expected[key]
                self.assertEqual(chosen[t,w],row.index(min(row)))
            for w,key in enumerate(c[t]):
                for a,code in enumerate(q[t,w]):
                    expected[key][a] += price(bit,code)
        found = totals(y,c,q)
        self.assertEqual(found.dtype,object)
        self.assertTrue(all(type(x) is int for x in found.flat))
        np.testing.assert_array_equal(found,expected)
        pieces = [totals(y[k:k+17],c[k:k+17],q[k:k+17]) for k in range(0,len(y),17)]
        np.testing.assert_array_equal(fit(pieces),[x.index(min(x)) for x in expected])
        changed = y.copy()
        changed[52:] ^= 1
        np.testing.assert_array_equal(private(changed,c,q)[:53],chosen[:53])

    def test_simultaneous_choices_first_ties_and_empty_cells(self):
        y = np.array([1,0,1])
        c = np.zeros((3,32),dtype=int)
        q = np.broadcast_to([16384,32768,49152,49152,32768],(3,32,5))
        np.testing.assert_array_equal(private(y,c,q),np.repeat([[0],[2],[1]],32,axis=1))
        rule = fit([totals(y[:1],c[:1],q[:1])])
        self.assertEqual(rule[0],2)
        self.assertFalse(rule[1:].any())

    def test_accumulate_beyond_uint64_and_preserve_one_unit_gap(self):
        y = np.zeros(1600,dtype=np.uint8)
        c = np.full((1600,32),47,dtype=np.int64)
        q = np.full((1600,32,5),65535,dtype=np.uint16)
        costs = totals(y,c,q)
        self.assertEqual(costs[47,0],1600*32*16*(1<<49))
        self.assertGreater(costs[47,0],2**64)
        rows = np.stack([costs]*64)
        rows[-1,47,4] -= 1
        self.assertEqual(fit(rows)[47],4)
        q[:,0,1] = 65534
        choices = private(y,c,q)
        self.assertFalse(choices[0].any())
        self.assertTrue(np.all(choices[1:]==1))
        _,grid,_ = optimal(y,c,q,q[:,:,0],q[:,:,0])
        self.assertEqual(int(grid[0,0]),1600*16*(1<<49))

    def test_exhaustive_small_table_every_width(self):
        y,c,q,m,p = sample(13,3)
        winners,grid,indices = optimal(y,c,q,m,p)
        self.assertEqual((grid.shape,grid.dtype),((32,8),np.uint64))
        options = np.concatenate((q,m[:,:,None],p[:,:,None]),axis=2)
        expected = []
        for w in range(32):
            def evaluate(rule):
                path = [int(options[t,w,rule[key]]) for t,key in enumerate(c[:,w])]
                return sum(price(b,v) for b,v in zip(y,path,strict=True)),rule,path
            paths = [evaluate((j,)*3) for j in range(7)]
            paths.append(min(evaluate(rule) for rule in product(range(5),repeat=3)))
            expected.append(paths)
            np.testing.assert_array_equal(grid[w],[v[0] for v in paths])
        for col,allowed in enumerate((range(7),[7])):
            cost,w,j = min((expected[w][j][0],w,j) for w in range(32) for j in allowed)
            self.assertEqual(int(grid[w,j]),cost)
            np.testing.assert_array_equal(indices[col],[w,j])
            np.testing.assert_array_equal(winners[:,col],expected[w][j][2])

    def test_tied_width_precedes_action_and_first_cell_tie(self):
        y = np.ones(2,dtype=int)
        c = np.zeros((2,32),dtype=int)
        q = np.full((2,32,5),16384)
        q[:,1,0] = [49152,32768]
        q[:,1,1] = [32768,49152]
        m = np.full((2,32),16384)
        m[:,0] = [32768,49152]
        winners,_,indices = optimal(y,c,q,m,m)
        np.testing.assert_array_equal(indices,[[0,5],[1,7]])
        np.testing.assert_array_equal(winners,[[32768,49152],[49152,32768]])

    def test_invalid_arrays(self):
        y,c,q,m,p = sample()
        for args in ((y+2,c,q),(y,c+48,q),(y,c.astype(float),q),(y,c,q[:,:,:4]),
                     (y,c,q.astype(float)),(y,c,q*0),(y,c,q.astype(int)+65536),
                     (y[:0],c[:0],q[:0]),(y,c[:,:31],q)):
            with self.assertRaises(ValueError):
                totals(*args)
        for a,b in ((m*0,p),(m,p.astype(int)+65536),(m[:,0],p)):
            with self.assertRaises(ValueError):
                optimal(y,c,q,a,b)
        for rows in (np.empty((0,48,5)),np.zeros((1,48,5)),
                     np.full((2,48,5),-1),np.zeros((2,48,6),dtype=int)):
            with self.assertRaises(ValueError):
                fit(rows)


if __name__=="__main__":
    unittest.main()
