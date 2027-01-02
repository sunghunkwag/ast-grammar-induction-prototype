"""Synthetic public-only checks of held-out and donor retention accounting."""
from contextlib import nullcontext
from fractions import Fraction
import json
import unittest
from unittest.mock import patch

import numpy as np

from featurefit import retention as r


def inputs():
    policy = np.array([[f"{136*w+i:064x}" for i in range(136)] for w in range(9)],dtype="S64")
    indices = [1<<i for i in range(8)]+[m for m in range(1,256) if bin(m).count("1")%2==0]
    masks = (3,15,63,255,12,48,192)
    tags = policy[:,[indices.index(m) for m in masks]]
    prices = np.zeros((9,7,3,16),dtype=np.int64)
    for i,cost in enumerate((8,7,6,5,9,10,11)):
        prices[:,i,0] = cost*128*r.SCALE
        prices[:,i,1,:2] = cost*128*r.SCALE
        prices[:,i,2,:2] = 8*128*r.SCALE
    return prices,tags,policy


class FeatureRetention(unittest.TestCase):
    def test_round_masks_and_all_bits(self):
        results = r.analyze(*inputs())
        self.assertEqual(results["checks"],[True]*3)
        self.assertTrue(results["passed"])
        self.assertEqual(results["distinct"],63)
        self.assertEqual(results["segments"],[16,2,2])
        self.assertEqual(results["masks"],[3,15,63,255,12,48,192])
        self.assertEqual(np.shape(results["units"]),(9,7,3))
        for k in (0,1):
            for row,values in zip(results["metrics"][k],([8,8,8,0,0],[7,9,8,2,1],
                                                       [6,10,8,4,2],[5,11,8,6,3]),strict=True):
                self.assertEqual(row["mean"],values)
                self.assertEqual(row["omit"],[values]*9)
            self.assertEqual(results["changes"][k]["mean"],[1,1,1])
        self.assertEqual(results["changes"][2]["mean"],[0,0,0])

    def test_one_integer_unit_matters_for_exact_decisions(self):
        p,t,m = inputs()
        p[:,6,:2] = p[:,3,:2]
        p[:,6,0,15] += 1
        p[:,6,1,1] += 1
        self.assertTrue(r.analyze(p,t,m)["passed"])
        p[1:,6,0,15] -= 1
        p[0,0,2,1] += 1
        p[1,0,2,1] -= 1
        a = r.analyze(p,t,m)
        self.assertEqual(a["checks"],[False,True,False])
        self.assertFalse(a["passed"])
        self.assertEqual(Fraction(a["exact_rates"][0][3][0][3]),Fraction(1,16*128*r.SCALE))
        self.assertEqual(Fraction(a["exact_rates"][0][3][1][3]),Fraction(1,2*128*r.SCALE))
        self.assertEqual(a["metrics"][0][3]["omit"][0][3],0)
        self.assertLess(a["metrics"][2][3]["omit"][0][4],0)

    def test_policy_index_and_duplicate_map_validation(self):
        p,t,m = inputs()
        t[0,1] = t[0,0]
        with self.assertRaisesRegex(ValueError,"policy drift"):
            r.analyze(p,t,m)
        m[0,r.INDEX.index(15)] = t[0,1]
        with self.assertRaisesRegex(ValueError,"Identical map price drift"):
            r.analyze(p,t,m)
        p[0,1] = p[0,0]
        self.assertEqual(r.analyze(p,t,m)["distinct"],62)

    def test_inventory_and_excluded_padding(self):
        p,t,m = inputs()
        for malformed in (p.astype(float),p[:,:6],p[:,:,:,:15]):
            with self.assertRaisesRegex(ValueError,"price inventory"):
                r.analyze(malformed,t,m)
        for k,slot,invalid in ((0,15,0),(0,1,1024*7*r.SCALE+1),(1,2,1),(2,15,-1)):
            damaged = p.copy()
            damaged[2,0,k,slot] = invalid
            with self.assertRaisesRegex(ValueError,"padding"):
                r.analyze(damaged,t,m)
        with self.assertRaisesRegex(ValueError,"digest inventory"):
            r.analyze(p,t.astype("S63"),m)

    def test_public_inputs_and_receipts(self):
        p,t,m = inputs()
        files = {"featurefit/results/paths.npz":"primary","featurefit/results/diagnostic.npz":"archive"}
        texts = {"summary.json":json.dumps({"evidence":{"paths.npz":"primary"}}),
                 "diagnostic.json":json.dumps({"sha256":"archive"})}
        data = {"paths.npz":{"policy":m},"diagnostic.npz":{"retention":p,"retention_tags":t}}
        with patch.object(r,"pin",return_value=files), \
             patch.object(r.Path,"read_text",lambda path:texts[path.name]), \
             patch.object(r.np,"load",lambda path,allow_pickle:nullcontext(data[path.name])):
            d = json.loads(json.dumps(r.calculate(),allow_nan=False))
            texts["diagnostic.json"] = json.dumps({"sha256":"wrong"})
            with self.assertRaisesRegex(ValueError,"Diagnostic digest"):
                r.calculate()
        text = r.render(d)
        for label in ("met the historical","Omit Weather","Excluded last pair · R4",
                      "1,290,240","1,024 bits","R3 → R4","Donor first pair"):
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
