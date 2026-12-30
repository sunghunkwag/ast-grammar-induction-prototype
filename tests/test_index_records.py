"""Recompute published summaries, input identities, pairing and progress."""

import json
import itertools
from pathlib import Path
from statistics import fmean
import unittest

from weng_hl.index_bench import banks, external, summarize_retention, summarize_transfer
from weng_hl.index_policy import IndexLearner
from weng_hl.index_stress import summarize as summarize_stress
from weng_hl.meta_rollout import summarize

ROOT = Path(__file__).resolve().parents[1] / "results"
BASE = ROOT / "meta_v2"


def read(name):
    return json.loads((BASE / (name + ".json")).read_text(encoding="utf-8"))


class IndexRecords(unittest.TestCase):
    def test_matched_original(self):
        old = json.loads((ROOT / "meta/benchmark.json").read_text(encoding="utf-8"))
        original = read("original")
        self.assertEqual(read("diagnosis")["verified_seed_scores"], 192)
        for a, b in zip(old["runs"], original["runs"], strict=True):
            self.assertEqual(a["seed"], b["seed"])
            for key, scores in b["scores"].items():
                self.assertEqual(a["transfer"][key]["greedy"], scores["greedy"])
                self.assertEqual(a["transfer"][key]["source"]["zero"], scores["v1"])

    def test_inputs_and_reductions(self):
        for name, directory in (("original", None), ("transfer", "fresh"),
                                ("retention", "fresh"), ("confirm-retention", "reserve")):
            report = read(name)
            protocol = report["protocol"]
            sources, targets = banks(ROOT / "meta/tables", BASE / directory if directory else None)
            self.assertEqual(protocol["training"], [d.info() for d in sources.values()])
            self.assertEqual(protocol["evaluation"],
                             {k: dict(rows=len(d.test), sha256=d.digest) for k, d in targets.items()})
            if directory == "reserve":
                _, other = banks(ROOT / "meta/tables", BASE / "fresh")
                for k, d in targets.items():
                    external(other[k], d)
            runs = report["runs"]
            self.assertEqual([r["seed"] for r in runs],
                             list(range(protocol["seed"], protocol["seed"] + protocol["repeats"])))
            if "retention" in name:
                for r in runs:
                    self.assertCountEqual([tuple(x["order"]) for x in r["orders"]],
                                          itertools.permutations(sources))
                    for row in r["orders"]:
                        for result in row["results"].values():
                            self.assertEqual(result["immediate"]["shared"],
                                             result["before_retraining"]["recalled"])
                self.assertEqual(report["summary"], summarize_retention(runs))
            else:
                self.assertEqual(report["summary"], summarize_transfer(runs))
        stress = read("stress")
        self.assertEqual(stress["summary"], summarize_stress(stress["runs"]))

    def test_live_arms(self):
        runs = read("transfer")["runs"]
        arms = ("source", "cold", "greedy")
        for filename in ("unitree-to-go", "go-to-unitree"):
            report = read(filename)
            is_go = report["target"] == "go"
            metric = "win_rate" if is_go else "pass_rate"
            source = report["source"]["domain"]
            audit = report["audit"]
            self.assertEqual(len(audit["rows"]), report["repeat_count"])
            for key in (metric, "utility"):
                self.assertEqual(audit[key], summarize(audit["rows"], key, arms))
            for i, row in enumerate(audit["rows"]):
                self.assertEqual(report["first_training_seed"] + i, runs[i]["seed"])
                self.assertEqual(runs[i]["procedures"][source]["index"],
                                 report["source_weights"][i]["index"])
                self.assertCountEqual(row, arms)
                for data in row.values():
                    if is_go:
                        games = data["games"]
                        self.assertEqual([(g["seed"], g["side"]) for g in games],
                                         [(report["first_scenario"] + i*4 + j, side)
                                          for j in range(4) for side in (1, 2)])
                        self.assertEqual(data[metric], fmean(g["win"] for g in games))
                        self.assertEqual(data["utility"], fmean(g["reward"] for g in games))
                    else:
                        self.assertEqual(data["first_seed"], report["first_scenario"] + i*16)
                        self.assertEqual(len(data["passes"]), 16)
                        self.assertEqual(data[metric], fmean(data["passes"]))
                        self.assertEqual(data["utility"], fmean(data["rewards"]))

    def test_restart_progress(self):
        initial = IndexLearner.load(BASE / "learner.json")
        final = IndexLearner.load(BASE / "online-state.json")
        self.assertEqual(initial.weights, read("train")["weights"])
        self.assertEqual(initial.protected["compression"], final.protected["compression"])
        expected = initial.counts.copy()
        for name in ("online-go", "online-unitree", "online-return"):
            stage = read(name)
            expected[stage["target"]] += sum(r["learned_windows"] for r in stage["rows"])
            self.assertEqual(expected, stage["counts"])
        self.assertEqual(final.counts, expected)
        self.assertEqual(final.updates, 2 * sum(expected.values()))
        self.assertEqual(final.next_seed, stage["next_seed"])
        self.assertEqual(final.weights, stage["weights"])
