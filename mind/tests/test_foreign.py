"""Reprice the development-only sponsor ceiling and check eligibility."""
import csv
import json
from pathlib import Path
import unittest

from compare import digest
from judge.foreign import analyze


class ForeignCredit(unittest.TestCase):
    def setUp(self):
        path = Path("results/foreign.csv")
        self.saved = json.loads(Path("results/foreign.json").read_text())
        self.assertEqual(self.saved["csv_sha256"],digest(path))
        with path.open() as f:
            self.rows = [{k:(float(v) if k in ("charged_bits","raw_bits") else int(v))
                          for k,v in r.items()} for r in csv.DictReader(f)]

    def test_home_only_hindsight_accounting(self):
        result = analyze(self.rows)
        for key,value in result.items():
            self.assertEqual(value,self.saved[key])
        self.assertEqual(result["trajectories"],720)
        self.assertLessEqual(result["oracle_charged_bits"],result["ordinary_charged_bits"])
        self.assertEqual(result["all_diagnostic_steps"],5*result["steps_per_selected_arm"])
        self.assertEqual(result["dense_child_bits"],16512)
        self.assertEqual(result["ordinary_charged_bits"],
                         json.loads(Path("results/oracle.json").read_text())["total"]["charged_bits"])

    def test_no_future_parent_or_missing_control(self):
        for bad in (self.rows[1:],self.rows+[self.rows[0]],
                    [dict(self.rows[0],donor=0)]+self.rows[1:],
                    [dict(self.rows[0],steps=0)]+self.rows[1:]):
            with self.assertRaises(ValueError):
                analyze(bad)


if __name__ == "__main__":
    unittest.main()
