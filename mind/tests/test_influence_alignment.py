import unittest
from unittest.mock import patch

import numpy as np

from influence import alignment as study
from judge import influence


class HistoricalTests(unittest.TestCase):
    def test_directional_derivative(self):
        rng = np.random.default_rng(71)
        f = influence.features(rng.integers(2,size=1024))
        m = rng.integers(-1400,1400,size=(1,16,16),dtype=np.int16)
        x = study.evaluate(f,np.concatenate([m,-m,0*m]))
        z = np.log(f["base"]/(65536-f["base"]))
        u = f["D"]@m.ravel()/4096
        def loss(a):
            return np.logaddexp(0,(1-2*f["y"])*(z+a*u)).sum()/(128*np.log(2))
        self.assertAlmostEqual(x["slope"][0],(loss(-1e-5)-loss(1e-5))/2e-5,places=8)
        self.assertAlmostEqual(x["ideal"][0],loss(0)-loss(1),places=10)
        self.assertEqual(x["slope"][0],-x["slope"][1])
        self.assertEqual(x["ticks"][-2],x["ticks"][-1])
        self.assertEqual(x["slope"][2],0)

    def test_local_gap(self):
        x = np.broadcast_to(np.eye(9)[:,None,:],(9,7,9))
        gaps = study.gaps(x,2*x-1)
        np.testing.assert_array_equal(gaps,np.ones((9,3)))
        np.testing.assert_array_equal(study.omit(gaps),gaps)
        self.assertEqual(len(study.PAIRS),28)

    def test_forward_pairs_and_shuffle(self):
        m = np.arange(7*9*256).reshape(7,9,16,16).astype(np.int16)
        pooled = m[:,1]
        def evaluate(j,bank):
            return dict(index=np.array(j),bank=bank)
        with patch.object(study,"fragment",side_effect=lambda buf,j:j), \
             patch.object(study,"evaluate",side_effect=evaluate):
            a = study.destination(b"",m,pooled)
        for t,(i,j) in enumerate(study.PAIRS):
            self.assertLess(i,j)
            self.assertEqual(a["index"][t],j)
            bank = a["bank"][t]
            np.testing.assert_array_equal(bank[:9],m[i])
            np.testing.assert_array_equal(bank[-1],pooled[i])
            perm = np.random.default_rng(1).permutation(16)
            np.testing.assert_array_equal(bank[9:18],m[i][:,perm][:,:,perm])
