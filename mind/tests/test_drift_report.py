"""Test grouping, interval axes and disjoint price windows."""
import unittest
from unittest.mock import patch
from tempfile import TemporaryDirectory
from pathlib import Path
from contextlib import nullcontext

import numpy as np

from drift import report,score
from metastep import retention


class Report(unittest.TestCase):
    def test_disjoint(self):
        gap = np.tile([50.,125.,75.],(16,9,1))
        actual = report.windows(gap)
        for w,value in zip(actual,(2.,1.,-.5,.375),strict=True):
            self.assertEqual(w.shape,(16,9))
            np.testing.assert_array_equal(w,value)

    def test_dependence(self):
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

    def test_public_table_smoke(self):
        a = dict(costs=np.tile([200.,800.,1600.],(16,9,2,284,1)),
                 hashes=np.full((16,9,2,284),b"0"*64,dtype="S64"),
                 correct=np.zeros((16,9,2,16,3)),learning=np.ones((9,8,3)),
                 historical_correct=np.zeros((9,8,3)),training=np.zeros((9,8,3)))
        d = score.summarize(a["costs"],a["hashes"])
        d.update(cpu_s=1.,elapsed_s=2.,reused=[],steps_with_wake=44369664,wake=dict(steps=132864),
                 physical={"replay_refits":108})
        text = report.report(d,a)
        self.assertIn("Missed the 2% threshold",text)
        self.assertIn("| Drift | 8.0000000",text)
        self.assertIn("0.000000000%",text)

    def test_retention_gate(self):
        tags = np.full((9,136),b"a"*64,dtype="S64")
        costs = np.ones((9,7,3,16),dtype=np.int64)
        costs[:,:,1:,2:] = 0
        result = retention.analyze(costs,tags[:,:7],tags)
        self.assertEqual(result["checks"],[False,False,True])
        self.assertIn("**missed**",report.retention_report(result))

    def test_both_publication_modes(self):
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
