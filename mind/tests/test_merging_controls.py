import unittest
from unittest.mock import patch

import numpy as np

from causes import screen as previous
from interleave import mix
from merging import controls


class InheritedControls(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        rng = np.random.default_rng(9071)
        cls.y = rng.integers(2,size=197)
        bins = rng.integers(3,size=(9,8,32,4),dtype=np.int8)
        prices = rng.integers(1,2**61,size=(9,8,32,5),dtype=np.uint64)
        counts = rng.random((9,8,32,4,4))
        graph = rng.integers(1,2**61,size=(9,8,48,5)).astype(object)
        carry = rng.integers(1,2**61,size=(9,8,256),dtype=np.uint64)
        cls.prepared = ((bins,prices),None,(counts,carry,graph))
        cls.prior = previous.fit(cls.prepared,4,6)
        cls.masks = rng.integers(4096,size=(9,8,3),dtype=np.uint16)
        cls.masks[:,:,2] = 4095
        cls.masks[4,5,1] = 0
        cls.masks[4,5,0] = cls.prior[0][0] @ (1<<np.arange(12))
        cls.old = cls.prepared,cls.masks
        cls.rules = controls.fit(cls.old,4,6)
        with patch.object(controls.policies,"search",side_effect=AssertionError), \
             patch.object(previous.density,"best",side_effect=AssertionError):
            cls.row = controls.record(cls.y)
            cls.q = controls.forecasts(cls.row,cls.rules)

    def test_prior_causal_columns_and_extra_masks(self):
        reference,_ = previous.forecasts(previous.record(self.y),self.prior)
        self.assertEqual(controls.LABELS[:61],previous.LABELS[:61])
        self.assertEqual(len(set(controls.LABELS)),63)
        self.assertEqual(self.q.shape,(len(self.y),56))
        self.assertEqual(self.q.dtype,np.int64)
        np.testing.assert_array_equal(self.q[:,:54],reference[:,:54])
        # The selected historical mask never splits, the local mask stops at eight.
        for k in (0,1):
            expected = mix.mixture(self.y,self.row["codes"][:,:,k])
            np.testing.assert_array_equal(self.q[:,54+k],expected)
        self.assertTrue(np.any(self.q[:,54]!=self.q[:,55]))

    def test_forecast_unchanged_through_changed_bit(self):
        y = self.y.copy()
        y[128:] ^= 1
        other = controls.forecasts(controls.record(y),self.rules)
        np.testing.assert_array_equal(other[:129],self.q[:129])
        self.assertTrue(np.any(other[129:]!=self.q[129:]))

    def test_donor_panel_and_order(self):
        repeated = controls.fit(self.old,4,14)
        np.testing.assert_array_equal(repeated[1],self.rules[1])
        np.testing.assert_array_equal(repeated[0][0][[0,2]],self.prior[0][[0,2]])
        changed = self.masks.copy()
        changed[4,5,0] ^= 1
        with self.assertRaisesRegex(ValueError,"Stage mask"):
            controls.fit((self.prepared,changed),4,6)

    def test_historical_exclusion(self):
        (bins,prices),_,older = self.prepared
        changed = prices.copy()
        changed[4] = 0
        foreign,_ = controls.fit((((bins,changed),None,older),self.masks),4,6)
        np.testing.assert_array_equal(foreign[0][:2],self.prior[0][:2])
        self.assertTrue(np.any(foreign[0][2]!=self.prior[0][2]))

    def test_archive_consumes_only_historical_fields(self):
        from contextlib import nullcontext
        (bins,prices),_,older = self.prepared
        full = np.insert(self.masks,1,0,axis=2)
        # No recipient costs, query choices or retrospective winners are provided.
        archives = [nullcontext(dict(train_bins=bins,training=prices)),nullcontext(dict(masks=full))]
        with patch.object(previous,"archived",return_value=older),patch.object(np,"load",side_effect=archives):
            prepared,masks = controls.archived()
        self.assertIsNone(prepared[1])
        np.testing.assert_array_equal(masks,self.masks)
        np.testing.assert_array_equal(controls.fit((prepared,masks),4,6)[1],self.rules[1])

    def test_work(self):
        work = controls.work()
        self.assertEqual(work["cause_fitted_terms"],288*8*32*1600)
        self.assertEqual(work["cause_private_terms"],18*4*32*1600)
        self.assertEqual(work["inherited_prices"],288*56*1600)
        self.assertEqual(work["span_terms"],previous.work()["span_terms"])
        self.assertNotIn("masks",work)
