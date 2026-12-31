"""Mechanism checks for the repeated editor experiments."""

from dataclasses import replace
from pathlib import Path
import unittest

from weng_hl import successor as lab
from weng_hl.index_policy import IndexLearner
from weng_hl.meta_tasks import Domain
from weng_hl.successor_depth import evolve

ROOT = Path(__file__).resolve().parents[1]
GO = Domain.read(ROOT / "results/meta/tables/go.json")


class SuccessorTests(unittest.TestCase):
    def test_center_matches_fixed_policy_with_identical_streams(self):
        fixed = IndexLearner(weights=[.65, 0.])
        program = lab.Program(lab.CENTER)
        for seed in range(10):
            self.assertEqual(GO.audit(fixed, seed, 8), GO.audit(program, seed, 8))
        with self.assertRaises(ValueError):
            lab.ProgramSession((0, 0, 0, -1), 8, 16, 1)
        with self.assertRaises(ValueError):
            lab.expression(("noise", "credit", "unbounded", "novel"))

    def test_only_chosen_values_are_read_and_replay_is_cached(self):
        class Rewards:
            calls = 0

            def __len__(self):
                return 12

            def __getitem__(self, index):
                self.calls += 1
                return index / 12

        values = Rewards()
        rows = [dict(values=values) for _ in range(20)]
        score = lab.evaluator(rows, 45, 3)
        self.assertEqual(values.calls, 0)
        self.assertEqual(score(lab.CENTER), score(lab.CENTER))
        self.assertEqual(values.calls, 48)
        score(lab.REFERENCE)
        self.assertEqual(values.calls, 96)

    def test_shuffling_preserves_scenarios_and_action_subsets(self):
        a = lab.sample(GO.train, 6, 8)
        b = lab.sample(GO.train, 6, 8, shuffle=True)
        self.assertNotEqual(a, b)
        for (sa, task), (sb, control) in zip(a, b, strict=True):
            self.assertEqual(sa, sb)
            for (x, deck), (y, permutation) in zip(task, control, strict=True):
                self.assertIs(x, y)
                self.assertCountEqual(permutation, deck)

    def test_self_edit_changes_next_writer_with_equal_queries(self):
        def trial(recursive):
            calls = []

            def trace(program):
                calls.append(program)
                return len(calls)

            step = lab.edit(lab.ANCESTOR, lab.ANCESTOR, trace, 33, 8, meta=True,
                            recursive=recursive)
            self.assertEqual(step["queries"], len(calls))
            self.assertEqual(step["queries"], 9)
            return step["accepted"]

        a, b = trial(True), trial(False)
        self.assertEqual(a[0], b[0])
        self.assertTrue(all(r["writer"] == r["before"] for r in a))
        self.assertTrue(all(r["writer"] == lab.ANCESTOR for r in b))
        self.assertNotEqual(a[1]["writer"], b[1]["writer"])
        with self.assertRaises(ValueError):
            lab.edit(lab.ANCESTOR, lab.CENTER, lambda _: 0, 5, 4, recursive=True)

    def test_learning_cannot_read_reserved_rows(self):
        class Unavailable:
            def __getitem__(self, index):
                raise AssertionError("Evaluation data used during training")

        guarded = replace(GO, test=tuple(dict(values=Unavailable()) for _ in GO.test))
        budget = lab.Budget(2, 2, 3, 3, 2, 4)
        for nested in (False, True):
            actual = lab.lineage(guarded.train, 1234, budget, nested=nested)
            self.assertEqual(actual, lab.lineage(GO.train, 1234, budget, nested=nested))
            for family in actual.values():
                for name in ("parent", "child", "grandchild"):
                    self.assertEqual(family[name]["policy"]["queries"], 4)
                    self.assertTrue(all(step["writer"] == family[name]["result"]
                                        for step in family[name]["policy"]["accepted"]))

    def test_selection_requires_both_votes_and_utility(self):
        series = evolve(GO.train, 876, "recursive", rounds=4)
        previous = series["initial"]
        incumbent = lab.CENTER
        for point in series["history"]:
            if point["accepted"]:
                self.assertGreaterEqual(point["wins"], 3)
                self.assertGreater(point["utility"], previous)
                incumbent = point["draft"]
            else:
                self.assertEqual(point["utility"], previous)
            self.assertEqual(point["genes"], incumbent)
            previous = point["utility"]

    def test_zero_evidence_cannot_affect_meta_editing(self):
        counts = [[[0, 0] for _ in column] for column in lab.LEVELS]
        with self.assertRaises(ValueError):
            lab.edit(lab.ANCESTOR, lab.ANCESTOR, lambda _: 0, 1, 4, meta=True,
                     evidence=lab.preferences(counts))
        weights = lab.preferences(counts)
        self.assertTrue(all(x == 0 for row in weights for x in row))
        lab.practice(GO.train, 19, lab.Budget(), False, lab.ANCESTOR, weights, counts)
        self.assertEqual(sum(pair[1] for row in counts for pair in row), 2 * 3 * 6)
        self.assertEqual(sum(pair[0] for row in counts for pair in row), 0)
