"""Check normalization, complement pricing and menu membership."""
import unittest
import numpy as np
from pulse import attribution as a


class Attribution(unittest.TestCase):
    def test_identity(self):
        y = np.array([0,1,0])
        paths = np.full((3,13),32768)
        c,p = a.price(y,paths)
        self.assertTrue((c[...,0]==3).all() and not c[...,1].any() and not p.any())

    def test_nesting(self):
        y = np.array([1,0])
        paths = np.full((2,13),32768)
        paths[0,0] = 43000
        paths[1,7] = 15000
        paths[0,11] = 64000
        c,p = a.price(y,paths)
        values = c[...,0]+c[...,1]/a.S
        self.assertTrue((np.diff(values[:,0])<0).all() and (np.diff(p)>0).all())
        np.testing.assert_allclose(values[:,1]-values[:,0],p,atol=.001)
        with self.assertRaises(ValueError):
            a.price(y,paths[:,:12])

    def test_extremes(self):
        rng = np.random.default_rng(367)
        paths = rng.integers(1024,64513,(1600,13),dtype=np.int32)
        c,p = a.price(rng.integers(2,size=1600),paths)
        self.assertTrue((c[:,1,0]>c[:,0,0]).all())
        self.assertTrue((p>0).all())
