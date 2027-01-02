"""Synthetic public tables, descriptive intervals and receipt checks for Set."""
from contextlib import nullcontext
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import numpy as np

from metastep import retention
from setread import report,score


def inventory():
    v = (16,9,2)
    a = dict(costs=np.tile([200.,800.,1600.],(*v,299,1)),
             hashes=np.full((*v,299),b"0"*64,dtype="S64"),
             changed=np.zeros((*v,15),int),correct=np.zeros((*v,15,3),int),
             historical_loss=np.full((9,8,3),1024.),historical_correct=np.zeros((9,8,3),int),
             learning=np.ones((9,8,2,13)),trace=np.tile([200.,800.,1600.],(9,136,1)),
             changes=np.ones((9,3),int))
    a["historical_loss"][:,:,1] = 896.
    a["historical_correct"][:,:,1] = 768
    a["learning"][:,:,1,12] = .4375
    a["trace"][:,134] = [175.,700.,1400.]
    a["costs"][:,:,:,291] = [150.,675.,1525.]
    a["correct"][:,:,:,7] = [200,600,800]
    a["changed"][:,:,:,:] = 1
    a["changed"][:,:,:,7] = 0
    a["hashes"][:,:,:,291] = b"1"*64
    return a


class Report(unittest.TestCase):
    def test_pairing(self):
        gap = np.tile(np.arange(9.),(16,1))
        mean,home,panel,omit,wins = report.contrast(gap)
        self.assertEqual(float(mean),4.)
        self.assertEqual(wins,8)
        self.assertEqual(panel,"[+4.0000000, +4.0000000]")
        self.assertNotEqual(home,panel)
        self.assertEqual(omit,"[+3.5000000, +4.5000000]")
        gap[15,8] -= 1
        with self.assertRaises(ValueError):
            report.contrast(gap)

    def test_home_interval(self):
        rows = [{"x":i} for i in range(9)]
        expected = 2.306004135204166*np.sqrt(7.5)/3
        self.assertEqual(report.home_interval({"homes":rows},"x"),
                         f"[{4-expected:+.5f}, {4+expected:+.5f}]")
        with self.assertRaises(ValueError):
            report.home_interval({"homes":rows[:-1]},"x")

    def test_direct_contrasts(self):
        a = inventory()
        text = "\n".join(report.adaptation(a))
        self.assertIn("| Set | 6.0000000 | 6.7500000 | 7.6250000 | 100.0000 | 75.0000 | 50.0000 | 144 |",text)
        for k in score.WINDOWS:
            name = report.method(score.LABELS.index(k))
            for window,value in zip(report.WINDOWS,(2.,1.,-.5,.375),strict=True):
                self.assertIn(f"| {name} | {window} | {value:+.7f} |",text)
        self.assertIn("| 4 | 1024 | 7.0000000 | 7.0000000 | 7.0000000 | 7.0000000 | 9 |",text)
        a["costs"][15,8,1,298,2] += 1.
        with self.assertRaises(ValueError):
            report.adaptation(a)

    def test_full_table(self):
        a = inventory()
        d = score.summarize(a["costs"],a["hashes"])
        d.update(cpu_s=1.,elapsed_s=2.,reused=[],steps_with_wake=44369664,
                 wake=dict(steps=132864),physical={"replay_refits":108})
        text = report.report(d,a)
        self.assertIn("Missed the 2% threshold",text)
        self.assertIn("improved 144 of 144 visits by 10,800.000000 bits",text)
        self.assertIn("Support selected Set in 144 visits",text)
        self.assertIn("| Full | 7.0000000 | 75.0000 | 72 |",text)
        self.assertIn("| 12 | 1.000000000 | 0.437500000 |",text)
        self.assertIn("| 16 | 8 |",text)
        self.assertIn("| Replay refits | 108 |",text)
        for home in report.HOMES:
            self.assertEqual(text.count("| "+home+" |"),2)
        width = 0
        for line in text.splitlines():
            if line.startswith("|"):
                if width:
                    self.assertEqual(width,line.count("|"),line)
                width = line.count("|")
            else:
                width = 0

    def test_retention_gate(self):
        tags = np.full((9,136),b"a"*64,dtype="S64")
        costs = np.ones((9,7,3,16),dtype=np.int64)
        costs[:,:,1:,2:] = 0
        result = retention.analyze(costs,tags[:,:7],tags)
        self.assertEqual(result["checks"],[False,False,True])
        self.assertIn("**missed**",report.retention_report(result))

    def test_publication(self):
        doc = dict(retention=dict(checks=[True,False,True]),files={},cpu_s=1.,elapsed_s=2.)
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
            doc["files"]["new"] = "different"
            with self.assertRaises(ValueError):
                report.publish(False)
