"""Check the Go action table, with an optional live collector test."""

import json
import os
from pathlib import Path
import unittest
from unittest.mock import patch

from weng_hl import engine, meta_go, search


def position(target=20, peak=10):
    return engine.Position(5, (10, 20),
                           ((6, .1, .1, .2, -.1, .2), (2, .9, .2, -.3, .1, .6)),
                           (2, 10), target, peak)


class GoDataTests(unittest.TestCase):
    def test_reward_is_ratio_of_sums_including_unreachable_favorites(self):
        states = [position(), position(target=30, peak=30)]
        row = meta_go.score_game(8, states)
        self.assertEqual(len(set(meta_go.ACTIONS)), 12)
        self.assertEqual((row["positions"], row["peak"]), (2, 40))
        for name, mass, matches in [("visits", 4, 0), ("prior", 20, 1)]:
            i = meta_go.ACTIONS.index(name)
            self.assertEqual(row["values"][i], mass / 40)
            self.assertEqual(row["top1"][i], matches)
        for i, expr in enumerate(meta_go.ACTIONS):
            rule = search.ranker(expr)
            picks = [engine.choose(s, rule) for s in states]
            self.assertEqual(row["values"][i],
                             sum(s.labels[p] for s, p in zip(states, picks)) / 40)

    def test_empty_games_and_invalid_requests_fail(self):
        with self.assertRaises(ValueError):
            meta_go.score_game(0, [])
        with self.assertRaises(ValueError):
            meta_go.score_game(0, [position(20, 0)])
        for seeds, workers in (([], 2), ([1, 1], 2), ([-1], 1), ([2**32], 1), ([1], 0)):
            with self.subTest(seeds=seeds, workers=workers), self.assertRaises(ValueError):
                meta_go.collect(Path("."), seeds, workers)

    def test_one_game_per_seed_and_stable_input_order(self):
        with patch.object(engine, "build") as build, \
                patch.object(engine, "game", return_value=([position()], {})) as game:
            result = meta_go.collect(Path("."), [12, 4, 8], 2)
            build.assert_called_once()
            self.assertEqual(game.call_count, 3)
            for call in game.call_args_list:
                self.assertEqual(call.args[2:], (8, 48, 5))
            self.assertEqual([r["seed"] for r in result["rows"]], [12, 4, 8])
            self.assertEqual(json.loads(json.dumps(result)), result)
            self.assertEqual(result["domain"], "go")

    @unittest.skipUnless(os.getenv("WENG_ROOT"), "Requires Weng's selected Go policy")
    def test_pinned_go_trace(self):
        result = meta_go.collect(Path(os.environ["WENG_ROOT"]), [280999], 1)
        row, = result["rows"]
        self.assertEqual(row["seed"], 280999)
        self.assertGreater(row["positions"], 0)
        self.assertEqual(len(row["values"]), len(result["actions"]))
        self.assertTrue(all(0 <= value <= 1 for value in row["values"]))
        self.assertTrue(all(0 <= hits <= row["positions"] for hits in row["top1"]))
        self.assertGreater(len(set(row["values"])), 1)
