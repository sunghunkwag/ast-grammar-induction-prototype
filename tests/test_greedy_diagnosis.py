"""Validate the v1 replay and interventions independently of benchmark results."""

import json
from pathlib import Path
import unittest

from weng_hl.greedy_diagnosis import POLICIES, _seed_result, metrics, neutral_gap, replay
from weng_hl.meta import FEATURES
from weng_hl.meta_tasks import Domain


class GreedyDiagnosisTests(unittest.TestCase):
    def test_neutral_gap_matches_linear_policy(self):
        weights = [i / 7 for i in range(len(FEATURES))]
        w = dict(zip(FEATURES, weights))
        for t in range(1, 16):
            expected = w["tried"] + w["share"]/t + w["confidence"]/3 + t/16*w["late_tried"]
            self.assertAlmostEqual(neutral_gap(weights, t), expected)
        with self.assertRaises(ValueError):
            neutral_gap(weights, 16)

    def test_only_the_intended_half_changes(self):
        # A tried bonus holds v1 on its first action. Every repeated pull
        # receives the same reward, so empirical ties reflect only observed arms.
        weights = [int(name == "tried") for name in FEATURES]
        rows = [{"values": [.5] * 8}] * 16
        traces = {p: replay(rows, range(8), 99, weights, p)[0] for p in POLICIES}
        prefix = traces["greedy"][:8]
        self.assertEqual(set(prefix), set(range(8)))
        self.assertEqual(traces["unseen_then_v1"][:8], prefix)
        self.assertEqual(len(set(traces["v1"])), 1)
        for name in ("v1_then_empirical", "v1_then_seen_only"):
            self.assertEqual(traces[name], traces["v1"])
        stats = metrics(traces["greedy"], [.5] * 16)
        self.assertEqual((stats["first_repeat"], stats["last_new"], stats["new_last"]),
                         (9, 8, 0))

    def test_replay_exact_and_detect_changed_score(self):
        root = Path(__file__).resolve().parents[1] / "results" / "meta"
        benchmark = json.loads((root / "benchmark.json").read_text(encoding="utf-8"))
        target = Domain.read(root / "tables" / "go.json")
        direction = "compression->go"
        run = benchmark["runs"][0]
        probes = benchmark["protocol"]["probe_episodes"]
        result = _seed_result(target, run, direction, probes)
        self.assertEqual(result["v1"]["first"], result["v1_then_empirical"]["first"])
        self.assertEqual(result["greedy"]["first"], result["unseen_then_v1"]["first"])
        run["transfer"][direction]["greedy"] = -1
        with self.assertRaisesRegex(ValueError, "Failed to reproduce"):
            _seed_result(target, run, direction, probes)
