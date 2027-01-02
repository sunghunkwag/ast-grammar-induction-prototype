from contextlib import nullcontext
import unittest
from unittest.mock import patch

import numpy as np

from ridge import controls
from partial import screen as prior
from judge import partial
import test_partial_controls as previous_module


class RidgeControls(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        previous_module.PartialControls.setUpClass()
        cls.previous = previous_module.PartialControls
        cls.y = cls.previous.y
        sample = partial.counts(np.random.default_rng(4291).integers(2,size=1024))
        cls.training = np.broadcast_to(sample,(9,8,*sample.shape))
        cls.laws = controls.historical(cls.training,4)
        cls.old = np.stack([cls.laws]*9),None,cls.previous.old

    def test_all_causal_columns(self):
        v = self.previous
        prior_laws = (v.laws,(v.previous.laws,(v.previous.previous.laws,(v.previous.previous.previous.laws,
                               (v.previous.previous.previous.previous.laws,(v.previous.previous.previous.previous.previous.laws,v.previous.previous.previous.previous.previous.previous.laws))))))
        row = controls.record(self.y,(self.laws,prior_laws))
        rules = controls.fit(self.old,4,6)
        q = controls.forecasts(row,rules)
        tables = np.concatenate((self.laws[:8],np.repeat(self.laws[8:9],132,axis=0),self.laws[9:],self.laws[8:9]))
        previous = prior.record(self.y,partial.features(self.y),tables,prior_laws)
        expected,_ = prior.probe((None,[[previous]],None),prior.fit(self.old,4,6),0,0,6,self.y,None)
        self.assertEqual(controls.LABELS,prior.LABELS)
        self.assertEqual(len(set(controls.LABELS)),229)
        self.assertEqual(q.shape,(len(self.y),222))
        np.testing.assert_array_equal(q,expected)

    def test_only_historical_fits(self):
        with patch.object(prior.controls,"archived",return_value=self.previous.old), \
             patch.object(np,"load",return_value=nullcontext(dict(training=self.training))) as load:
            old = controls.archived()
        load.assert_called_once_with(prior.DEST/"paths.npz",allow_pickle=False)
        self.assertIsNone(old[1])
        np.testing.assert_array_equal(old[0][4],self.laws)
        self.assertEqual(controls.fit(old,4,6)[0],6)
        self.assertEqual(controls.work()["age_terms"],18*1600*32*256)
