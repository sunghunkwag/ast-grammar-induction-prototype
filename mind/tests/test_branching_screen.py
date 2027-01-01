import unittest

import numpy as np

from branching import screen as s
from branching.trees import fixed_program,layout
from judge.branching import costs,forecast


class Programs(unittest.TestCase):
    def test_wide_sums(self):
        a = np.full((64,16),2**63+1,dtype=np.uint64)
        pooled = s.pooled(a)
        self.assertEqual(pooled[0],64*(2**63+1))
        self.assertIsInstance(pooled[0],int)

    def test_encoding_and_permutation(self):
        tree = (3,(1,(),()),(15,(),(2,(),())))
        a = s.encode(tree)
        self.assertEqual(a[:7].tolist(),[3,1,15,0,0,0,2])
        rev = s.permute(tree,np.arange(16,0,-1))
        self.assertEqual(s.encode(rev)[:7].tolist(),[14,16,2,0,0,0,15])
        with self.assertRaises(ValueError):
            s.encode((1,(1,(),()),()))

    def test_wire_trajectory_digest_independent_of_suffix(self):
        rng = np.random.default_rng(21)
        y = rng.integers(2,size=1600)
        grid = layout()
        sol = grid.solve(costs(y,grid))
        records = [[(y,sol)]*2]
        prepared = (records,[sol["exact"][0]],[[sol]*8],None)
        bank = s.fit(prepared,0,2)
        q,extras = s.probe(prepared,bank,0,0,2,y,None)
        self.assertEqual(q.shape,(1600,15))
        self.assertEqual(extras["programs"].shape,(15,15))
        z = y.copy()
        z[843:] ^= 1
        for i,prog in enumerate(bank):
            v,_ = forecast(z,prog)
            np.testing.assert_array_equal(q[:844,i],v[:844])
        np.testing.assert_equal(q[:,5],q[:,13])
        np.testing.assert_equal(q[:,7],q[:,14])

    def test_shared_program_independent_of_recipient(self):
        def solved(lag):
            return {k:(fixed_program([lag]),0) for k in ("exact","greedy","fixed")}
        foreign = [[solved(lag) for lag in range(1,9)]]
        first = ([[(None,solved(3)),(None,solved(1))]],[()],foreign,None)
        changed = ([[(None,solved(7)),(None,solved(6))]],[()],foreign,None)
        self.assertEqual(s.fit(first,0,9)[8:],s.fit(changed,0,9)[8:])
        self.assertEqual(s.fit(first,0,1)[8:11],s.fit(first,0,9)[8:11])
        self.assertNotEqual(s.fit(first,0,1)[5:8],s.fit(changed,0,1)[5:8])
