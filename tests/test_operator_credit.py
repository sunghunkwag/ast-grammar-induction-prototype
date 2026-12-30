"""Regression tests for synthesized mutations and solver feedback."""

import json
import math
import random
import unittest
from unittest.mock import patch

import UNIFIED_RSI_EXTENDED as engine


def result(score, ok=True):
    return engine.EvalResult(ok, 0, 0, 0, 0, 1, score)


class OperatorCreditTests(unittest.TestCase):
    def setUp(self):
        self.spec = {"steps": ["modify_return"], "score": 0.0}
        self.lib = {"edit": self.spec}
        context = patch.object(engine, "OPERATORS_LIB", self.lib)
        context.start()
        self.addCleanup(context.stop)
        self.parent = engine.Genome(["return x"], gid="parent")

    def child(self):
        return engine.Genome(["return x + 1"], parents=["parent"],
                             op_tag="synth:edit", pending_synth=True)

    def test_rewards_are_bounded_and_invalid_input_is_rejected(self):
        for _ in range(30):
            engine.credit_synth(self.spec, 1)
        self.assertEqual(self.spec["score"], 20)
        for _ in range(50):
            engine.credit_synth(self.spec, -1)
        self.assertEqual(self.spec["score"], -20)
        with self.assertRaises(ValueError):
            engine.credit_synth(self.spec, math.nan)
        self.assertEqual((self.spec["wins"], self.spec["trials"]), (30, 80))

    def test_sampling_prefers_winners_but_keeps_exploring(self):
        self.lib["other"] = {"steps": []}
        for _ in range(8):
            engine.credit_synth(self.spec, 1)
            engine.credit_synth(self.lib["other"], -1)
        rng = random.Random(42)
        wins = sum(engine.sample_synth(rng, self.lib) == "edit" for _ in range(1000))
        self.assertTrue(800 < wins < 1000)
        with self.assertRaises(ValueError):
            engine.sample_synth(rng, {})

    def test_same_batch_credit_including_rejections_and_retained_elites(self):
        rows = [(self.child(), r) for r in (
            result(3), result(4), result(5), result(math.inf, False), result(math.nan),
        )]
        rows.append((self.parent, result(4)))
        engine._credit_synth_children(rows)
        engine._credit_synth_children(rows)
        self.assertEqual(self.spec["trials"], 5)
        self.assertEqual(self.spec["wins"], 1)
        self.assertEqual(self.spec["score"], -2)

    def test_incomplete_pairs_are_consumed_without_credit(self):
        for missing in [[], [(self.parent, result(math.inf))],
                        [(self.parent, result(1, False))]]:
            child = self.child()
            engine._credit_synth_children([(child, result(0))] + missing)
            self.assertFalse(child.pending_synth)
        self.assertNotIn("trials", self.spec)

    def test_pending_event_survives_snapshot_and_old_records_default_off(self):
        u = engine.Universe(0, 42, engine.MetaState(), [self.parent, self.child()],
                            engine.FunctionLibrary())
        snapshot = json.loads(json.dumps(u.snapshot()))
        del snapshot["pool"][0]["pending_synth"]
        parent, child = engine.Universe.from_snapshot(snapshot).pool
        self.assertFalse(parent.pending_synth)
        self.assertTrue(child.pending_synth)
        engine._credit_synth_children([(parent, result(10)), (child, result(2))])
        self.assertEqual(self.spec["score"], 1)

    def test_real_solver_rewards_improvement_and_charges_gate_failure(self):
        task = engine.TaskSpec(n_train=8, n_hold=8, n_test=8, noise=0)
        batch = engine.sample_batch(random.Random(42), task)
        self.lib["bad"] = {"steps": []}
        improved = engine.Genome(["return x * x"], parents=["parent"],
                                 op_tag="synth:edit", pending_synth=True)
        rejected = engine.Genome(["return 0"], parents=["parent"],
                                 op_tag="synth:bad", pending_synth=True)
        meta = engine.MetaState(mutation_rate=0, crossover_rate=0)
        u = engine.Universe(0, 42, meta, [self.parent, improved, rejected],
                            engine.FunctionLibrary(max_size=0))
        with patch.object(engine, "MAP_ELITES", engine.MAPElitesArchive(engine.Genome)):
            u.step(1, task, 3, batch)
        self.assertEqual(self.spec["score"], 1)
        self.assertEqual(self.lib["bad"]["score"], -1)

    def test_solver_bootstraps_and_credits_only_evaluated_children(self):
        self.lib.clear()
        meta = engine.MetaState(mutation_rate=1, crossover_rate=0)
        u = engine.Universe(0, 42, meta, [self.parent], engine.FunctionLibrary())
        # Use fixed outcomes so the test exercises selection and credit without
        # evaluating randomly generated programs.
        with patch.object(engine, "_hard_gate_ok", return_value=(True, "")), \
                patch.object(engine, "safe_exec_engine", return_value=None), \
                patch.object(engine, "MAP_ELITES"), \
                patch.object(engine, "SURROGATE", engine.SurrogateModel()), \
                patch.object(engine, "evaluate", return_value=result(4)):
            u.step(1, engine.TaskSpec(), 32, object())
            self.assertGreaterEqual(len(self.lib), 2)
            pending = sum(g.pending_synth for g in u.pool)
            self.assertGreater(pending, 0)
            self.assertFalse(any(s.get("trials") for s in self.lib.values()))
            u.step(2, engine.TaskSpec(), 32, object())
        self.assertEqual(sum(s.get("trials", 0) for s in self.lib.values()), pending)
        self.assertTrue(all(s["score"] == 0 for s in self.lib.values()))

    def test_mixed_edits_do_not_receive_isolated_credit(self):
        meta = engine.MetaState(mutation_rate=1, crossover_rate=1)
        u = engine.Universe(0, 42, meta, [self.parent], engine.FunctionLibrary())
        with patch.object(engine, "_hard_gate_ok", return_value=(True, "")), \
                patch.object(engine, "safe_exec_engine", return_value=["return x"]), \
                patch.object(engine, "MAP_ELITES"), \
                patch.object(engine, "SURROGATE", engine.SurrogateModel()), \
                patch.object(engine, "evaluate", return_value=result(4)):
            u.step(1, engine.TaskSpec(), 32, object())
        self.assertTrue(any(g.op_tag.startswith("synth:") for g in u.pool))
        self.assertFalse(any(g.pending_synth for g in u.pool))


if __name__ == "__main__":
    unittest.main()
