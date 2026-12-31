"""Check source identities, downstream controls and release arithmetic."""

from hashlib import sha256
from importlib.util import find_spec
import json
from pathlib import Path
from statistics import fmean
import unittest

from weng_hl import successor_bench as bench
from weng_hl import successor_live as live
from weng_hl import successor_replication as again
from weng_hl.index_bench import banks
from weng_hl.meta_rollout import summarize
from weng_hl.meta_tasks import stream
from weng_hl.successor import CENTER, Program, ProgramSession

PROJECT = Path(__file__).resolve().parents[1]
ROOT = PROJECT / "results/successor"


def read(name):
    return json.loads((ROOT / (name + ".json")).read_bytes())


class SuccessionRecords(unittest.TestCase):
    def test_frozen_hashes(self):
        for manifest in ("inputs.sha256", "replication.sha256"):
            for line in (ROOT / manifest).read_text().splitlines():
                digest, path = line.split()
                self.assertEqual(sha256((PROJECT / path).read_bytes()).hexdigest(), digest)

    def test_controls_and_aggregation(self):
        runs, hashes = bench.frozen(ROOT / "families")
        dev = read("development")
        self.assertEqual(dev["models"], hashes)
        self.assertEqual(dev["summary"], bench.summarize(dev["runs"]))
        audit = read("confirmation")
        hashes["long"] = bench.attach_long(runs, ROOT / "long")
        self.assertEqual(audit["models"], hashes)
        _, targets = banks(PROJECT / bench.TRAINING, ROOT / "bank")
        self.assertEqual(audit["evaluation"], {k: v.digest for k, v in targets.items()})
        columns = audit["columns"]
        self.assertEqual(len(set(columns)), len(columns))
        for row in audit["runs"]:
            row["directions"] = {k: dict(zip(columns, v, strict=True))
                                 for k, v in row["directions"].items()}
        self.assertEqual(audit["summary"], bench.summarize(audit["runs"]))
        self.assertEqual(audit["progress"], bench.progress(audit["summary"]))
        self.assertEqual(audit["runs"][0], bench.evaluate((runs[0], targets, audit["probes"])))

    def test_deep_search_decision_log(self):
        for name in bench.DOMAINS:
            for record in read("long/" + name)["runs"]:
                for study in record["families"].values():
                    prev, incumbent = study["initial"], list(CENTER)
                    for i, h in enumerate(study["history"], 1):
                        self.assertEqual(i, h["generation"])
                        if h["accepted"]:
                            self.assertGreater(h["utility"], prev)
                            self.assertGreaterEqual(h["wins"], 3)
                            incumbent = h["draft"]
                        else:
                            self.assertEqual(h["utility"], prev)
                        self.assertEqual(incumbent, h["genes"])
                        prev = h["utility"]

    @unittest.skipUnless(find_spec("numpy"), "Exhaustive grid verification needs NumPy")
    def test_branching_grid_matches_standard_sequential_sessions(self):
        from weng_hl import successor_ceiling as grid
        _, targets = banks(PROJECT / bench.TRAINING, ROOT / "bank")
        ceiling = read("ceiling")
        numeric = {k: grid.np.array(v) for k, v in ceiling["means"].items()}
        recalculated = grid.diagnostic(numeric)
        self.assertEqual(ceiling["diagnostic"], json.loads(json.dumps(recalculated)))
        for d in targets.values():
            for i in range(2):
                seed = stream("audit", 95100, d.name, i)
                values = grid.vector(d, seed)
                for j in range(0, len(values), 23):
                    self.assertAlmostEqual(d.episode(Program(grid.GRID[j]), seed), values[j])
        confirm = read("confirmation")["summary"]["means"]
        for direction, row in confirm.items():
            target = direction.split("->")[1]
            self.assertAlmostEqual(numeric[target][grid.GRID.index(CENTER)], row["fixed65"])

    def test_no_single_coordinate_robust_improvement_and_omitted_domain(self):
        data = read("ceiling")["means"]
        _, values = again.objectives(data)
        single = [score for k, score in values.items()
                  if sum(x != y for x, y in zip(k, CENTER, strict=True)) == 1]
        self.assertEqual(len(single), 24)
        self.assertLess(max(single), 0.)
        self.assertGreater(max(values.values()), 0.)
        for name in bench.DOMAINS:
            changed = dict(data)
            changed[name] = [1.] * len(again.GRID)
            self.assertEqual(again.objectives(data, name), again.objectives(changed, name))

    def test_live_pairing_and_success_rates(self):
        frozen, hashes = bench.frozen(ROOT / "families")
        for name in ("unitree", "go"):
            test = read("live-" + name)
            self.assertEqual(test["models"], hashes)
            expected = [live.programs(x[test["source"]]) for x in frozen[:16]]
            self.assertEqual(test["procedures"], json.loads(json.dumps(expected)))
            result = test["audit"]
            metric = "pass_rate" if name == "unitree" else "win_rate"
            for field in (metric, "utility"):
                self.assertEqual(result[field], summarize(result["rows"], field, live.ARMS))
            for i, row in enumerate(result["rows"]):
                for arm, series in row.items():
                    if name == "go":
                        self.assertEqual([(g["seed"], g["side"]) for g in series["games"]],
                                         [(test["start"] + i*4 + j, s)
                                          for j in range(4) for s in (1, 2)])
                        rate = fmean(g["win"] for g in series["games"])
                    else:
                        start = test["start"] + i*16
                        self.assertEqual(series["first_seed"], start)
                        from weng_hl.meta_rollout import deck, meta_pen
                        slots = deck(meta_pen.ACTIONS, start)
                        policy = ProgramSession(test["procedures"][i]["programs"][arm],
                                                8, 16, stream("pen", start))
                        for choice, reward in zip(series["chosen"], series["rewards"], strict=True):
                            self.assertEqual(slots[policy.choose()], choice)
                            policy.observe(reward)
                        rate = fmean(series["passes"])
                    self.assertEqual(rate, series[metric])

    def test_replication_freeze_and_summary(self):
        targets = again.validate_bank(ROOT / "replication")
        study = read("ceiling")
        avg, robust = again.objectives(study["means"])
        for name in ("frozen", "joint"):
            rules = read(name)
            self.assertEqual(list(max(avg, key=avg.get)), rules["average"])
            self.assertEqual(list(max(robust, key=robust.get)), rules["robust"])
            self.assertEqual(sha256((ROOT / "ceiling.json").read_bytes()).hexdigest(),
                             rules["source_grid"])
            for target in bench.DOMAINS:
                _, gap = again.objectives(study["means"], target)
                self.assertEqual(list(max(gap, key=gap.get)), rules["omitted"][target])
            result = read("audit-" + name)
            self.assertEqual(result["models"], sha256((ROOT / (name+".json")).read_bytes()).hexdigest())
            self.assertEqual(result["evaluation"], {k: d.digest for k, d in targets.items()})
            self.assertEqual(result["summary"], again.summarize(result["runs"]))
            self.assertEqual(result["runs"][0],
                             again.evaluate((targets, rules, rules["runs"][0], result["probes"])))
