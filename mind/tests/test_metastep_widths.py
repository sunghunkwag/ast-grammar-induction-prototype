"""Synthetic public archive checks for the recurrent optimizer's width comparisons."""
import unittest

import numpy as np

from metastep import widths


def blank():
    tag = b"a"*64
    x = dict(widths=np.full((9,26,17,5),[768.,1600.,200.,600.,800.]),
             width_tags=np.full((9,26,16),tag,dtype="S64"))
    a = dict(costs=np.full((16,9,2,268,3),[200.,800.,1600.]),
             hashes=np.full((16,9,2,268),tag,dtype="S64"),
             member_tags=np.full((9,9,16),tag,dtype="S64"))
    return x,a


class StepWidths(unittest.TestCase):
    def test_uniform_prices_and_report(self):
        x,a = blank()
        text = widths.render(x,a)
        self.assertTrue(text.startswith("# "))
        self.assertIn("did not repeat",text)
        self.assertIn("72 / 72",text)
        for name in ("Fixed","Local","Mean","Memoryless"):
            for label in ("1–200","1–25","26–100","101–200"):
                self.assertIn(f"| {name} | {label} | Actual mixture | +0.0000000 |",text)

    def test_primary_links_and_paired_tags(self):
        x,a = blank()
        for col,idx,seed in ((258,3,3),(260,14,6),(261,17,1),(267,24,0),(255,25,0)):
            affected = range(16) if col in (267,255) else (seed,seed+8)
            tag = f"{col:064x}".encode()
            x["width_tags"][1,idx,3] = tag
            if col==258:
                a["member_tags"][1,seed,3] = tag
            x["widths"][1,idx,16] -= [0,5,2,1,2]
            for i in affected:
                for k in ((267,243) if col==267 else (col,)):
                    a["hashes"][i,1,1,k] = tag[::-1]
                    a["costs"][i,1,1,k] -= [2,3,5]
        widths.validate(x,a)
        a["costs"][12,1,1,258,2] -= 1
        with self.assertRaisesRegex(ValueError,"panel drift"):
            widths.validate(x,a)
        a["costs"][4,1,1,258,2] -= 1
        with self.assertRaisesRegex(ValueError,"price mismatch"):
            widths.validate(x,a)

    def test_corrupt_prices_and_hashes(self):
        x,a = blank()
        for key,idx,new in (("widths",(1,0,0,2),-1.),("widths",(3,0,0,3),np.nan),
                            ("widths",(5,3,0,1),1599.),("widths",(0,1,0,0),1.),
                            ("width_tags",(2,7,15),b"b"*64),("width_tags",(2,9,1),b"z"*64)):
            old = x[key][idx]
            x[key][idx] = new
            with self.assertRaises(ValueError):
                widths.validate(x,a)
            x[key][idx] = old
        x["widths"][2,2,5] -= [0,2,0,0,2]
        with self.assertRaisesRegex(ValueError,"price alias"):
            widths.validate(x,a)
        x,a = blank()
        a["hashes"][:,1,1,255] = b"7"*64
        with self.assertRaisesRegex(ValueError,"banks disagree"):
            widths.validate(x,a)

    def test_hindsight_width_is_selected_once(self):
        x,_ = blank()
        c = x["widths"]
        c[5,24,2] = [705,1500,220,500,780]
        c[5,3,2] = [705,1540,170,600,770]
        c[5,3,4] = [695,1480,215,495,770]
        c[5,3,7] = [700,1480,150,590,740]
        c[5,3,16] = [700,1484,186,530,768]
        c[5,24,16] = [710,1503,219,505,779]
        v = widths.metrics(c)
        self.assertEqual(v[5,3,1,1],215/25)
        self.assertEqual(v[5,24,1,1],220/25)
        delta = widths.savings(v)["Fixed"]
        k,n,rows = widths.breakdown(c,delta)
        self.assertEqual(k[5],4)
        self.assertEqual(n[5],0)
        np.testing.assert_allclose(rows[5,1:],[-740/1600,60/1600,20/1600,-660/1600])

    def test_pairing_and_intervals(self):
        v = np.arange(26)[None,:].repeat(9,axis=0)
        gains = widths.savings(v)
        for name,at6 in (("Mean",8),("Memoryless",16),("Fixed",18),("Local",19)):
            self.assertEqual(gains[name].shape,(9,8))
            self.assertEqual(gains[name][8,6],at6)
        self.assertTrue(widths.interval(np.eye(9,8)).endswith(
            "| [+0.1111111, +0.1111111] | [+0.1093750, +0.1250000] | 8"))
        with self.assertRaises(ValueError):
            widths.interval(np.ones((8,9)))
