"""Offline tests plus an opt-in real-engine replay and paired matches."""

from io import StringIO
import os
from pathlib import Path
import random
from tempfile import TemporaryDirectory
import unittest

import UNIFIED_RSI_EXTENDED as core
from weng_hl import engine, inventor, search, source

TRACE = """position 17 7 20
5 1 6 0.2 0.0 0.3 0.02 0.0
7 20 2 0.8 0.1 0.6 0.03 1.0
end
"""


def example(trace=TRACE):
    stream = StringIO(trace)
    return engine.position(next(stream), stream)


class SearchTests(unittest.TestCase):
    def test_lexer_does_not_expose_labels_or_python_objects(self):
        for expr in ("target", "labels", "prior.__class__", "visits ** 2",
                     "abs(mean)", "1 / 0", "8 * " * 23 + "prior"):
            with self.subTest(expr=expr), self.assertRaises(ValueError):
                search.ranker(expr)
        self.assertEqual(search.ranker("visits + prior * 4")(1, .5), 3)

    def test_no_teacher_or_first_move_leak(self):
        a = example()
        b = example(TRACE.replace("17 7 20", "17 5 20").replace("5 1 ", "5 20 "))
        for expr in ("visits", "prior * 8 + area", "mean - rave"):
            rule = search.ranker(expr)
            self.assertEqual(engine.choose(a, rule), engine.choose(b, rule))
        self.assertEqual(search.measure("prior", [a])["teacher_mass"], 20)
        self.assertEqual(search.measure("visits", [a])["top1"], 0)
        self.assertEqual(engine.choose(a, lambda *x: 0), 0)
        outside = example(TRACE.replace("17 7 20", "17 9 30"))
        metrics = search.measure("prior", [outside])
        self.assertEqual((metrics["top1"], metrics["full_peak_mass"]), (0, 30))

    def test_incomplete_or_duplicate_trace_rejected(self):
        for bad in [TRACE[:-4], TRACE.replace("7 20 2", "5 20 2")]:
            with self.assertRaises(ValueError):
                example(bad)

    def test_evolution_isolated_and_deterministic(self):
        before = dict(core.GRAMMAR_PROBS)
        state = example()
        runs = [search.evolve(core, [state], [state], 19, 6, 16, True) for _ in range(2)]
        self.assertEqual(runs[0], runs[1])
        self.assertEqual(core.GRAMMAR_PROBS, before)
        library = runs[0]["operators"]
        self.assertGreater(len(library), len(search.EDITS))
        self.assertEqual(sum(s.get("trials", 0) for s in library.values()), 96)
        self.assertEqual(search.measure(runs[0]["expression"], [state])["top1"], 1)

    def test_breeding_stays_in_grammar(self):
        rng = random.Random(1)
        for _ in range(100):
            steps = core.breed_steps(rng, ["replace"], ["add", "scale"], search.EDITS)
            self.assertTrue(1 <= len(steps) <= 6)
            self.assertTrue(set(steps) <= set(search.EDITS))

    def test_inventor_is_its_own_rewriter(self):
        from unittest.mock import patch
        def revision(_, author, target, *args):
            return {"expression": target + " + fresh"}
        with patch.object(inventor, "revise", side_effect=revision):
            recursive = inventor.lineage(core, [], 3, 44, True)
            fixed = inventor.lineage(core, [], 3, 44, False)
        for step in recursive["history"]:
            self.assertEqual(step["author"], step["parent"])
        self.assertNotEqual(recursive["history"][-1]["author"], inventor.ANCESTOR)
        self.assertTrue(all(s["author"] == inventor.ANCESTOR for s in fixed["history"]))

    def test_mutable_inventor_budget_and_tie_control(self):
        def objective(expr):
            calls.append(expr)
            return 0
        calls = []
        result = inventor.rewrite(core, "noise", "noise", inventor.META, objective, 4, 8)
        self.assertEqual((len(calls), result["expression"]), (9, "noise"))
        self.assertEqual(inventor.paired([0, 0])["sign_p"], 1.0)
        self.assertEqual(inventor.paired([1, 1, 1])["sign_p"], .25)
        test = [example()]
        audit = inventor.audit(core, dict.fromkeys(["ancestor", "fixed", "recursive"], "noise"),
                               [([test] * 4, 9)])
        for pair in audit["comparisons"].values():
            self.assertEqual(pair["ties"], 1)

    def test_hash_pinning(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "go").mkdir()
            for content in ("bad", "version https://git-lfs.github.com/spec/v1"):
                (root / "go/api.h").write_text(content)
                with self.assertRaises(ValueError):
                    source.read_verified(root, "go/api.h")

    @unittest.skipUnless(os.getenv("WENG_ROOT"), "Set WENG_ROOT to run Weng's trained player")
    def test_trained_player_and_color_swap(self):
        with TemporaryDirectory() as tmp:
            work = Path(tmp)
            engine.build(Path(os.environ["WENG_ROOT"]), work)
            rows, stats = engine.game(work, 43, 8, 48, 5)
            self.assertTrue(rows)
            self.assertGreater(stats["teacher_visits"], 0)
            # The teacher must not influence the actual played trajectory.
            for side in (1, 2):
                _, trial = engine.game(work, 43, 8, 0, 5, side, search.ranker("visits"))
                self.assertGreater(trial["positions"], 0)
                self.assertEqual(trial["moves_changed"], 0)
                for field in ("plies", "black_margin", "search_visits"):
                    self.assertEqual(trial[field], stats[field])
