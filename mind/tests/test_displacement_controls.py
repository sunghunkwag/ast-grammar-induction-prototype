from contextlib import nullcontext
import unittest
from unittest.mock import patch

import numpy as np

from displacement import controls
from influence import screen as prior


class DisplacementControls(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        rng = np.random.default_rng(72901)
        cls.y = rng.integers(2,size=231)
        bins = rng.integers(3,size=(9,8,32,4),dtype=np.int8)
        prices = rng.integers(1,2**61,size=(9,8,32,5),dtype=np.uint64)
        counts = rng.random((9,8,32,4,4))
        carry = rng.integers(1,2**61,size=(9,8,256),dtype=np.uint64)
        graph = rng.integers(1,2**61,size=(9,8,48,5)).astype(object)
        older = ((bins,prices),None,(counts,carry,graph))
        masks = rng.integers(4096,size=(9,8,3),dtype=np.uint16)
        stage = prior.controls.prior.controls.prior.controls.prior.controls.prior.controls.prior.controls.previous.fit(older,4,6)[0][0]
        masks[4,5,0] = stage @ (1<<np.arange(12))
        cls.training = np.full((9,8,256),200,dtype=np.uint64)
        cls.training[:,5,173] = 9
        cls.training[4,:,21] = 5
        cls.archive = dict(training=cls.training),None,(older,masks)
        cls.archive = dict(training=cls.training),None,cls.archive
        cls.archive = dict(training=cls.training),None,cls.archive
        cls.archive = dict(training=cls.training),None,cls.archive
        cls.training = cls.training[:,:,:16].copy()
        cls.training[:,5,13] = 9
        cls.training[4,:,7] = 5
        cls.archive = dict(training=cls.training),None,cls.archive
        cls.training = rng.integers(-256,257,size=(9,136,16,16),dtype=np.int16)
        cls.old = dict(matrices=cls.training),None,cls.archive
        cls.rules = controls.fit(cls.old,4,6)
        cls.row = controls.record(cls.y)
        cls.q = controls.forecasts(cls.row,cls.rules)

    def test_all_causal_columns(self):
        rows = (None,[[prior.record(self.y)]],None)
        q,_ = prior.probe(rows,prior.fit(self.old,4,6),0,0,6,self.y,None)
        self.assertEqual(controls.LABELS,prior.LABELS)
        self.assertEqual(len(set(controls.LABELS)),137)
        self.assertEqual(self.q.shape,(len(self.y),130))
        np.testing.assert_array_equal(self.q,q)

    def test_only_historical_fits(self):
        with patch.object(prior.controls,"archived",return_value=self.archive), \
             patch.object(np,"load",return_value=nullcontext(dict(matrices=self.training))) as load:
            old = controls.archived()
        load.assert_called_once_with(prior.DEST/"paths.npz",allow_pickle=False)
        self.assertIsNone(old[1])
        foreign,local,seed,_ = controls.fit(old,4,6)
        np.testing.assert_array_equal(foreign,self.training[4,5])
        np.testing.assert_array_equal(local,self.training[4,-1])
        self.assertEqual(seed,6)
        self.assertEqual(controls.work()["age_terms"],18*1600*32*256)
