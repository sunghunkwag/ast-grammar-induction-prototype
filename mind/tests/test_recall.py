import unittest

import numpy as np

from judge.recall import votes


class PriorOnly(unittest.TestCase):
    def test_matches_private_counters_and_changing_suffix(self):
        rng=np.random.default_rng(1957)
        keys=rng.integers(0,12,1600)
        q=rng.integers(1,65536,1600)
        y=rng.integers(0,2,1600)
        observed=votes(keys,q,y)
        cells={}
        for i,k in enumerate(keys):
            count,ones=cells.get(k,(0,0))
            expected=int((4*q[i]+65536*ones)/(4+count)+.5)
            self.assertEqual(observed[i],max(1,min(65535,expected)))
            cells[k]=(count+1,ones+y[i])
        y[437:]=1-y[437:]
        keys[438:]=999
        np.testing.assert_array_equal(votes(keys,q,y)[:438],observed[:438])

    def test_no_repeat_preserves_base(self):
        keys=np.arange(16)
        q=keys**3+1
        np.testing.assert_array_equal(votes(keys,q,keys%2),q)


if __name__=="__main__":
    unittest.main()
