"""Check independent history forks and paired aggregation on generated bits."""
import copy
import unittest

import numpy as np

from drift import impulse as study, forks
from judge import drift


class Impulses(unittest.TestCase):
    def setUp(self):
        self.y = np.random.default_rng(7178).integers(2,size=239)

    def test_forecasts_and_branches(self):
        for w in range(2,18):
            theta = drift.GRID[(w*5)%27]
            actual,alt = study.probe(self.y,theta,w)
            self.assertEqual(alt.shape,(len(self.y)-2*w,3,2))
            direct,other = forks.probe(self.y,theta,w)
            np.testing.assert_array_equal(actual,direct)
            np.testing.assert_array_equal(alt,other)
            np.testing.assert_array_equal(actual,drift.members(self.y,theta[None])[:,0,w-2])
            if not theta[2]:
                np.testing.assert_array_equal(alt[:,2,0],actual[w:-w])
                np.testing.assert_array_equal(alt[:,2,1],actual[2*w:])

    def test_first_update_and_future_isolation(self):
        w,t = 6,39
        theta = drift.GRID[-1]
        q,alt = study.probe(self.y,theta,w)
        for i,mode in enumerate(("static","isotropic","constant")):
            path = drift.members(self.y[:2*w],theta[None],mode=mode)[:,0,w-2]
            np.testing.assert_array_equal(alt[:w,i,0],path[w:])
        suffix = self.y.copy()
        suffix[t+w:] ^= 1
        other,z = study.probe(suffix,theta,w)
        np.testing.assert_array_equal(q[:t+w+1],other[:t+w+1])
        np.testing.assert_array_equal(alt[:t+1,:,0],z[:t+1,:,0])
        np.testing.assert_array_equal(alt[:t-w+1,:,1],z[:t-w+1,:,1])

    def test_surprise_boundary(self):
        y = np.ones(11,dtype=int)
        actual = np.full(len(y),16385)
        actual[2:5] -= 1
        alt = np.full((7,3,2),32768)
        row = study.summarize(y,2,actual,alt)
        self.assertEqual(row["counts"],[3,4])
        self.assertEqual(row["totals"][0][1],[3,3])

    def test_strict_gate_and_missing_group(self):
        cell = dict(width=5,counts=[10,1580],totals=[[[10.,10.],[11.,11.],[12.,10.],[10.,10.]],
                                                    [[500.,500.]]*4])
        rows = [[copy.deepcopy(cell) for i in range(8)] for w in range(9)]
        d = study.analyze(rows)
        self.assertTrue(d["directional"])
        self.assertFalse(d["adaptive"])
        self.assertAlmostEqual(d["estimates"][0][3][2]["mean"],.2)
        for row in rows[:-1]:
            for a in row:
                a["totals"][0][2] = [10.,10.]
        self.assertFalse(study.analyze(rows)["directional"])
        for a in rows[0]:
            a.update(counts=[0,1590])
            a["totals"][0] = [[0.,0.]]*4
        self.assertIsNone(study.analyze(rows)["estimates"][0][3])
        rows[0][0]["counts"][0] = 10
        with self.assertRaises(ValueError):
            study.analyze(rows)
