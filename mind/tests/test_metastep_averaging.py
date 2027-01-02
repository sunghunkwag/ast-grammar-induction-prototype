"""Check symmetry, exact price units and ordering on artificial path totals."""
import unittest

import numpy as np

from metastep import averaging as a


class Averaging(unittest.TestCase):
    def test_known_decomposition(self):
        # One unit per saved bit per byte in the rates below.
        def curve(x):
            return np.broadcast_to(np.asarray(x,dtype=object)*int(12*a.UNIT),(9,4,4))
        param = curve([10,9,7,4])
        forecast = curve([10,9,8,7])
        draw = curve([10,10,10,10])
        r = a.summarize(param,forecast,draw,1)
        for mode in ("Chronological","All orders"):
            self.assertEqual(r[mode]["passes"],[True,False])
            self.assertEqual(r[mode]["advantage"][-1][0],3)
            for j,row in enumerate(r[mode]["terms"]):
                self.assertEqual([z[0] for z in row],[0,1,j,1+j])
        self.assertEqual(r["counts"][0]["count"],[4,4,1,1])
        self.assertEqual(r["counts"][1]["omissions"],[9,9])
        self.assertEqual(r["counts"][2]["count"],[0,0,0,0])

    def test_symmetry_and_order(self):
        prices = np.tile([200.,800.,1600.],(9,136,1))
        blend = np.tile([200.,800.,1600.],(9,763,1))
        for j,group in enumerate(a.blend.collections()):
            if len(group)==1:
                i = a.screen.SUBSETS.index(group[0])
                prices[:,i,2] -= j
                blend[:,j,2] -= j
        param,ensemble,draw = a.prices(prices,blend)
        self.assertEqual(param.shape,(3,9,2520,4))
        self.assertTrue((param==ensemble).all())
        self.assertTrue((np.diff(draw.sum(axis=2),axis=-1)==0).all())
        expected = sum(1600-a.blend.collections().index((k,)) for k in (3,12,48,192))
        self.assertEqual(int(draw[1,0,0,-1]),expected*3*a.UNIT)
        blend[0,0,2] += 1.
        with self.assertRaisesRegex(ValueError,"first round"):
            a.prices(prices,blend)

    def test_omissions_and_ties(self):
        x = np.full((9,10,4),400)
        x[0,0] = [400,399,398,397]
        r = a.sensitivity(x)
        self.assertEqual(r["omissions"],[8,8])
        self.assertEqual(r["count"],[1,1,1,1])
        x[0,0] = [400,399,397,396]
        self.assertEqual(a.sensitivity(x)["count"],[1,0,1,0])
        with self.assertRaises(ValueError):
            a.interval(np.zeros(8))
