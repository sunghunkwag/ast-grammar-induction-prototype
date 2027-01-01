import unittest

import numpy as np

from neighborhood.history import analysis, kernel_costs
from neighborhood.retrieve import forecast
from judge.cycle import LOSS
from judge.neighborhood import histogram


class HistoryTests(unittest.TestCase):
    def test_isolated_kernel(self):
        y=np.random.default_rng(7).integers(2,size=1600)
        w=np.full(64,4)
        q=forecast(np.full(1600,4444),*histogram(y,np.tile(w,(8,1))))[:,1::2]
        loss=LOSS[np.where(y[:,None],q,65536-q)]
        np.testing.assert_allclose(kernel_costs(y,w),[loss[:n].sum(axis=0) for n in (200,800,1600)],
                                   rtol=0,atol=1e-8)

    def test_kernel_freeze(self):
        ids=np.tile(np.arange(4),(16,1))
        costs=np.full((4,9,2,3,32),5.)
        for i in range(4):
            costs[i,:,0,:,i]=1
        costs[0,0,0,:,1]=-100
        scores,fixed,_=analysis(costs,ids)
        self.assertTrue(np.all(fixed[:,0]==0))
        self.assertTrue(np.all(fixed[:,1:]==1))
        self.assertEqual(scores["fixed"]["choices"][0],scores["fixed"]["choices"][3])
        self.assertEqual(scores["reselected"]["choices"][3],[3]*9)
        self.assertEqual(scores["fixed"]["unique_curves"],1)
        costs[:,:,:,0,:]=20
        costs[:,:,1,-1,:]=0
        np.testing.assert_array_equal(fixed,analysis(costs,ids)[1])
