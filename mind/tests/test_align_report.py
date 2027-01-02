"""Synthetic charges, selector interventions and report reproducibility."""
from contextlib import nullcontext
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import numpy as np

from align import capacity, report, score


def inventory():
    shape = (16,9,2)
    costs = np.tile([200.,800.,1600.],(*shape,325,1))
    tags = np.full((*shape,325),b"0"*64,dtype="S64")
    costs[:,:,:,319] = [150.,675.,1525.]
    tags[:,:,:,319] = b"1"*64
    old = np.zeros((*shape,28,3),int)
    old[:,:,:,3] = [100,400,800]
    old[:,:,:,22] = [50,200,400]
    counts = np.zeros((9,136,20),int)
    counts[:,:,1] = 1536
    a = dict(costs=costs,hashes=tags,correct=np.zeros((*shape,13,3),int),
             trace=np.tile([200.,800.,1600.],(9,136,1)),changes=np.ones((9,3),int),
             action_counts=counts,bounds=np.full((9,4),1200.))
    for k in ("tags","rules","policy"):
        a[k] = np.full((9,136),b"0"*64,dtype="S64")
    a["correct"][:,:,:,7] = [200,600,800]
    a["trace"][:,134] = [175.,700.,1400.]
    d = dict(labels=list(score.LABELS),pooled=score.charges(costs[:,:,1,:,2]),
             selections=score.menus(costs).tolist(),
             history=dict(capacity=capacity.analyze(a["bounds"],costs[:,:,1,:312,2])),
             duplicate_both=288*323,duplicate_query=144*323,cpu_s=1.,elapsed_s=2.,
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
        a["costs"][:,:,0,319] = [200.,800.,1600.]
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
        q[:,3,1,319,2] += 100.
        q[8,3,1,319,2] += 90.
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
        self.assertIn("| Align | 6.0000000 | 6.7500000 | 7.6250000 | 100.0000 | 75.0000 | 50.0000 | 144 |",text)
        self.assertIn("| Set Kernel | 8.0000000 | 8.0000000 | 8.0000000 | 50.0000 | 50.0000 | 50.0000 | 0 |",text)
        self.assertIn("| Edit | 8.0000000 | 8.0000000 | 8.0000000 | 25.0000 | 25.0000 | 25.0000 | 0 |",text)
        for k in report.CONTROLS:
            for name,value in zip(report.WINDOWS,(2.,1.,-.5,.375),strict=True):
                self.assertIn(f"| {report.method(k)} | {name} | {value:+.7f} |",text)
        self.assertIn("| 4 | 1024 | 7.0000000 | 7.0000000 | 7.0000000 | 7.0000000 | 9 |",text)
        a["costs"][8,0,1,317,2] += 1
        with self.assertRaisesRegex(ValueError,"Panel dependence"):
            report.adaptation(a,old)

    def test_all_tables(self):
        d,a,old = inventory()
        s = report.summary(d,a)
        text = report.report(d,a,s,(d,d),old)
        for fragment in ("Omit this family","10,800.000000 bits","| 16 | 8 |",
                         "| Historical segments | 72 |","| Weather | 1 | 1 | 1 | 1 |",
                         "| Total | — | — | 110,592 | 13,824 | 13,824 | 13,824 | 13,824 | 13,824 |"):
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

    def test_action_selections_and_forecasts(self):
        d,a,_ = inventory()
        a["action_counts"][3,6,1] = 0
        a["action_counts"][3,6,19] = 1536
        a["rules"][3,6] = b"x"*64
        a["policy"][3,6] = b"y"*64
        text = "\n".join(report.aliases(d,a))
        self.assertIn("| Weather | 2 | 2 | 1 | 2 |",text)
        self.assertIn("| 19 | 112 | 224 | 1,536 | 0 | 0 | 0 | 0 | 0 |",text)
        a["action_counts"][0,2,0] += 1
        with self.assertRaisesRegex(ValueError,"action histogram"):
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
