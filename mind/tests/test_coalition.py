import unittest

import numpy as np

from coalition.metrics import kernels,weights
from coalition.score import BASE,CONTROL,FULL,assess
from coalition.screen import tasks
from neighborhood.history import kernel_costs


class SourceTests(unittest.TestCase):
    def test_exclusion(self):
        sources=np.random.default_rng(7).random((9,64)).astype(np.float32)
        old=weights(sources,3)
        sources[3]=0
        new=weights(sources,3)
        self.assertEqual(old.shape,(504,64))
        np.testing.assert_array_equal(old[:-2],new[:-2])
        self.assertFalse(np.array_equal(old[-2:],new[-2:]))

    def test_mapping(self):
        self.assertEqual((len(BASE),len(CONTROL),len(FULL)),(11,257,257))
        self.assertEqual(set(BASE),set(CONTROL)&set(FULL))
        jobs,idx=tasks([bytes(5225)]*9,np.ones((9,64)))
        self.assertEqual(len(jobs),9)
        np.testing.assert_array_equal(idx[0],np.array([0,1]+[0]*503))

    def test_support_selects(self):
        row={prefix+k:50. for prefix in ("","support_") for k in ("pool","ada_delay","transfer","cold")}
        prices=np.full((505,3),80.)
        prices[4]=[10,2,60]
        prices[257]=[6,3,41]
        prices[503:]=[1,1,1]
        r=assess(row,prices)
        self.assertEqual([r[k] for k in ("oracle","ref","null","forward","ref_fwd","null_fwd")],
                         [2,50,3,60,50,41])

    def test_unchanged_price(self):
        y=np.random.default_rng(1).integers(2,size=1600)
        q=np.full(64,4)
        value,hashes=kernels(y,np.tile(q,(8,1)))
        self.assertEqual(len(hashes),32)
        np.testing.assert_allclose(value,kernel_costs(y,q)[2],atol=1e-9,rtol=0)
