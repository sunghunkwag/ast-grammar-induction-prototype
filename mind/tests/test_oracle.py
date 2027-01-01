"""Counterfactual hiring is calculated after voting in the trusted judge."""
from copy import deepcopy
import math
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from judge.oracle import DONORS, SEEDS, WIDTH, TraceSession, _costs, quantize, totals, verify_jobs
from judge.referee import ProtocolError, Session


class OracleTests(unittest.TestCase):
    def test_wire_rounding_bounds_and_invalid_values(self):
        self.assertEqual(quantize(0.0), 1)
        self.assertEqual(quantize(1.0), 65535)
        self.assertEqual(quantize(0.5), 32768)
        self.assertEqual(quantize(128.5 / 65536), 129)
        for number in (math.nan, -0.1, 1.1):
            with self.assertRaises(ProtocolError):
                quantize(number)

    def test_hindsight_selects_best_per_bit_and_pays_full_tariff(self):
        votes = (8192, 49152)
        zero = _costs(0, 32768, votes)
        one = _costs(1, 32768, votes)
        self.assertEqual(zero[0], 1)
        self.assertEqual(one[0], 1)
        self.assertAlmostEqual(zero[1], -math.log2(0.875))
        self.assertAlmostEqual(one[1], -math.log2(0.75))
        rows = [dict(bytes=1, program_bits=128, steps=16, raw_bits=10, charged_bits=138 + 16/65536,
                     oracle_raw_bits=9, oracle_charged_bits=137 + 16/65536)]
        summary = totals(rows)
        self.assertAlmostEqual(summary["raw_ceiling_pct"], 10)
        self.assertAlmostEqual(summary["charged_ceiling_pct"], 100 / (138 + 16/65536))

    def test_independent_comparison_fails_on_missing_rows_state_or_cost(self):
        rows = [dict(world=d, seed=s, raw_bits=1234.0, charged_bits=2258.5, bytes=256,
                     steps=32768, program_bits=1024, oracle_raw_bits=1100.0,
                     oracle_charged_bits=2124.5) for s in SEEDS for d in DONORS]
        report = dict(rows=rows, total=totals(rows), state_sha256={str(s): str(s) for s in SEEDS})
        jobs = [dict(seed=s, mode="shared", generation=1, state_sha256=str(s),
                     rows=deepcopy([r for r in rows if r["seed"] == s])) for s in SEEDS]
        self.assertEqual(verify_jobs(report, jobs)["matched_rows"], 144)
        for invalid in (jobs[:-1], jobs + jobs[:1]):
            with self.assertRaises(ValueError):
                verify_jobs(report, invalid)
        jobs[1]["rows"][3]["charged_bits"] += 1
        with self.assertRaisesRegex(ValueError, "Mixture mismatch"):
            verify_jobs(report, jobs)
        jobs[0]["state_sha256"] = "wrong"
        with self.assertRaisesRegex(ValueError, "states differ"):
            verify_jobs(report, jobs)

    @unittest.skipUnless(all((ROOT / name).is_file() for name in
                             ("build/trace", "build/learner", "worlds/data/00.bin")),
                         "Build both native binaries and fetch donors for the trace test")
    def test_native_observer_preserves_the_entire_trajectory(self):
        data = (ROOT / "worlds/data/00.bin").read_bytes()[:80]
        with Session(ROOT / "build/learner", 1, WIDTH) as ordinary:
            ordinary.configure(0)
            reference = ordinary.score(data, 0)
            state = ordinary.snapshot()
        with TraceSession(ROOT / "build/trace", 1, WIDTH) as traced:
            traced.configure(0)
            measured = traced.score(data, 0)
            self.assertEqual(state, traced.snapshot())
        for field, value in reference.items():
            self.assertEqual(value, measured[field])
        self.assertLess(measured["oracle_charged_bits"], measured["charged_bits"])


if __name__ == "__main__":
    unittest.main()
