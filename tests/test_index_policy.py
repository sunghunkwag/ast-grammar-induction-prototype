"""Mechanism tests independent of the measured scores."""

import copy
import json
from dataclasses import replace
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from weng_hl.index_bench import external
from weng_hl.index_policy import ACTOR_STEP, IndexLearner, threshold
from weng_hl.meta import CAPACITY, Learner
from weng_hl.meta_tasks import Domain


def domain(name, offset=0):
    rows = tuple(dict(seed=i + offset, values=[((i + j * 5) % 13) / 12 for j in range(12)])
                 for i in range(48))
    return Domain(name, rows[:32], rows[32:], tuple(range(12)), name)


def decisions(model, values, width=4):
    s = model.session(width, len(values), 71)
    for value in values:
        s.choose()
        s.observe(value)
    return [a for a, _ in s.events]


class IndexTests(unittest.TestCase):
    def test_timing_reopening_and_budget(self):
        model = IndexLearner(weights=[.6, .2])
        early = decisions(model, [.69] * 4)
        self.assertNotEqual(early[0], early[1])
        self.assertEqual(set(early[2:]) - set(early[:2]), set())
        reopen = decisions(model, [1., 0., .9, .9])
        self.assertEqual(reopen[0], reopen[1])
        self.assertNotIn(reopen[2], reopen[:2])
        self.assertEqual(reopen[2], reopen[3])
        self.assertEqual(threshold(model.weights, 4, 3, {}), .6)
        self.assertEqual(len(set(decisions(model, [0.] * 16))), 4)
        self.assertEqual(len(decisions(model, [0.])), 1)

    def test_feedback_and_credit(self):
        m = IndexLearner()
        s = m.session(8, 4, 14, train=True)
        for value in (.45, .52, .76, .61):
            s.choose()
            with self.assertRaises(ValueError):
                s.choose()
            s.observe(value)
        self.assertEqual(s.gradients[0], 0.)
        self.assertEqual(s.gradients[-1], 0.)
        credit = (.39 * s.gradients[1] + .37 * s.gradients[2]) / 4
        self.assertAlmostEqual(s.credit(), credit)
        m.learn("A", s, 1)
        self.assertEqual(m.weights[0], .45)
        self.assertAlmostEqual(m.weights[1], max(0., ACTOR_STEP * credit))
        with self.assertRaises(ValueError):
            m.learn("A", s, 2)
        for name in ("greedy", "ucb", "prefix"):
            with self.assertRaises(ValueError):
                m.session(4, 2, 0, train=True, strategy=name)
        with self.assertRaises(ValueError):
            m.learn("A", m.session(2, 1, 0), 0)

    def test_only_one_outcome_per_step(self):
        class Outcome:
            calls = 0

            def __getitem__(self, index):
                self.calls += 1
                return .42

        d = domain("test")
        for row in d.train + d.test:
            row["values"] = Outcome()
        m = IndexLearner()
        d.teach(m, 4, 1)
        m.consolidate("test")
        d.audit(m, 4, 1)
        self.assertEqual(sum(r["values"].calls for r in d.train + d.test), 32)

    def test_strict_boundary_and_label_free_retention(self):
        m = IndexLearner(weights=[.6, 0.])
        m.memory["A"] = [[2, [[0, v], [1, .8]]] for v in (.5, .6)]
        m.consolidate("A")
        low, high = m.bounds()[2, 1]
        self.assertGreater(low, .5)
        self.assertEqual(high, .6)
        for drift in (0., 1.):
            m.weights[0] = drift
            self.assertEqual(len(set(decisions(m, [.5, 0.], 2))), 2)
            self.assertEqual(len(set(decisions(m, [.6, 0.], 2))), 1)
            self.assertEqual(m.session(2, 2, 1, train=True).bounds, {})
        self.assertEqual(threshold(m.weights, 8, 1, m.bounds()), 1.)

    def test_memory_is_bounded_and_isolated_on_resume(self):
        a, b = domain("A"), domain("B")
        m = IndexLearner()
        a.teach(m, 12, 41)
        m.consolidate("A")
        snapshot = copy.deepcopy(m.protected["A"])
        self.assertEqual(len(m.memory["A"]), CAPACITY)
        self.assertLessEqual(len(m.guards["A"]), 15)
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "state"
            m.save(path)
            with self.assertRaises(ValueError):
                Learner.load(path)
            n = IndexLearner.load(path)
            b.teach(m, 12, 30)
            b.teach(n, 12, 30)
            for model in (m, n):
                model.consolidate("B")
                self.assertEqual(model.protected["A"], snapshot)
                foreign = model.recall("A")
                self.assertFalse(foreign.memory or foreign.guards or foreign.counts)
                foreign.weights[0] = 2.
                model.restore_domain("A")
                self.assertEqual(model.weights, snapshot)
                self.assertIsNot(model.weights, model.protected["A"])
            self.assertEqual(m, n)
            data = json.loads(path.read_text())
            data["guards"]["A"][0][-1] = -1
            path.write_text(json.dumps(data))
            with self.assertRaises(ValueError):
                IndexLearner.load(path)
            Learner().save(path)
            with self.assertRaises(ValueError):
                IndexLearner.load(path)

    def test_external_bank_has_no_training_split_or_repeated_rows(self):
        a, b = domain("A"), domain("A", 48)
        target = external(a, b)
        self.assertEqual(target.train, ())
        self.assertEqual(len(target.test), 48)
        for bad in [a, replace(b, actions=b.actions[::-1]), domain("C", 48)]:
            with self.assertRaises(ValueError):
                external(a, bad)
        for d in a, b:
            for i, row in enumerate(d.train + d.test):
                row["sha256"] = str(i)
        with self.assertRaises(ValueError):
            external(replace(a, name="compression"), replace(b, name="compression"))
