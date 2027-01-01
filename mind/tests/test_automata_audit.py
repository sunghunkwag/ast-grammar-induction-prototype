import copy
import unittest

import numpy as np

from automata import range_check as audit,windows
from innovation.screen import sha
from judge import home
from judge.automata import data,predict
from judge.pooling import wire


class ReplayTest(unittest.TestCase):
    def test_sequential(self):
        rng = np.random.default_rng(71)
        y = rng.integers(2,size=1600)
        weights = rng.dirichlet(np.ones(513),size=8)
        for depth in (2,5,8):
            rec = data(y,depth)
            expected = wire(np.column_stack((rec.beta,predict(rec,weights))))
            actual = audit.sequential(y,depth,weights)
            self.assertTrue(np.array_equal(actual,expected))
            other = y.copy()
            other[820:] ^= 1
            self.assertTrue(np.array_equal(actual[:821],audit.sequential(other,depth,weights)[:821]))

    def test_one_bad_wire(self):
        y = np.zeros(1600,dtype=int)
        paths = audit.sequential(y,2,np.full((8,513),1/513))
        self.assertLess(paths[20,0],8192)
        self.assertTrue((paths[:,1:]>=8192).all())
        ids = [[0,1+i%8] for i in range(16)]
        prices = home.price(y,paths)[ids]
        hashes = np.array([sha(col,"<u2").encode() for col in paths.T])[ids]
        audit.check_paths(y,paths,hashes,prices)
        prices[14,0,0] += .1
        with self.assertRaisesRegex(ValueError,"price mismatch"):
            audit.check_paths(y,paths,hashes,prices)
        paths[15,1] += 1
        with self.assertRaisesRegex(ValueError,"path mismatch"):
            audit.check_paths(y,paths,hashes,prices)


class ContrastTest(unittest.TestCase):
    def setUp(self):
        self.cost = np.zeros((16,9,2,37,3))
        self.cost[:,:,:,7:10] = [80.,440.,920.]
        self.cost[:,:,:,19:22] = [120.,600.,1120.]
        self.cost[:,:,0,21,2] -= 50
        self.receipt = dict(clipped=np.tile([100.,550.,1080.],(9,3,1)).tolist(),
                            counts=np.tile([20,80,160],(9,3,1)).tolist(),hashes=["01"*32]*27)
        self.pair = windows.compare(self.cost,[19,20,21],[7,8,9])

    def test_common_support(self):
        self.assertTrue((np.array(self.pair["settings"])==2).all())
        self.cost[:,:,1,19] = 0
        pair = windows.compare(self.cost,[19,20,21],[7,8,9])
        self.assertEqual(pair,self.pair)
        self.cost[:,:,0,7,2] -= 50
        tie = windows.compare(self.cost,[19,20,21],[7,8,9])
        self.assertTrue((np.array(tie["settings"])==0).all())

    def test_decompose(self):
        result = audit.analyze(self.cost,self.pair,self.receipt)
        self.assertTrue(result["large"])
        self.assertAlmostEqual(result["share_pct"],80.)
        for k,target in (("gap",[1.6,1.6,.4,1.]),("frequency_pct",[10.]*4)):
            np.testing.assert_allclose([r["seed"]["mean"] for r in result[k]],target)
        self.receipt["clipped"] = self.cost[0,:,1,7:10].tolist()
        self.assertFalse(audit.analyze(self.cost,self.pair,self.receipt)["large"])

    def test_receipt_drift(self):
        copy_pair = copy.deepcopy(self.pair)
        copy_pair["settings"][0][0] = 0
        with self.assertRaisesRegex(ValueError,"Changed setting"):
            audit.analyze(self.cost,copy_pair,self.receipt)
        self.receipt["counts"][1][1][2] = 1800
        with self.assertRaisesRegex(ValueError,"range count"):
            audit.analyze(self.cost,self.pair,self.receipt)
