"""Synthetic derivative and paired omission tests for the retrospective analysis."""
import unittest

import numpy as np

from metastep import direction as d


class Direction(unittest.TestCase):
    def test_classification(self):
        r = np.ones((9,8,5))
        self.assertEqual(d.verdict(r),"positive / positive")
        r[:,:,1] *= -1
        self.assertEqual(d.verdict(r),"conversion loss")
        self.assertEqual(d.verdict(-r),"reverse")
        r[0,:,1] = 7
        self.assertEqual(d.verdict(r),"positive / ambiguous")
        self.assertEqual(d.comparisons(r)[1,1],-1)
        self.assertEqual(d.comparisons(r)[2,1],0)

    def test_archived_prices_and_shapes(self):
        tables = np.arange(16*9*2*268*3,dtype=float).reshape(16,9,2,268,3)
        trace = np.full((9,136,3),11.)
        from unittest.mock import patch
        from metastep import verify
        dummy = np.broadcast_to(np.arange(169)[:,None],(169,8))
        with patch.object(verify,"refits",return_value=dummy):
            t,k,w = d.evidence(dict(costs=tables,trace=trace))
        self.assertEqual(t.shape,(9,29,8))
        np.testing.assert_array_equal(t[1,:,2]*4096,d.INDICES)
        np.testing.assert_array_equal(np.flatnonzero(k),np.arange(16,24))
        self.assertEqual(w[3,9],(tables[0,3,1,267,2]-tables[1,3,1,260,2])/200)
        self.assertEqual(w[3,28],(tables[0,3,1,267,2]-11)/200)

    def test_directional_derivatives_and_accounting(self):
        rng = np.random.default_rng(333)
        y = rng.integers(0,2,size=59)
        theta = rng.uniform(-.4,.4,(29,8))
        kinds = np.array([0]*16+[2]*8+[0]*5)
        values = d.evaluate(y,theta,kinds)
        data = {k:np.stack([v]*9) for k,v in zip(("loss","gradient","numeric","errors"),values,strict=True)}
        def calc():
            return d.summarize(data,np.stack([theta]*9),kinds,np.ones((9,29)))
        rows,parts,error = calc()
        np.testing.assert_allclose(rows[:,:,0],parts.sum(axis=-1),atol=1.e-12)
        np.testing.assert_allclose(rows[:,:,0]+rows[:,:,3]+rows[:,:,4],rows[:,:,2])
        self.assertLess(error,1e-6)
        self.assertTrue((parts[:,16:24,1:]==0).all())
        report = d.render(dict(cpu_s=1.,elapsed_s=1.),data,rows,parts,error)
        self.assertIn("Step minus Mean",report)
        self.assertIn("Round 4",report)
        data["numeric"][3,7] += .04
        with self.assertRaisesRegex(ValueError,"Directional"):
            calc()
        data["errors"][3,7] = .01
        with self.assertRaisesRegex(ValueError,"Independent replay"):
            calc()
