"""Exercise both training objectives without external engine dependencies."""

import argparse
from copy import deepcopy
from pathlib import Path
import unittest
from unittest.mock import patch

import UNIFIED_RSI_EXTENDED as core
from weng_hl import engine, go, inventor, replications


def state(seed):
    return engine.Position(1, (2, 4),
                           ((5, .1, 0, .1, .1, 0), (3, .8, .1, .2, .3, .1)),
                           (4, 44) if seed % 3 else (32, 16), 4 if seed % 3 else 2, 44)


def trace(_, seed, visits, teacher, stride, side=0, rule=None):
    if side:
        return [], dict(seed=seed, side=side, moves_changed=0, black_margin=1.5)
    return [state(seed)] * 2, dict(seed=seed)


def small_run(seed, descendants):
    parser = argparse.ArgumentParser()
    go.add_arguments(parser)
    args = parser.parse_args(["--upstream", ".", "--output", "unused", "--seed", str(seed),
                              "--games", "2", "--pairs", "1", "--width", "2", "--generations",
                              "1", "--inventor-rounds", "2", "--panels", "1"])
    args.select_descendants = descendants
    with patch.object(go, "build"), patch.object(go, "game", side_effect=trace):
        return go.experiment(args, core, Path("."))


class ProtocolTests(unittest.TestCase):
    def test_remove_author_before_scoring_child(self):
        games = [[state(i)] for i in range(4)]
        objective = inventor.descendant_objective(core, [(games, 400)])
        with patch.object(inventor, "revise", return_value={"expression": "fresh"}) as revise, \
                patch.object(inventor, "fitness", return_value=77) as fitness:
            self.assertEqual(objective("compact"), 77)
            revise.assert_called_once_with(core, "compact", "noise",
                                           [(games[0], games[1], 401)], 402)
            fitness.assert_called_once_with(core, "fresh", [(games[2], games[3], 400)])

    def test_disjoint_audit_and_equal_author_control(self):
        a = small_run(100, True)
        b = small_run(300, True)
        self.assertEqual(replications.summarize([b, a])["training_runs"], 2)
        with self.assertRaisesRegex(ValueError, "Repeated game"):
            replications.summarize([a, a])
        panel_seed = a["audit"]["panels"][0]["seed"]
        self.assertGreater(panel_seed, a["inventors"]["final_seed"])
        self.assertEqual(a["record"], {"win": 1, "loss": 1, "unresolved": 0})
        missing = deepcopy(a)
        missing["matches"].pop()
        with self.assertRaisesRegex(ValueError, "match side"):
            replications.summarize([missing])
        overlap = deepcopy(b)
        overlap["audit"]["panels"][0]["seed"] = panel_seed
        with self.assertRaisesRegex(ValueError, "audit search seed"):
            replications.summarize([a, overlap])
        bad = deepcopy(a)
        bad["inventors"]["histories"]["fixed"][0]["author"] = "reward"
        with self.assertRaisesRegex(ValueError, "author or parent"):
            replications.summarize([bad])

    def test_reject_mixed_training_objectives(self):
        with self.assertRaisesRegex(ValueError, "Mismatched upstream or budgets"):
            replications.summarize([small_run(0, False), small_run(400, True)])

    def test_live_control_uses_matched_seeds_and_skips_identical_rules(self):
        report = small_run(100, False)
        r = replications.summarize([report])
        rule = r["runs"][0]["deployed_rule"]
        report["rules"]["inventor_fixed"]["expression"] = rule
        with patch.object(replications, "build"), patch.object(replications, "game",
                                                                side_effect=trace) as run:
            replications.compare_matches([report], r, Path("."), 1)
            run.assert_not_called()
            report["rules"]["inventor_fixed"]["expression"] = "visits + area * 8"
            replications.compare_matches([report], r, Path("."), 1)
            self.assertEqual([(c.args[1], c.args[5]) for c in run.call_args_list],
                             [(106, 1), (106, 2)])
            self.assertEqual(r["comparisons"]["match_wins_vs_fixed"]["ties"], 1)

    def test_recheck_visits_each_new_color_pair_for_both_distinct_rules(self):
        from weng_hl import recheck
        summary = replications.summarize([small_run(100, False), small_run(200, False)])
        for row in summary["runs"]:
            row["fixed_rule"] = row["deployed_rule"]
        summary["runs"][1]["fixed_rule"] = "visits + area * 8"
        with patch.object(recheck, "game", side_effect=trace) as run:
            result = recheck.recheck(summary, Path("."), 1000, 2, 1)
            self.assertEqual([c.args[1] for c in run.call_args_list], [1002]*4 + [1003]*4)
            self.assertEqual([c.args[5] for c in run.call_args_list], [1, 2]*4)
            self.assertEqual(len(result["differing_rules"]), 1)
            self.assertEqual(result["differing_rules"][0]["by_pair"]["ties"], 2)
