"""Check additive first-appearance and return accounting on synthetic streams."""
import unittest

import numpy as np

from analogy import replay,factors
from judge import analogy,home


class Factors(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        rng = np.random.default_rng(4567)
        cls.laws = rng.integers(128,32769,(5,16,109),dtype=np.uint16)
        cls.laws[-1] = 2048
        cls.y = rng.integers(2,size=573)
        f = analogy.features(cls.y)
        cls.bank = np.concatenate([analogy.control_members(f,cls.laws[:4],cls.laws[4],2),
                                   analogy.members(f,cls.laws[-1:])],axis=1)
        cls.r = replay.replay(cls.y,cls.laws[:1])
        cls.prior = {w:factors.prepare(cls.y,w,cls.r["groups"][w-2]) for w in (3,4,9,17)}

    def test_selected_costs(self):
        for w,prior in self.prior.items():
            with self.subTest(w=w):
                y = self.y
                q = self.bank[:,:,w-2]
                price,count = factors.measure(y,w,self.laws[:4],self.laws[4],q,prior)
                np.testing.assert_array_equal(price[:,:,:,2],price[:,:,:,3])
                n = len(y)//w*w
                end = (200//w)*w
                wire = home.LOSS[np.where(y[:n,None],q[:n],65536-q[:n])][:,factors.COLUMNS]
                np.testing.assert_allclose(price[...,2].sum(axis=(1,2)),
                                           [wire[:end].sum(axis=0),wire[end:].sum(axis=0)],rtol=0,atol=1e-9)
                words = y[:n].reshape(-1,w)@(1<<np.arange(w-1,-1,-1))
                distinct = len(set(words))
                self.assertEqual(count.sum(),len(words))
                self.assertEqual(count[:,0].sum(),distinct)
                hit = self.r["groups"][w-2][0] > 0
                self.assertEqual(count[:,:,1].sum(),hit.sum())

    def test_leaf_probabilities_small_alphabet(self):
        # At width 3 all eight leaves have dictionary support after the
        # first few words. Check the residual tree when only some do.
        w = 3
        masses,plain,_,keys,_ = self.prior[w]
        for i in range(len(keys)):
            self.assertEqual(plain[i,0,3],(1<<20)+8)
            self.assertEqual(plain[i,0,0],masses[i,0,0].sum())
        self.assertEqual(plain[0,-1,3],0)
        self.assertEqual(plain[-1,-1,3],plain[-1,0,3])
        self.assertEqual(plain[0,3,3],1+(1<<17))
        self.assertEqual(keys[0],(0,0,0))
        self.assertEqual(keys[1][2],0)

    def test_corruption_and_replay(self):
        w = 9
        q = self.bank[:,:,w-2].copy()
        q[1,2] += 1
        with self.assertRaisesRegex(ValueError,"Wire"):
            factors.measure(self.y,w,self.laws[:4],self.laws[4],q,self.prior[w])
        group = [v.copy() for v in self.r["groups"][w-2]]
        group[3][0,0] += 1
        with self.assertRaisesRegex(ValueError,"Replayed"):
            factors.prepare(self.y,w,group)
