"""Offline consistency checks for the committed experiment and trained state."""

import json
from pathlib import Path
from statistics import fmean
import unittest

from weng_hl.meta import Learner
from weng_hl.meta_bench import aggregate
from weng_hl.meta_tasks import Domain
from weng_hl.meta_rollout import ARMS, summarize


ROOT = Path(__file__).resolve().parents[1] / "results" / "meta"


def read(name):
    return json.loads((ROOT / (name + ".json")).read_text(encoding="utf-8"))


class RecordTests(unittest.TestCase):
    def test_aggregates_and_input_identity(self):
        report = read("benchmark")
        self.assertEqual(report["summary"], aggregate(report["runs"]))
        for table in report["domains"]:
            domain = Domain.read(ROOT / "tables" / (table["domain"] + ".json"))
            self.assertEqual(table, domain.info())
        self.assertEqual(len(report["runs"]), 16)

    def test_source_procedures_and_live_pairing(self):
        training = read("benchmark")["runs"]
        for name in ("go-to-unitree", "unitree-to-go"):
            live = read(name)
            source = live["source"]["domain"]
            metric = "pass_rate" if live["target"] == "unitree" else "win_rate"
            audit = live["audit"]
            self.assertEqual(audit[metric], summarize(audit["rows"], metric))
            self.assertEqual(audit["utility"], summarize(audit["rows"], "utility"))
            for i, row in enumerate(audit["rows"]):
                self.assertEqual(live["source_weights"][i]["source"],
                                 training[i]["source_weights"][source])
                for arm in ARMS:
                    data = row[arm]
                    if metric == "pass_rate":
                        self.assertEqual(data["first_seed"], live["first_scenario"] + 16*i)
                        self.assertEqual(len(data["passes"]), 16)
                        self.assertEqual(data[metric], fmean(data["passes"]))
                        self.assertEqual(data["utility"], fmean(data["rewards"]))
                    else:
                        pairs = [(g["seed"], g["side"]) for g in data["games"]]
                        self.assertEqual(pairs, [(live["first_scenario"] + 4*i + j, side)
                                                 for j in range(4) for side in (1, 2)])
                        self.assertEqual(data[metric], fmean(g["win"] for g in data["games"]))
                        self.assertEqual(data["utility"], fmean(g["reward"] for g in data["games"]))

    def test_reusable_state_matches_last_live_update(self):
        model = Learner.load(ROOT / "learner.json")
        last = read("online-return")
        self.assertEqual(model.weights, last["weights"])
        self.assertEqual(model.next_seed, last["next_seed"])
        self.assertEqual(model.counts, last["counts"])
        self.assertEqual(model.updates, 32 * sum(model.counts.values()))
        self.assertEqual(model.updates, last["rows"][-1]["updates"])
        self.assertEqual(set(model.memory), {"go", "unitree", "compression"})

    def test_unshifted_reference_matches_live_scenarios(self):
        original = read("unitree-original")
        live = read("go-to-unitree")
        rows = original["rows"]
        self.assertEqual(len(rows), live["repeat_count"] * 16)
        self.assertEqual(original["passes"], sum(row["passed"] for row in rows))
        self.assertEqual([r["seed"] for r in rows],
                         list(range(live["first_scenario"], live["first_scenario"] + len(rows))))
        matches = 0
        for row in live["audit"]["rows"]:
            for arm in ARMS:
                data = row[arm]
                for i, choice in enumerate(data["chosen"]):
                    if choice == 5:
                        index = data["first_seed"] + i - live["first_scenario"]
                        self.assertEqual(data["rewards"][i], rows[index]["reward"])
                        matches += 1
        self.assertGreater(matches, 0)
