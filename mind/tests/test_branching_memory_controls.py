from contextlib import nullcontext
import unittest
from unittest.mock import patch

import numpy as np

from branching_memory import controls
from consolidation import screen as prior


class AssignmentControls(unittest.TestCase):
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
        stage = prior.controls.prior.controls.prior.controls.prior.controls.previous.fit(older,4,6)[0][0]
        masks[4,5,0] = stage @ (1<<np.arange(12))
        cls.training = np.full((9,8,256),200,dtype=np.uint64)
        cls.training[:,5,173] = 9
        cls.training[4,:,21] = 5
        cls.archive = dict(training=cls.training),None,(older,masks)
        cls.archive = dict(training=cls.training),None,cls.archive
        cls.archive = dict(training=cls.training),None,cls.archive
        cls.old = dict(training=cls.training),None,cls.archive
        cls.rules = controls.fit(cls.old,4,6)
        with patch.object(prior,"record",side_effect=AssertionError):
            cls.row = controls.record(cls.y)
            cls.q = controls.forecasts(cls.row,cls.rules)

    def test_causal_columns(self):
        q,_ = prior.forecasts(prior.record(self.y),prior.fit(self.old,4,6))
        self.assertEqual(controls.LABELS,prior.LABELS[:114])
        self.assertEqual(len(set(controls.LABELS)),114)
        self.assertEqual(self.q.shape,(len(self.y),107))
        np.testing.assert_array_equal(self.q,q[:,:107])

    def test_archive_uses_only_training(self):
        with patch.object(prior.controls,"archived",return_value=self.archive), \
             patch.object(np,"load",return_value=nullcontext(dict(training=self.training))) as load:
            old = controls.archived()
        load.assert_called_once_with(prior.DEST/"paths.npz",allow_pickle=False)
        self.assertIsNone(old[1])
        np.testing.assert_array_equal(controls.fit(old,4,6)[0],self.rules[0])
        self.assertEqual(self.rules[0][0],173)
        self.assertEqual(self.rules[0][2],21)

    def test_pool_cached(self):
        with patch.object(controls.prior.controls.prior.controls.duration,"_history",side_effect=AssertionError):
            np.testing.assert_array_equal(controls.forecasts(self.row,self.rules),self.q)
        self.assertEqual(controls.work()["age_terms"],18*1600*32*256)
