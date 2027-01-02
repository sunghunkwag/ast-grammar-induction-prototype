"""Cross-check the allocation split against prefix accounting and exhaustive sets."""
import unittest

import numpy as np

from analogy import factors,reach,replay
from judge import analogy


class Reach(unittest.TestCase):
    def test_two_ratios(self):
        y = np.random.default_rng(604).integers(2,size=544)
        w = 7
        laws = np.random.default_rng(610).integers(128,32769,(5,16,109),dtype=np.uint16)
        laws[-1] = 2048
        r = replay.replay(y,laws[:1])
        f = analogy.features(y)
        bank = analogy.control_members(f,laws[:4],laws[4],1)[:,:,w-2]
        bank = np.column_stack([bank,analogy.members(f,laws[-1:])[:,0,w-2]])
        prepared = factors.prepare(y,w,r["groups"][w-2])
        price,c = factors.measure(y,w,laws[:4],laws[4],bank,prepared)
        z,coverage = reach.split(y,w,laws[[0,4],w-2])
        self.assertTrue((coverage[:,1]>0).all())
        rows = reach.earlier.measure(y,w)
        np.testing.assert_allclose(coverage,rows[:,0,2,:3],rtol=0,atol=1e-10)
        np.testing.assert_array_equal(z[1],0)
        np.testing.assert_array_equal(z[...,0,1],0)
        np.testing.assert_allclose(z[0].sum(axis=-1),price[:,0,:,3,1]-price[:,0,:,0,1],
                                   rtol=0,atol=1e-9)
        def tile(a):
            return np.broadcast_to(a,(9,8,*a.shape)).copy()
        ref = (np.full((9,8),w),tile(c),tile(price))
        effects = tile(z[0])
        reach.validate(tile(rows),effects,ref)
        doc = dict(rows=tile(rows).tolist(),effects=effects.tolist(),widths=ref[0].tolist(),
                   elapsed_s=1,cpu_s=1,unique_widths=9)
        text = reach.render(doc,ref[1])
        self.assertIn("## Allocation on first appearances",text)
        self.assertIn("bits",text)
        effects[0,0,0,0,1] += 1
        with self.assertRaisesRegex(ValueError,"reconciliation"):
            reach.validate(tile(rows),effects,ref)

    def test_empty_buffer_and_coincident_votes(self):
        table = np.full((1,109),2048,dtype=np.uint16)
        for x in ([1,0,1],[1,0,1,1,0,1,0,1,1,0,1]):
            z,c = reach.split(x,3,table)
            np.testing.assert_array_equal(z,0)
            self.assertEqual(c[:,1].sum(),0)

    def test_omission(self):
        v = np.ones((9,8,5))
        self.assertTrue(reach.positive(v))
        v[1:,:,2] = 0
        self.assertFalse(reach.positive(v))
