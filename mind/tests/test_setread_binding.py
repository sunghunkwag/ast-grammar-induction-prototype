"""Factorial tests with known effects, ties and negative omission cases."""
import unittest
import numpy as np
from setread import binding
from interleave.mix import mixture


def example():
    costs = np.broadcast_to([5.,7.,6.,7.],(9,8,4,4)).copy().swapaxes(-1,-2)
    return costs[...,None]*[25,100,200]


class Binding(unittest.TestCase):
    def test_cross(self):
        rng = np.random.default_rng(1402)
        y = rng.integers(0,2,123,dtype=np.int8)
        laws = rng.integers(-1024,1025,(8,120),dtype=np.int16)
        b = binding.banks(y,laws)
        q = binding.cross(y,b)
        for j,k in np.ndindex(8,4):
            np.testing.assert_array_equal(q[:,j,k,k],mixture(y,b[:,j,k]))
        np.testing.assert_array_equal(q[-1],binding.cross(np.r_[y[:-1],1-y[-1]],b)[-1])
        self.assertEqual(binding.one(y,laws)["tags"].shape,(8,4,4))

    def test_fixed_history(self):
        c = example()
        v = binding.effects(c)
        np.testing.assert_allclose(v[:2],np.broadcast_to([2.,1.,1.,1.],v[:2].shape))
        np.testing.assert_array_equal(v[2],0)
        self.assertTrue(binding.analyze(c)["supported"])
        c[:,:,1,1] -= [25,25,25]
        d = binding.analyze(c)
        self.assertEqual(d["failed"],[["Diagonal","1–25","Interaction"]])
        self.assertFalse(d["supported"])
        np.testing.assert_array_equal(binding.effects(c)[2,0,0,0],[-1.,0.,0.,-1.])

    def test_omissions(self):
        c = example()
        c[1:,:,1,0] -= [25,100,200]
        d = binding.analyze(c)
        self.assertEqual(len(d["failed"]),2)
        s = d["effects"]["Fixed history"]["101–200"]["Interaction"]
        self.assertGreater(s["mean"],0.)
        self.assertEqual(s["omission"][0],0.)
        self.assertEqual(s["positive"],1)
        self.assertAlmostEqual(s["panels"][0],1/9)

    def test_diagonal_identity(self):
        c = example()
        h = np.full(c.shape[:-1],b"0"*64,dtype="S64")
        for k in range(4):
            h[:,:,k] = f"{k:064x}".encode()
        a = dict(costs=np.zeros((8,9,2,299,3)),hashes=np.zeros((8,9,2,299),dtype="S64"))
        for i,k in enumerate(binding.COLUMNS):
            a["costs"][:,:,1,k] = c[:,:,i,i].transpose(1,0,2)
            a["hashes"][:,:,1,k] = h[:,:,i,i].T
        binding.verify_cells(c,h,a)
        c[3,0,1,1,-1] += 1
        with self.assertRaisesRegex(ValueError,"diagonal"):
            binding.verify_cells(c,h,a)
