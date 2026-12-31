"""Ensure teacher feedback leaves the selected Go trajectory unchanged."""

from io import StringIO
import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from weng_hl import engine, meta_go, meta_live, search


class LiveTests(unittest.TestCase):
    def test_move_precedes_only_chosen_feedback(self):
        with patch.object(meta_live.subprocess, "Popen") as start:
            proc = start.return_value.__enter__.return_value
            proc.stdout = StringIO("position 0 0 0\n10 0 6 .1 0 0 0 0\n20 0 2 .9 0 0 0 0\n"
                                   "end\nreward 4 12\ngame 1 305 9.5 1032 48\n")
            proc.stdin = StringIO()
            proc.wait.return_value = 0
            events = []

            def choose():
                events.append(("choose", proc.stdin.getvalue()))
                return meta_go.ACTIONS.index("prior")

            def observe(value):
                events.append(("observe", proc.stdin.getvalue(), value))

            result = meta_live.play(Path("."), 123, 1, choose, observe)
            self.assertEqual(events, [("choose", ""), ("observe", "20\n", 1 / 3)])
            self.assertEqual(result, dict(seed=123, side=1, decisions=1, reward=1 / 3,
                                          moves_changed=1, win=True, plies=305))

    def test_invalid_action_terminates_subprocess(self):
        with patch.object(meta_live.subprocess, "Popen") as start:
            proc = start.return_value.__enter__.return_value
            proc.stdout = StringIO("position 1 0 0\n10 0 6 .1 0 0 0 0\n20 0 2 .9 0 0 0 0\nend\n")
            proc.poll.return_value = None
            with self.assertRaises(ValueError):
                meta_live.play(Path("."), 123, 2, lambda: -1, self.fail)
            proc.kill.assert_called_once()

    @unittest.skipUnless(os.getenv("WENG_ROOT"), "Requires Weng's selected Go policy")
    def test_live_matches_legacy_traces_and_plays_selected_moves(self):
        seed = 280990
        with TemporaryDirectory() as tmp:
            work = Path(tmp)
            engine.build(Path(os.environ["WENG_ROOT"]), work)
            states, baseline = engine.game(work, seed, 8, 48, 1)
            expected = [p.labels[engine.choose(p, engine.by_visits)] / p.peak
                        for p in states if p.ply % 2 == 0]
            rewards = []
            live = meta_live.play(work, seed, 1, lambda: meta_go.ACTIONS.index("visits"),
                                  rewards.append)
            self.assertTrue(rewards)
            self.assertEqual(rewards, expected)
            self.assertEqual(live["moves_changed"], 0)
            self.assertEqual(live["plies"], baseline["plies"])
            self.assertEqual(live["win"], baseline["black_margin"] > 0)

            _, prior = engine.game(work, seed, 8, 0, 1, 2, search.ranker("prior"))
            rewards = []
            live = meta_live.play(work, seed, 2, lambda: meta_go.ACTIONS.index("prior"),
                                  rewards.append)
            self.assertGreater(live["moves_changed"], 0)
            self.assertEqual(live["moves_changed"], prior["moves_changed"])
            self.assertEqual(live["plies"], prior["plies"])
            self.assertEqual(live["win"], prior["black_margin"] < 0)
            self.assertEqual(live["decisions"], len(rewards))
            self.assertAlmostEqual(live["reward"], sum(rewards) / len(rewards))
