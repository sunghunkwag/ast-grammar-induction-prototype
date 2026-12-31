"""Check the learning, transfer, replay and checkpoint boundaries."""

import copy
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from weng_hl import meta, meta_bench, meta_rollout
from weng_hl.meta_tasks import Domain, HORIZON


def fixture(name):
    rows = tuple(dict(seed=i, values=[(i * j % 13) / 12 for j in range(12)])
                 for i in range(48))
    return Domain(name, rows[:32], rows[32:], tuple(range(12)), "test")


class MetaTests(unittest.TestCase):
    def test_permutation_equivariant_features(self):
        a, b = meta.History(3, 10), meta.History(3, 10)
        perm = [2, 0, 1]
        for i, reward in ((1, .5), (2, .3), (1, .1)):
            a.observe(i, reward)
            b.observe(perm[i], reward)
        for i in range(3):
            self.assertEqual(a.features()[i], b.features()[perm[i]])
        self.assertEqual(len(a.features()[0]), len(meta.FEATURES))

    def test_chosen_feedback_only_and_episode_order(self):
        session = meta.Learner().session(4, 2, 13)
        with self.assertRaises(ValueError):
            session.observe(1)
        session.choose()
        with self.assertRaises(ValueError):
            session.choose()
        for v in (float("nan"), -1, 1.1, [.4, .5]):
            with self.assertRaises(ValueError):
                session.observe(v)
        session.observe(.3)
        with self.assertRaises(ValueError):
            meta.Learner().learn("A", session, 42)
        session.choose()
        session.observe(.2)
        with self.assertRaises(ValueError):
            session.choose()
        steps = list(meta.transitions(4, session.events))
        self.assertEqual(steps[0][2][session.events[1][0]], steps[1][0])
        self.assertEqual(steps[-1][2], [])

    def test_no_access_to_unchosen_values(self):
        class Feedback:
            def __init__(self):
                self.calls = []
            def __getitem__(self, index):
                self.calls.append(index)
                return .4
        d = fixture("probe")
        data = [Feedback() for _ in d.test]
        for r, rewards in zip(d.test, data):
            r["values"] = rewards
        d.episode(meta.Learner(), 47)
        self.assertTrue(all(len(o.calls) == 1 for o in data))

    def test_procedural_transfer_requires_no_domain_memory(self):
        a = fixture("source")
        model = meta.Learner()
        a.teach(model, 3, 5)
        self.assertNotEqual(model.weights, meta.Learner().weights)
        foreign = meta.Learner(weights=model.weights.copy())
        b = fixture("foreign")
        self.assertEqual(b.audit(model, 18, 4), b.audit(foreign, 18, 4))
        self.assertEqual(foreign.memory, {})
        self.assertEqual(foreign.counts, {})

    def test_disjoint_data_and_frozen_evaluation(self):
        a = fixture("A")
        b = copy.deepcopy(a)
        for r in b.test:
            r["values"] = [1.] * 12
        x, y = meta.Learner(), meta.Learner()
        a.teach(x, 8, 4)
        b.teach(y, 8, 4)
        self.assertEqual(x, y)
        self.assertLess(a.audit(x, 11, 5), b.audit(y, 11, 5))
        self.assertEqual(x, y)

    def test_resume_is_exact_across_domain_switches(self):
        a, b = fixture("A"), fixture("B")
        x = meta.Learner()
        a.teach(x, 11, 40)
        self.assertEqual(len(x.memory["A"]), meta.CAPACITY)
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "state.json"
            x.save(path)
            y = meta.Learner.load(path)
            b.teach(x, 11, 5)
            b.teach(y, 11, 2)
            y.save(path)
            y = meta.Learner.load(path)
            b.teach(y, 11, 3)
            self.assertEqual(x, y)
            self.assertEqual(x.updates, 45 * HORIZON * 2)
            damaged = json.loads(path.read_text())
            damaged["memory"]["A"][0][1][0][1] = 100
            path.write_text(json.dumps(damaged))
            with self.assertRaises(ValueError):
                meta.Learner.load(path)

    def test_replay_counts_and_retention_probe_timing(self):
        ds = [fixture("A"), fixture("B"), fixture("C")]
        result = meta_bench.benchmark(ds, repeats=2, episodes=3, probes=2, adaptation=1, length=3)
        self.assertEqual(len(result["summary"]["transfer"]), 6)
        for run in result["runs"]:
            self.assertEqual(run["replay"]["updates"], run["no_replay"]["updates"])
            stages = run["replay"]["stages"]
            self.assertEqual([r["trained"] for r in stages], [None, "A", "B", "C", "A", "B", "C"])
            self.assertEqual(run["replay"]["retention_delta"]["B"],
                             stages[4]["audit"]["B"] - stages[2]["audit"]["B"])
        with self.assertRaises(ValueError):
            meta_bench.benchmark([ds[0], ds[0]])

    def test_online_learning_commits_completed_windows_once(self):
        def game(work, seed, side, choose, observe):
            for i in range(35):
                self.assertIn(choose(), range(12))
                observe(.25 + .5 * (i % 2))
            return dict(decisions=35)
        model = meta.Learner()
        with TemporaryDirectory() as tmp, patch.object(meta_rollout.engine, "build"), \
                patch.object(meta_rollout.meta_live, "play", side_effect=game):
            path = Path(tmp) / "m.json"
            result = meta_rollout.online(model, "go", None, 85, 1, path)
            self.assertEqual(result["rows"][0]["untrained_tail"], 3)
            self.assertEqual(model.counts["go"], 2)
            self.assertEqual(meta.Learner.load(path), model)
            with self.assertRaises(ValueError):
                meta_rollout.online(model, "go", None, 85, 1, path)

    def test_integrity_checks(self):
        with TemporaryDirectory() as tmp:
            p = Path(tmp) / "table"
            d = fixture("source")
            table = dict(domain=d.name, actions=d.actions, rows=d.train + d.test)
            p.write_text(json.dumps(table))
            checked = Domain.read(p)
            self.assertFalse({r["seed"] for r in checked.train} & {r["seed"] for r in checked.test})
            table["rows"][-1]["seed"] = 0
            p.write_text(json.dumps(table))
            with self.assertRaises(ValueError):
                Domain.read(p)

    def test_resume_prevents_changing_the_split_and_reusing_reserved_seeds(self):
        from dataclasses import replace
        model = meta.Learner()
        d = fixture("go")
        d.bind(model)
        with self.assertRaisesRegex(ValueError, "different scenario table"):
            replace(d, digest="changed").bind(model)
        with self.assertRaisesRegex(ValueError, "reserved table"):
            meta_rollout.online(model, "go", None, 3, 1, None)

    def test_average_does_not_change_training_and_survives_restart(self):
        d = fixture("go")
        fast = meta.Learner()
        slow = meta.Learner(slow=fast.weights[:])
        d.teach(fast, 192, 9)
        d.teach(slow, 192, 9)
        self.assertEqual(fast.weights, slow.weights)
        self.assertEqual(fast.memory, slow.memory)
        self.assertNotEqual(slow.weights, slow.slow)
        self.assertEqual(slow.session(8, 16, 10).weights, tuple(slow.slow))
        self.assertEqual(slow.session(8, 16, 10, train=True).weights, tuple(slow.weights))
        with TemporaryDirectory() as folder:
            path = Path(folder) / "checkpoint.json"
            slow.save(path)
            self.assertEqual(slow, meta.Learner.load(path))

    def test_counterbalanced_order_uses_seed_as_unit(self):
        domains = [fixture(name) for name in ("one", "two", "three")]
        result = meta_bench.order_audit(domains, 22, 2, 2, 2, 1)
        self.assertEqual(len(result["runs"]), 12)
        self.assertEqual(len(set(tuple(row["order"]) for row in result["runs"])), 6)
        for score in result["summary"].values():
            comparison = score["return_effect_by_seed"]
            self.assertEqual(sum(comparison[k] for k in ("wins", "losses", "ties")), 2)
