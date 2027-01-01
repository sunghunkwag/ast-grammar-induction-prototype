import unittest

import numpy as np

from causes import policies
from interleave import mix
from judge.cycle import LOSS


def literal_schedule(row,bits):
    for i,cell in enumerate(row):
        if cell!=3 and bits[3*i+cell]:
            return i+1
    return 0


def literal_fit(bins,prices):
    # Reconsult the partially learned rule to find the continuation each time.
    examples = list(zip(bins.reshape(-1,4).tolist(),prices.reshape(-1,5).tolist(),strict=True))
    bits = [0]*12
    for i in reversed(range(4)):
        for cell in range(3):
            difference = sum(row[i+1]-row[literal_schedule(b,bits)] for b,row in examples if b[i]==cell)
            bits[3*i+cell] = int(difference<0)
    return bits


def literal_search(y,q,bins):
    best = None
    decision_set,predictions = set(),set()
    rows = bins.tolist()
    # Deliberately evaluate every mask, even when the same decision recurs.
    for m in range(1<<12):
        bits = [int(c) for c in format(m,"012b")[::-1]]
        decisions = tuple(literal_schedule(row,bits) for row in rows)
        path = mix.mixture(y,np.column_stack([q[:,w,j] for w,j in enumerate(decisions)]))
        decision_set.add(decisions)
        predictions.add(tuple(path))
        cost = sum(int(LOSS[v if b else 65536-v]*2**49) for b,v in zip(y,path,strict=True))
        if best is None or (cost,m)<best[:2]:
            best = cost,m,path
    return best[2],[best[1],len(decision_set),len(predictions)]


class Policies(unittest.TestCase):
    def test_widest_price_at_full_horizon(self):
        y = np.arange(1600)%2
        x = np.where(y,1,65535).astype(np.uint16)
        q = np.broadcast_to(x[:,None,None],(len(y),32,5))
        values = policies.prices(y,q)
        self.assertEqual(values.dtype,np.uint64)
        self.assertTrue(np.all(values==1600*16*(1<<49)))
        self.assertGreater(int(values[0,0]),2**63)
        rng = np.random.default_rng(341)
        q = rng.integers(1,65536,(1600,32,5),dtype=np.int32)
        values = policies.prices(y,q)
        for w,k in ((1,3),(15,1),(22,2),(31,4)):
            answer = sum(int(LOSS[v if b else 65536-v]*2**49) for b,v in zip(y,q[:,w,k],strict=True))
            self.assertEqual(int(values[w,k]),answer)

    def test_fit_wider_than_uint64_and_strict_tie(self):
        bins = np.full((2,32,4),3,dtype=np.uint8)
        bins[:,:,0] = 2
        costs = np.full((2,32,5),2**59,dtype=np.uint64)
        self.assertEqual(policies.fit(bins,costs).tolist(),[0]*12)
        # Aggregate loss of never is precisely 2^65. A wrapped sum would
        # miss the one-unit advantage of splitting after eight groups.
        costs[0,0,1] -= 1
        rule = policies.fit(bins,costs)
        self.assertEqual(rule.dtype,np.uint8)
        self.assertEqual(rule.tolist(),[0,0,1]+[0]*9)

    def test_earliest_stop_and_failure_to_improve_continuation(self):
        bins = np.zeros((1,32,4),dtype=np.int8)
        costs = np.tile(np.array([50,30,20,20,25],dtype=np.uint64),(1,32,1))
        bits = policies.fit(bins,costs)
        self.assertEqual(bits.tolist(),[0]*6+[1,0,0,1,0,0])
        np.testing.assert_array_equal(policies.picks(bins[0],bits),3)
        bins[:,10:,1:] = 3
        np.testing.assert_array_equal(policies.picks(bins[0],bits)[10:],0)
        np.testing.assert_array_equal(policies.picks(bins[0],np.ones(12,dtype=bool)),1)

    def test_backward_induction_against_recomputed_continuations(self):
        rng = np.random.default_rng(5653)
        bins = rng.integers(0,3,size=(8,32,4),dtype=np.int8)
        bins[:,14:,3] = 3
        costs = rng.integers(1,2**62,size=(8,32,5),dtype=np.uint64)
        rule = policies.fit(bins,costs)
        np.testing.assert_array_equal(rule,literal_fit(bins,costs))
        for b in bins:
            np.testing.assert_array_equal(policies.picks(b,rule),[literal_schedule(r,rule) for r in b])

    def test_all_masks_by_independent_enumeration(self):
        rng = np.random.default_rng(1941)
        bins = rng.integers(0,3,size=(32,4),dtype=np.int8)
        bins[20:,2:] = 3
        q = rng.integers(1,65536,size=(6,32,5),dtype=np.int32)
        y = np.array([1,0,1,1,0,1])
        path,record = policies.search(y,q,bins)
        literal,counts = literal_search(y,q,bins)
        np.testing.assert_array_equal(record,counts)
        self.assertEqual(record.dtype,np.int64)
        np.testing.assert_array_equal(path,literal)

    def test_distinct_decisions_same_trajectory_and_ties(self):
        y = np.array([1,0,1])
        q = np.full((3,32,5),32768,dtype=np.int32)
        b = np.zeros((32,4),dtype=int)
        np.testing.assert_array_equal(policies.search(y,q,b)[1],[0,5,1])
        q[:,:,1:3] = [45000,45000]
        # Birth at the first or second stage gives identical, cheaper paths.
        np.testing.assert_array_equal(policies.search(y,q,b)[1],[1,5,2])
        b[:] = 3
        np.testing.assert_array_equal(policies.search(y,q,b)[1],[0,1,1])

    def test_earlier_actions_ignore_later_cells(self):
        rng = np.random.default_rng(93)
        y = rng.integers(2,size=78)
        q = rng.integers(1,65536,size=(78,32,5),dtype=np.int32)
        b = rng.integers(0,3,size=(32,4))
        for j,stage in enumerate([8,16,32,64],1):
            for w,s in enumerate(range(2,34)):
                if stage*s>=len(q):
                    b[w,j-1] = 3
                q[:stage*s,w,j] = q[:stage*s,w,0]
        rule = rng.integers(2,size=12)
        def forward(cells):
            ids = policies.picks(cells,rule)
            return mix.mixture(y,q[:,np.arange(32),ids])
        path = forward(b)
        for t in [15,16,31,32,63,64]:
            changed = b.copy()
            changed[np.arange(2,34)[:,None]*np.array([8,16,32,64])>t] = 3
            np.testing.assert_array_equal(forward(changed)[:t+1],path[:t+1])

    def test_reject_invalid_inputs(self):
        b = np.zeros((32,4),dtype=np.int8)
        y = np.array([1,0])
        q = np.ones((2,32,5),dtype=np.uint16)
        for bad in (b-1,b+4,b[:31],b.astype(float)):
            with self.assertRaises(ValueError):
                policies.search(y,q,bad)
        for bad in (q[:1],q*0,q[:,:31],q.astype(float)):
            with self.assertRaises(ValueError):
                policies.prices(y,bad)
        with self.assertRaises(ValueError):
            policies.search(y,q[:,:,:4],b)
        with self.assertRaises(ValueError):
            policies.fit(b[None],np.ones((1,32,5)))
        with self.assertRaises(ValueError):
            policies.picks(b,[2]*12)
