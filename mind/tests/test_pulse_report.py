"""Synthetic charges, selector interventions and report reproducibility."""
from contextlib import nullcontext
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import numpy as np

from pulse import capacity, report, score


def inventory():
    shape = (16,9,2)
    costs = np.tile([200.,800.,1600.],(*shape,390,1))
    tags = np.full((*shape,390),b"0"*64,dtype="S64")
    costs[:,:,:,384] = [150.,675.,1525.]
    tags[:,:,:,384] = b"1"*64
    old = np.zeros((*shape,93,3),int)
    old[:,:,:,3] = [100,400,800]
    old[:,:,:,22] = [50,200,400]
    old[:,:,:,35] = [150,600,1200]
    old[:,:,:,48] = [180,720,1440]
    old[:,:,:,61] = [160,640,1280]
    old[:,:,:,74] = [120,480,960]
    old[:,:,:,87] = [140,560,1120]
    a = dict(costs=costs,hashes=tags,correct=np.zeros((*shape,13,3),int),
             trace=np.tile([200.,800.,1600.],(9,136,1)),changes=np.ones((9,3),int),
             bounds=np.full((9,4),1200.))
    for k in ("tags","rules","policy"):
        a[k] = np.full((9,136),b"0"*64,dtype="S64")
    a["correct"][:,:,:,7] = [200,600,800]
    a["trace"][:,134] = [175.,700.,1400.]
    d = dict(labels=list(score.LABELS),pooled=score.charges(costs[:,:,1,:,2]),
             selections=score.menus(costs).tolist(),
             history=dict(capacity=capacity.analyze(a["bounds"],costs[:,:,1,:377,2])),
             duplicate_both=288*388,duplicate_query=144*388,cpu_s=1.,elapsed_s=2.,
             reused=[],steps_with_wake=44369664,wake=dict(steps=132864),
             physical={"historical_segments":72})
    return d,a,old


class Tables(unittest.TestCase):
    def test_choices(self):
        d,a,_ = inventory()
        s = report.summary(d,a)
        self.assertEqual(s["changed"],[144,144,0,144,144,0])
        self.assertEqual(s["rates"][1],[6.,6.75,7.625])
        self.assertAlmostEqual(s["pooled"][1],7500/(1600+score.CHARGE))
        a["costs"][:,:,0,384] = [200.,800.,1600.]
        with self.assertRaisesRegex(ValueError,"menu selection"):
            report.summary(d,a)
        d["selections"] = score.menus(a["costs"]).tolist()
        s = report.summary(d,a)
        self.assertEqual(s["changed"],[0]*6)
        self.assertEqual(s["pooled"][1:], [0.]*6)
        self.assertGreater(s["pooled"][0],0)

    def test_panel_and_omissions(self):
        d,a,_ = inventory()
        q = a["costs"]
        q[:,3,1,384,2] += 100.
        q[8,3,1,384,2] += 90.
        d["pooled"] = score.charges(q[:,:,1,:,2])
        s = report.summary(d,a)
        self.assertAlmostEqual(s["omit"][3][1],7500/(1600+score.CHARGE))
        self.assertAlmostEqual(s["panel"][0][1],(s["seed"][0][1]+s["seed"][8][1])/2)
        self.assertGreater(s["panel"][1][1],s["panel"][0][1])
        self.assertLess(s["home"][3][1],0)
        self.assertEqual(s["home"][3][0],0)

    def test_disjoint_contrasts_and_accuracy(self):
        d,a,old = inventory()
        text = "\n".join(report.adaptation(a,old))
        self.assertIn("| Pulse | 6.0000000 | 6.7500000 | 7.6250000 | 100.0000 | 75.0000 | 50.0000 | 144 |",text)
        self.assertIn("| Set Kernel | 8.0000000 | 8.0000000 | 8.0000000 | 50.0000 | 50.0000 | 50.0000 | 0 |",text)
        self.assertIn("| Edit | 8.0000000 | 8.0000000 | 8.0000000 | 25.0000 | 25.0000 | 25.0000 | 0 |",text)
        self.assertIn("| Align | 8.0000000 | 8.0000000 | 8.0000000 | 75.0000 | 75.0000 | 75.0000 | 0 |",text)
        self.assertIn("| Horizon | 8.0000000 | 8.0000000 | 8.0000000 | 90.0000 | 90.0000 | 90.0000 | 0 |",text)
        self.assertIn("| Factor | 8.0000000 | 8.0000000 | 8.0000000 | 80.0000 | 80.0000 | 80.0000 | 0 |",text)
        self.assertIn("| Parse | 8.0000000 | 8.0000000 | 8.0000000 | 60.0000 | 60.0000 | 60.0000 | 0 |",text)
        self.assertIn("| Lift | 8.0000000 | 8.0000000 | 8.0000000 | 70.0000 | 70.0000 | 70.0000 | 0 |",text)
        self.assertEqual(len({report.method(k) for k in range(284,390)}),106)
        for k in report.CONTROLS:
            for name,value in zip(report.WINDOWS,(2.,1.,-.5,.375),strict=True):
                self.assertIn(f"| {report.method(k)} | {name} | {value:+.7f} |",text)
        self.assertIn("| 4 | 1024 | 7.0000000 | 7.0000000 | 7.0000000 | 7.0000000 | 9 |",text)
        a["costs"][8,0,1,383,2] += 1
        with self.assertRaisesRegex(ValueError,"Panel dependence"):
            report.adaptation(a,old)

    def test_all_tables(self):
        d,a,old = inventory()
        s = report.summary(d,a)
        d["history"]["capacity"]["bounds"][0] = [1.123,2.,3.,0.]
        text = report.report(d,a,s,(d,d,d,d,d,d,d),old)
        for fragment in ("Omit this family","10,800.000000 bits","| 16 | 8 |",
                         "| Historical segments | 72 |","| Weather | 1 | 1 | 1 |",
                         "[complete-policy ceiling](CAPACITY.md) was 1.123000000%"):
            self.assertIn(fragment,text)
        for name in report.HOMES:
            self.assertEqual(text.count("| "+name+" |"),3)
        width = 0
        for line in text.splitlines():
            if line.startswith("|"):
                if width:
                    self.assertEqual(width,line.count("|"),line)
                width = line.count("|")
            else:
                width = 0

    def test_policy_width_and_forecast_digests(self):
        d,a,_ = inventory()
        a["rules"][3,6] = b"x"*64
        a["policy"][3,6] = b"y"*64
        a["policy"][3,8] = b"z"*64
        a["tags"][3,135] = b"s"*64
        text = "\n".join(report.aliases(d,a))
        self.assertIn("| Weather | 3 | 2 | 1 |",text)
        a["rules"] = a["rules"][:,:135]
        with self.assertRaisesRegex(ValueError,"width path"):
            report.aliases(d,a)

    def test_tables_lock_and_hashes(self):
        doc = dict(retention=dict(checks=[True,False,True]),files={},selection={},cpu_s=1.,elapsed_s=2.)
        with TemporaryDirectory() as tmp, patch.object(report,"DEST",Path(tmp)), \
                patch.object(report,"OUT",Path(tmp)/"tables.json"), \
                patch.object(report,"calculate",return_value=(doc,{"TEST":"sample"})), \
                patch.object(report,"lock",return_value=nullcontext()), \
                patch.object(report.signal,"signal") as setup:
            report.publish(True)
            setup.assert_called_once()
            report.publish(False)
            self.assertEqual((Path(tmp)/"TEST.md").read_text(),"sample")
            with self.assertRaises(ValueError):
                report.publish(True)
            doc["selection"]["new"] = "different"
            with self.assertRaises(ValueError):
                report.publish(False)
