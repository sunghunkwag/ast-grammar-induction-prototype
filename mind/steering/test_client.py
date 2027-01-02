import math
from pathlib import Path
import unittest

from judge.referee import Session, ProtocolError
from .client import Client
from .report import ARMS


class SandboxTests(unittest.TestCase):
    shared_prefix = 128

    def test_counterfactual_replay_and_no_retention_damage(self):
        history = bytes(range(109))
        tail = b"an untouched suffix from the original handle"
        with Client(7) as c:
            c.score(history, 1)
            state = c.snapshot()
            a = c.probe(tail, 1)
            self.assertEqual(c.snapshot(), state)
            c.score(history[::-1], 14)
            self.assertEqual(c.probe(tail, 1), a)
            self.assertEqual(c.stats()["frozen"]["rewrites"], 0)
            self.assertGreater(c.stats()["full"]["rewrites"], 0)
            self.assertEqual(tuple(c.score(tail, 1, trace=True)["probs"]), a)

    def test_wake_mid_window_and_damage(self):
        with Client(13) as c:
            c.score(bytes(range(33)), 5)
            c.predict()
            with self.assertRaises(ProtocolError):
                c.snapshot()
            c.observe(1)
            saved = c.snapshot()
            expected = c.score(b"marker", 5, trace=True)
            after = c.snapshot()
        with Client(13, saved) as c:
            self.assertEqual(c.score(b"marker", 5, trace=True), expected)
            self.assertEqual(c.snapshot(), after)
        for seed, state in [(14, saved), (13, saved[:-1]), (13, b"X" + saved[1:])]:
            with self.assertRaises(ProtocolError):
                with Client(seed, state):
                    self.fail("Bad snapshot accepted")

    def test_forks_future_independence_and_common_start(self):
        stream = bytes(range(200))
        with Client(3) as c:
            c.score(bytes(range(64)), 0)
            before = c.snapshot()
            trace = c.target(stream, trace=True)
            changed = c.target(stream[:111] + b"Z" * 89, trace=True)
            self.assertEqual(trace[:888], changed[:888])
            c.target(stream[::-1])
            self.assertEqual(trace, c.target(stream, trace=True))
            self.assertEqual(c.snapshot(), before)
            for pair in [("full", "swap"), ("reset", "scratch")]:
                i, j = map(ARMS.index, pair)
                self.assertTrue(all(q[i] == q[j] for q in trace[:self.shared_prefix]))
            loss = c.target(stream)
            for j, arm in enumerate(ARMS):
                bits = (int(d) for x in stream for d in format(x, "08b"))
                raw = [-math.log2((row[j] if b else 65536-row[j]) / 65536)
                       for row, b in zip(trace, bits, strict=True)]
                for p in [25, 100, 200]:
                    self.assertAlmostEqual(math.fsum(raw[:p*8]), loss[arm, p], places=10)

        with Session(Path("build/learner"), 3, 8) as original:
            original.configure(1)
            baseline = original.score(stream, 0, trace=True)
        self.assertEqual([q[ARMS.index("core")] for q in trace], baseline["probs"])

    def test_no_implicit_observation(self):
        with Client(7) as c:
            with self.assertRaises(ProtocolError):
                c.predict()
            c.start(0)
            c.predict()
            with self.assertRaises(ProtocolError):
                c.target(b"x")
            with self.assertRaises(ProtocolError):
                c.probe(b"x", 1)
            c.observe(0)
            with self.assertRaises(ProtocolError):
                c.observe(0)

    def test_no_transfer_at_zero_history(self):
        with Client(2) as c:
            q = c.target(bytes(range(45)), trace=True)
            for row in q:
                self.assertEqual(row[0], row[4])
                self.assertEqual(row[1], row[2])
                self.assertEqual(row[1], row[3])
                self.assertEqual(row[5], row[6])
                self.assertEqual(row[5], row[7])
