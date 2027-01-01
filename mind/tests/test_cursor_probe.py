"""Synthetic checks for the opportunity calculation. No home data."""
import unittest

import numpy as np

from cursor.probe import (choose, estimates, events, growing, history_summary,
                          mixed, prior, private, scenarios, wire)


class CopyProbe(unittest.TestCase):
    def setUp(self):
        self.rng = np.random.default_rng(18)
        self.training = self.rng.integers(0,200,size=(9,8,2,96))
        self.training[:,:,1] += 200

    def test_exclude_destination_and_later_panels(self):
        d = self.training
        p = estimates(d,2,1)
        changed = d.copy()
        changed[2,:,0] = 0
        q = estimates(changed,2,1)
        np.testing.assert_array_equal(p[:2],q[:2])
        self.assertTrue(np.any(p[2]!=q[2]))
        np.testing.assert_array_equal(p[0],estimates(d,2,9)[0])
        np.testing.assert_array_equal(np.sort(p[1]),np.sort(p[0]))
        changed[:,2:,0] = 0
        np.testing.assert_array_equal(prior(d,2,range(2)),prior(changed,2,range(2)))
        self.assertTrue(np.any(prior(d,2,range(4))!=prior(changed,2,range(4))))

    def test_tie_and_invalid(self):
        cells = np.array([[-1,-1],[0,13],[0,13],[0,13]])
        vals = np.array([[0,0],[0,1],[0,1],[0,1]])
        r = np.array([[1.,1.],[.75,.75],[.5,.8],[.1,.25]])
        p,counts = choose(cells,vals,r,True)
        np.testing.assert_array_equal(p,[.5,.25,.8,.5])
        np.testing.assert_array_equal(counts,[2,2,2,1,1])

    def test_forecast_before_disclosure(self):
        def run(y):
            cells,proposals = events(y)
            bank = estimates(self.training,0,7)
            record = y,cells,proposals,*private(cells,proposals,y)
            predictions,usage = scenarios(record,bank)
            self.assertFalse(usage[[0,7],0].any())
            self.assertEqual(usage[1,1],0)
            return mixed(native,predictions)
        native = self.rng.integers(1,65536,size=(1600,6))
        y = self.rng.integers(0,2,size=1600)
        q = run(y)
        y[717:] ^= 1
        other = run(y)
        np.testing.assert_array_equal(q[:718],other[:718])
        self.assertTrue(np.any(q[718:]!=other[718:]))
        np.testing.assert_array_equal(q[:,:6],native)
        np.testing.assert_array_equal(q[0,7::7],32768)

    def test_mix_round_once(self):
        native = np.tile([1,16384,3,4,5,49152],(1600,1))
        p = np.full((1600,8),.5+.75/65536)
        q = mixed(native,p)
        np.testing.assert_array_equal(q[0,7:14],[32769,20480,24576,28673,45056,40960,36865])
        np.testing.assert_array_equal(wire(np.array([0.,.5/65536,1.])),[1,1,65535])

    def test_history(self):
        y = self.rng.integers(2,size=1600)
        cells,b = events(y)
        records = [(None,(y,cells,b,*private(cells,b,y)))]*9
        grown,paths,rates = growing(self.training,records)
        self.assertEqual(paths.shape,(9,4,2))
        self.assertEqual(rates.shape,(9,4))
        values = history_summary(grown,np.tile([200.,800.,1600.],(16,9,2,63,1)))
        self.assertEqual(np.array(values["means"]).shape,(4,3))
        np.testing.assert_array_equal(np.array(values["means"])[:,2],8.)
