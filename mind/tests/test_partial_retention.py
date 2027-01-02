"""All historical prices and policy digests in these checks are synthetic."""
from fractions import Fraction
from hashlib import sha256
import json
import unittest
from unittest.mock import patch

import numpy as np

from partial import retention as r


def inputs():
    # The four pairs prefer different weights. One informative cell per
    # width makes a separate scalar reconstruction of the fits sufficient.
    t = np.zeros((9,8,16,36,17),dtype=np.int64)
    penalties = np.arange(17)
    targets = [2,2,8,8,10,10,16,16]
    for i,goal in enumerate(targets):
        t[:,i,:,0] = (penalties-goal)**2*r.SCALE
    p = np.full((9,136),b"unused",dtype="S64")
    for mask in (3,15,63,255,12,48,192):
        wanted = [x for i,x in enumerate(targets) if mask>>i & 1]
        k = min(range(17),key=lambda x:8*64*sum((x-y)**2 for y in wanted)+len(wanted)*(x-8)**2)
        tag = sha256(bytes([k]+[8]*35)*16).hexdigest()
        p[:,r.INDEX.index(mask)] = tag
    return t,p


class Retention(unittest.TestCase):
    def test_width_denominators_and_equal_weight(self):
        n = [(1024//w-1)*w for w in range(2,18)]
        self.assertEqual(tuple(n),r.LENGTHS)
        totals = [k*2*r.SCALE for k in n]
        self.assertEqual(r.rate(totals,2),8)
        totals[0] = 0
        self.assertEqual(r.rate(totals,2),Fraction(15,2))
        self.assertEqual(r.rate(totals,16),Fraction(15,16))

    def test_ties_and_scaled_penalty(self):
        donors = np.zeros((8,16,36,17),dtype=np.int64)
        donors[0,0,0,8] = 32768
        self.assertEqual(r.fit(donors,3,2)[0,0],7)
        donors[0,0,0,8] -= 1
        self.assertEqual(r.fit(donors,3,2)[0,0],8)
        self.assertEqual(r.fit(donors,3,1)[0,0],7)

    def test_exact_criterion_and_omissions(self):
        x = np.zeros((9,3,5),dtype=object)
        x[:,0,3] = Fraction(1,2**90)
        x[:,1,3] = Fraction(1,2**94)
        self.assertEqual(r.criterion(x),[True,True,True])
        x[1:,0,3] = 0
        x[0,2,4] = Fraction(1,2**80)
        x[1,2,4] = -Fraction(1,2**83)
        self.assertEqual(r.criterion(x),[False,True,False])

    def test_destination_exclusion_and_reset_sets(self):
        t,p = inputs()
        before,a = r.reconstruct(t,p,2)
        t[2,0,:,0] += 100*r.SCALE
        t[2,3,:,0] += 30*r.SCALE
        t[2,7,:,0] += 70*r.SCALE
        after,b = r.reconstruct(t,p,2)
        self.assertEqual(a,b)
        np.testing.assert_array_equal(after[:,0],before[:,0])
        np.testing.assert_array_equal(after[:,1]-before[:,1],100*r.SCALE)
        np.testing.assert_array_equal(after[:,2]-before[:,2],70*r.SCALE)

    def test_detect_unbound_inputs(self):
        t,p = inputs()
        p[8,r.INDEX.index(192)] = b"corrupt"
        with self.assertRaisesRegex(ValueError,"policy drift"):
            r.analyze(t,p)
        t[0,0,0,0,0] = -1
        with self.assertRaisesRegex(ValueError,"price inventory"):
            r.analyze(t,p)

    def test_nonzero_penalty_effect_in_bits(self):
        # A tiny per-segment price difference shifts R4 from an even blend
        # to the next lower grid point only with constant regularization.
        t = np.zeros((9,8,16,36,17),dtype=np.int64)
        t[:,:,:,0,8] = 512
        tag = sha256(bytes([8])*576).hexdigest()
        a = r.analyze(t,np.full((9,136),tag,dtype="S64"))
        for i in range(3):
            self.assertEqual(a["penalty_bits"][i]["mean"],[512/r.SCALE]*3)
            self.assertGreater(a["penalty"][i]["mean"][0],0)

    def test_full_study_and_report(self):
        t,p = inputs()
        a = r.analyze(t,p)
        self.assertEqual(a["checks"],[True,True,True])
        self.assertTrue(a["passed"])
        self.assertEqual(np.shape(a["units"]),(9,10,3,16))
        self.assertEqual(a["volume"],[2,4,6,8,2,2,2,1,1,1])
        # The first and last fits are exact on their own targets.
        self.assertEqual(a["metrics"][0][0]["mean"],[0.]*5)
        self.assertEqual(a["metrics"][2][3]["mean"][1],0.)
        self.assertGreater(a["metrics"][0][3]["mean"][3],0)
        self.assertLess(a["metrics"][0][3]["mean"][4],0)
        for i in range(3):
            w = np.asarray(a["units"])[:,:,:,0]
            self.assertEqual(a["penalty_bits"][i]["mean"][0],
                             (w[0,3,i]-w[0,7,i])/((16 if i==0 else 2)*r.SCALE))
            full,constant = a["metrics"][i][3:]
            effects = a["penalty"][i]["mean"]
            self.assertAlmostEqual(effects[0],full["mean"][0]-constant["mean"][0])
            for j in (1,2):
                self.assertAlmostEqual(effects[j],constant["mean"][j+2]-full["mean"][j+2])
        d = json.loads(json.dumps(dict(analysis=a,files={},cpu_s=2,elapsed_s=3),allow_nan=False))
        text = r.render(d)
        for label in ("met the historical","Omit Weather","Excluded last pair · R4",
                      "881,280","R4 constant penalty","Donor first pair"):
            self.assertIn(label,text)
        with patch.object(r,"OUT") as receipt, patch.object(r,"REPORT") as report, \
             patch.object(r,"calculate",return_value=d):
            receipt.read_text.return_value = json.dumps(d)
            report.read_text.return_value = text
            self.assertEqual(r.verify(),d)
            report.read_text.return_value += "drift"
            with self.assertRaisesRegex(ValueError,"report drift"):
                r.verify()
            report.write_text.assert_not_called()
            receipt.write_text.assert_not_called()
