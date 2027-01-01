import unittest

import numpy as np

from judge import home
from judge.renewal import estimates,signals
from renewal import screen as s


class Timing(unittest.TestCase):
    def test_history_never_uses_current_response(self):
        cells = np.array([4,4,7,4,7,1])
        responses = np.array([2.,-3.,4.,6.,-1.,2.])
        before = s.earlier(cells,responses)
        np.testing.assert_array_equal(before,[0,2,0,-1,4,0])
        plan = s.resets(cells,before,np.zeros((3,16)),5)
        np.testing.assert_array_equal(plan[6],plan[5])
        self.assertFalse(plan[7].any())

    def test_prefix_is_identical(self):
        rng = np.random.default_rng(7)
        native = rng.integers(1,65536,(1600,6))
        bank = rng.normal(size=(3,16))
        def run(y):
            p = estimates(y)
            cells,r = signals(y,p)
            mask = s.resets(cells,s.earlier(cells,r),bank,8)
            return s.forward(p,native,mask)
        y = rng.integers(2,size=1600)
        q = run(y)
        for cut in (63,64,701):
            z = y.copy()
            z[cut:] ^= 1
            np.testing.assert_array_equal(q[:cut+1],run(z)[:cut+1])
        self.assertEqual(q.shape,(1600,30))

    def test_last_reset(self):
        p = np.repeat(np.arange(6)[:,None],96,axis=1)
        mask = np.array([[0,1,0,0,1],[0,0,0,0,0]],dtype=bool)
        np.testing.assert_array_equal(s.probabilities(p,mask)[::16].T,[[0,0,2,2,2,5],[0]*6])

    def test_isolated_sources(self):
        rng = np.random.default_rng(9)
        table = rng.random((9,8,2,16))
        before = s.fit((table,None),2,3)
        after = s.fit((table,None),2,11)
        np.testing.assert_array_equal(before[0],after[0])
        table[2] = 0
        changed = s.fit((table,None),2,3)
        np.testing.assert_array_equal(before[:2],changed[:2])
        self.assertTrue(np.any(before[2]!=changed[2]))

    def test_integrated_synthetic(self):
        rng = np.random.default_rng(6)
        y = rng.integers(2,size=1600)
        p = estimates(y)
        cells,r = signals(y,p)
        rec = (y,p,cells,s.earlier(cells,r))
        native = rng.integers(1,65536,(1600,6))
        q,info = s.probe((None,[[rec]]),rng.normal(size=(3,16)),0,0,4,y,native)
        self.assertEqual(q.shape,(1600,33))
        self.assertEqual(info['resets'][:4].tolist(),[0,99,24,6])
        costs = home.price(y,q)[:,-1].reshape(-1,3)
        self.assertTrue(np.all(costs>=costs[-1]))
