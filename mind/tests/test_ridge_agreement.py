"""Compare chronological updates and independent batch prefix solves."""
import unittest
import numpy as np

from judge import ridge
from ridge import direct,screen,verify


class Agreement(unittest.TestCase):
    def test_positions_and_interventions(self):
        rng = np.random.default_rng(19171)
        y = rng.integers(2,size=709)
        q,m = ridge.normal(y,wake=648)
        expected,means = direct.normal(y)
        self.assertLess(np.max(np.abs(m-means)),1.e-8)
        np.testing.assert_array_equal(q,expected)
        np.testing.assert_array_equal(direct.counts(y,bank=expected),ridge.counts(y))
        laws = rng.integers(17,size=(3,152),dtype=np.uint8)
        f = ridge.features(y)
        np.testing.assert_array_equal(f["q"],q)
        np.testing.assert_array_equal(ridge.control_members(f,laws[:2],laws[2],1),
                                      direct.controls(y,laws[:2],laws[2],cache=direct.prepare(y,expected)))
        replay = direct.replay(y,laws,bank=expected)
        np.testing.assert_array_equal(replay["members"],ridge.members(f,laws))
        self.assertEqual(direct.posterior(y,replay["members"],replay["codes"]),3*len(y))
        # Change every future bit, including the current target.
        y2 = y.copy()
        y2[648:] ^= 1
        before = ridge.controls(f,laws[:2],laws[2],1)
        after = ridge.controls(ridge.features(y2),laws[:2],laws[2],1)
        np.testing.assert_array_equal(before[:649],after[:649])
        np.testing.assert_array_equal(before[:,4],replay["codes"][:,0])

    def test_price_projection_and_continuation(self):
        rng = np.random.default_rng(31)
        y = np.tile([1,0,0,1,1,0,1],146)
        prices = ridge.counts(y)
        np.testing.assert_array_equal(prices,direct.counts(y))
        data = rng.integers(10000000,size=(152,17))
        for k in (None,"position"):
            for u in (1,2,8):
                np.testing.assert_array_equal(verify.estimate(data,u,k),ridge.normalize(data,u,k))
        self.assertEqual(screen.OFFSETS,(16425,16625))
