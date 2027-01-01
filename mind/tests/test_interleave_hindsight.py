"""Synthetic checks of the conditional answer-access diagnostic."""
import json
from math import log2
import unittest
from unittest.mock import patch

import numpy as np

from innovation.screen import sha
from interleave import hindsight as study,mix
from judge import home


class ConditionalSavings(unittest.TestCase):
    def test_two_outcomes_and_variance(self):
        q = np.array([[32768,16384],[32768,16384],[65535,65535]],dtype=np.uint16)
        left,right = np.array([8192,49152,65535]),np.array([49152,8192,65535])
        y = np.array([0,1,1])
        e,r,v = study.moments(y,q,left,right)
        for i in range(len(q)):
            for j in range(2):
                p = int(q[i,j])/65536
                one = log2(max(left[i],right[i])/65536/p)
                zero = log2((1-min(left[i],right[i])/65536)/(1-p))
                mu = p*one+(1-p)*zero
                self.assertAlmostEqual(e[i,j],mu)
                self.assertAlmostEqual(r[i,j],one if y[i] else zero)
                self.assertAlmostEqual(v[i,j],p*(one-mu)**2+(1-p)*(zero-mu)**2)
        e2,r2,v2 = study.moments(1-y,q,left,right)
        np.testing.assert_array_equal(e,e2)
        np.testing.assert_array_equal(v,v2)
        np.testing.assert_allclose(r[0],r2[1])
        self.assertTrue(np.all(e[2]==0) and np.all(v[2]==0))

    def test_range_and_shape(self):
        for bad in (-1,0,8191,49153,65536):
            with self.assertRaises(ValueError):
                study.moments([1],[[bad]],[8192],[49152])
        with self.assertRaises(ValueError):
            study.moments([2],[[32768]],[1],[65535])
        with self.assertRaises(ValueError):
            study.moments([0],[1],[1],[1])

    def test_replay_and_corruption(self):
        rng = np.random.default_rng(577)
        y = rng.integers(2,size=1600)
        grid = rng.integers(6000,48000,size=(1600,25))
        shared,split = np.full(len(y),5000),np.full(len(y),49000)
        weights = np.tile(rng.dirichlet(np.ones(25),size=8),(2,1))
        common = np.column_stack((shared,split,mix.mixture(y,grid),grid,np.where(y,split,shared)))
        tags,costs = [],[]
        for p in weights:
            paths = np.column_stack((common,mix.mixture(y,grid,p)))
            tags.append([sha(col,"<u2").encode() for col in paths.T])
            costs.append(home.price(y,paths))
        tags,costs = np.array(tags),np.array(costs)
        with patch.object(study.screen,"heads",return_value=(None,shared,split,grid)):
            result = study.replay_one(y,weights,tags,costs)
            self.assertEqual(result.shape,(2,9,3))
            changed = costs.copy()
            changed[15,-1,1] += 1.
            with self.assertRaisesRegex(ValueError,"prefix"):
                study.replay_one(y,weights,tags,changed)
            tags[12,17] = b"bad"
            with self.assertRaisesRegex(ValueError,"digest"):
                study.replay_one(y,weights,tags,costs)

    def test_gate_all_omissions(self):
        self.assertTrue(study.coverage([4.],[5.])["passed"])
        self.assertFalse(study.coverage([np.nextafter(4.,0.)],[5.])["passed"])
        self.assertFalse(study.coverage([2.],[0.])["passed"])
        c = np.full((16,9,87,3),10.)
        c[:,:,[19,21],:] += [1.,2.,5.]
        r = np.tile([1.,2.,4.],(9,2,9,1))
        d = study.analyze(r,c,7200)
        self.assertTrue(d["substantial"])
        np.testing.assert_allclose(d["Private"]["paid_pct"],[8.,10.,2.])
        r[0,0,0,2] = 6
        r[1,0,0,2] = 3
        r[:,0,1:,2] += np.arange(8)
        d = study.analyze(r,c,7200)
        self.assertTrue(d["Private"]["coverage"][0]["passed"])
        self.assertFalse(d["substantial"])
        self.assertFalse(d["Private"]["coverage"][1]["passed"])
        np.testing.assert_allclose(d["Adapt"]["prefixes"][2][0]["panel"]["means"],
                         [(4+i)/200 for i in range(8)])
        doc = json.loads(json.dumps(dict(results=d,paid_bits=7200,work=study.work(),cpu_s=1,elapsed_s=2)))
        self.assertIn("**missed the 80% criterion**",study.render(doc))
        r[1,0,0,2] = 0
        with self.assertRaisesRegex(ValueError,"totals"):
            study.analyze(r,c,7200)
