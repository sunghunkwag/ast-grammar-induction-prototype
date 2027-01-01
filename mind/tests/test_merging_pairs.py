"""Synthetic unrestricted pair acceptance and first-half persistence checks."""
from itertools import product
import unittest

import numpy as np

from judge import merging
from merging import pairs
from pooling.tables import _PRICES,_UNIT


def units(y,q):
    return sum(map(int,_PRICES[np.where(y,q,65536-q)]))


class PairReplay(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.y = np.random.default_rng(715).integers(2,size=531)
        cls.bank = merging.bank(cls.y)
        cls.x = pairs.reconstruct(cls.y,cls.bank)

    def test_brute_force_two_blocks(self):
        # Width two has at most four pairs in either block. Independently
        # enumerate the Cartesian product of all their acceptances.
        base,merged = self.bank["codes"][:,0,3:5].T
        positions = []
        for block in self.bank["_blocks"]:
            if block.width==2:
                for u,v in block.pairs:
                    positions.append(np.flatnonzero((block.contexts==u)|(block.contexts==v))+block.start)
        self.assertLessEqual(len(positions),8)
        self.assertGreater(len(positions),4)
        best = None
        for policy in product((False,True),repeat=len(positions)):
            q = base.copy()
            for accept,t in zip(policy,positions,strict=True):
                if accept:
                    q[t] = merged[t]
            loss = units(self.y,q)
            if best is None or loss<best:
                best = loss
                winner = q
        np.testing.assert_array_equal(self.x["totals"][0],[units(self.y,base),best])
        np.testing.assert_array_equal(self.x["optimal"][:,0],winner)
        self.assertTrue(np.all(self.x["totals"][:,1]<=self.x["totals"][:,0]))

    def test_independent_first_half(self):
        second = np.zeros(len(self.y),dtype=bool)
        second[384:512] = True
        second[521:] = True
        np.testing.assert_array_equal(self.x["second"],second)
        q = self.bank["codes"][:,:,3].copy()
        counts = np.zeros((32,8),dtype=np.int64)
        early,late = [0]*32,[0]*32
        for block in self.bank["_blocks"]:
            j = block.width-2
            separate,combined = self.bank["codes"][:,j,3:5].T
            def saving(t):
                return units(self.y[t],separate[t])-units(self.y[t],combined[t])
            for ids in block.pairs:
                tick = block.start+np.flatnonzero(np.isin(block.contexts,ids))
                left,right = tick[~second[tick]],tick[second[tick]]
                counts[j,0] += 1
                counts[j,1] += bool(len(tick))
                counts[j,2] += saving(tick)>0
                gain = saving(left)
                if gain>0:
                    counts[j,3] += 1
                    early[j] += gain
                    if len(right):
                        q[right,j] = combined[right]
                        delta = saving(right)
                        late[j] += delta
                        counts[j,4] += 1
                        counts[j,5 if delta>0 else 6 if delta<0 else 7] += 1
        np.testing.assert_array_equal(self.x["fresh"],q)
        np.testing.assert_array_equal(self.x["counts"],counts)
        np.testing.assert_array_equal(counts[:,5:].sum(axis=1),counts[:,4])
        np.testing.assert_array_equal(self.x["first"],[v/_UNIT for v in early])
        np.testing.assert_array_equal(self.x["late"],[v/_UNIT for v in late])
        self.assertEqual(self.x["totals"].dtype,np.uint64)
        self.assertEqual(self.x["fresh"].dtype,np.int32)
        self.assertEqual(self.x["optimal"].dtype,np.int32)

    def test_causal_fresh_changed_suffix(self):
        # The horizon stays fixed, including the final short block.
        for t in (383,384,521):
            y = self.y.copy()
            y[t:] ^= 1
            x = pairs.reconstruct(y,merging.bank(y))
            np.testing.assert_array_equal(x["fresh"][:t+1],self.x["fresh"][:t+1])
            self.assertTrue(np.any(x["fresh"][t+1:]!=self.x["fresh"][t+1:]))

    def test_strict_ties_and_short_fragments(self):
        optimal = [1,1,1,1]
        fresh = optimal.copy()
        merged = [2,2,2,2]
        pairs._block_gain([0,2],[1,0,-1,0],2,merged,optimal,fresh)
        pairs._block_gain([1,3],[0,0,0,1],2,merged,optimal,fresh)
        self.assertEqual(optimal,[1,2,1,2])
        self.assertEqual(fresh,[1,1,2,1])
        for n in (1,256,257):
            y = np.zeros(n,dtype=np.int32)
            bank = merging.bank(y)
            x = pairs.reconstruct(y,bank)
            np.testing.assert_array_equal(x["fresh"],bank["codes"][:,:,3])
            self.assertEqual(x["second"].sum(),int(n==257))
            self.assertFalse(x["counts"][:,3:].any())

    def test_reject_corruption(self):
        a = self.bank
        for key in ("codes","cells","stats","work","gains"):
            altered = a[key].copy()
            altered.flat[-1] += 1
            with self.assertRaises(ValueError):
                pairs.reconstruct(self.y,{**a,key:altered})
        block = a["_blocks"][0]
        changed = block._replace(cells=block.cells^1)
        with self.assertRaises(ValueError):
            pairs.reconstruct(self.y,{**a,"_blocks":[changed,*a["_blocks"][1:]]})
