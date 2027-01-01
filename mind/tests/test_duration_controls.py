from contextlib import nullcontext
import unittest
from unittest.mock import patch

import numpy as np

from duration import controls
from interleave import mix
from merging import pairs,screen as prior


class DurationControls(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        rng = np.random.default_rng(72901)
        cls.y = rng.integers(2,size=565)
        bins = rng.integers(3,size=(9,8,32,4),dtype=np.int8)
        prices = rng.integers(1,2**61,size=(9,8,32,5),dtype=np.uint64)
        counts = rng.random((9,8,32,4,4))
        carry = rng.integers(1,2**61,size=(9,8,256),dtype=np.uint64)
        graph = rng.integers(1,2**61,size=(9,8,48,5)).astype(object)
        older = ((bins,prices),None,(counts,carry,graph))
        masks = rng.integers(4096,size=(9,8,3),dtype=np.uint16)
        stage = prior.controls.previous.fit(older,4,6)[0][0]
        masks[4,5,0] = stage @ (1<<np.arange(12))
        cls.archive = older,masks
        cls.training = np.full((9,8,256),200,dtype=np.uint64)
        cls.training[:,5,173] = 9
        cls.training[4,:,21] = 5
        cls.old = dict(training=cls.training),None,cls.archive
        cls.rules = controls.fit(cls.old,4,6)
        with patch.object(prior,"paths",side_effect=AssertionError), \
             patch.object(pairs,"reconstruct",side_effect=AssertionError):
            cls.row = controls.record(cls.y)
            cls.q = controls.forecasts(cls.row,cls.rules)

    def test_inherited_forward_columns(self):
        q,_ = prior.forecasts(prior.record(self.y),prior.fit(self.old,4,6))
        self.assertEqual(controls.LABELS,prior.LABELS[:76]+("fresh_pairs",))
        self.assertEqual(len(set(controls.LABELS)),77)
        self.assertEqual(self.q.dtype,np.int64)
        self.assertEqual(self.q.shape,(len(self.y),70))
        np.testing.assert_array_equal(self.q[:,:69],q[:,:69])

    def test_forward_pairs_against_independent_replay(self):
        bank = self.row["row"]
        fresh = pairs.reconstruct(self.y,bank)["fresh"]
        np.testing.assert_array_equal(controls._fresh(self.y,bank),fresh)
        np.testing.assert_array_equal(self.q[:,-1],mix.mixture(self.y,fresh))
        private = bank["codes"][:,:,3]
        np.testing.assert_array_equal(fresh[:384],private[:384])
        np.testing.assert_array_equal(fresh[512:538],private[512:538])
        self.assertTrue(np.any(fresh[384:512]!=private[384:512]))
        self.assertTrue(np.any(fresh[538:]!=private[538:]))

    def test_suffix_safety_at_proposals_and_midpoints(self):
        for tick in (256,384,512,538):
            y = self.y.copy()
            y[tick:] ^= 1
            q = controls.forecasts(controls.record(y),self.rules)
            np.testing.assert_array_equal(q[:tick+1],self.q[:tick+1])
            self.assertTrue(np.any(q[tick+1:]!=self.q[tick+1:]))

    def test_exclusion_and_donor_segment(self):
        masks = self.rules[0]
        self.assertEqual((int(masks[0]),int(masks[2])),(173,21))
        changed = self.training.copy()
        changed[4,:,25] = 1
        changed[:,[0,1,2,3,4,6,7],7] = 2
        revised,_ = controls.fit((dict(training=changed),None,self.archive),4,6)
        self.assertEqual(revised[2],25)
        np.testing.assert_array_equal(revised[[0,1,3,4]],masks[[0,1,3,4]])

    def test_archive_uses_only_training(self):
        with patch.object(prior.controls,"archived",return_value=self.archive), \
             patch.object(np,"load",return_value=nullcontext(dict(training=self.training))) as load:
            old = controls.archived()
        load.assert_called_once_with(prior.DEST/"paths.npz",allow_pickle=False)
        self.assertIsNone(old[1])
        np.testing.assert_array_equal(controls.fit(old,4,6)[0],self.rules[0])

    def test_work(self):
        w = controls.work()
        self.assertEqual(w["inherited_prices"],288*1600*70)
        self.assertEqual(w["merge_private_terms"],18*1600*8*32)
        self.assertEqual(w["merge_fitted_terms"],288*1600*6*32)
        self.assertEqual(w["merge_fresh_max_prices"],2*18*32*(128*5+32))
        self.assertEqual(w["cause_fitted_terms"],prior.controls.work()["cause_fitted_terms"])
        self.assertNotIn("native_visits",w)
