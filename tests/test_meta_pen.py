"""Check phase interventions, reseeding and Unitree reward collection."""

from concurrent.futures import Future
from contextlib import nullcontext
from importlib.util import find_spec
import json
import os
from pathlib import Path
import runpy
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from weng_hl import meta_pen
from weng_hl.meta import Learner
from weng_hl.meta_tasks import HORIZON
from weng_hl.pen import observations


class MetaPenTests(unittest.TestCase):
    def test_bounded_rewards(self):
        self.assertEqual(meta_pen._reward(True, 20), .75)
        self.assertEqual(meta_pen._reward(False, 20), .25)
        self.assertEqual(meta_pen._reward(False, -1), 0)
        self.assertEqual(meta_pen._reward(True, 50), 1)
        with self.assertRaises(ValueError):
            meta_pen._reward(False, float("nan"))

    def test_invalid_requests_fail_before_staging(self):
        for seeds, workers in (([], 1), ([2, 2], 1), ([-1], 1), ([1], 0)):
            with self.assertRaises(ValueError):
                meta_pen.collect(Path("unused"), seeds, workers)

    def test_checkpoint_matches_only_valid_prefix(self):
        with TemporaryDirectory() as directory:
            checkpoint = Path(directory) / "test.partial"
            row = dict(seed=9, turns=[20] * 12, passes=[True] * 12, values=[.75] * 12)
            report = meta_pen._report([row])
            checkpoint.write_text(json.dumps(report))
            self.assertEqual(meta_pen._resume(checkpoint, [9, 10, 11]), report)
            with self.assertRaises(ValueError):
                meta_pen._resume(checkpoint, [10, 11])
            row["values"][0] = 1.0
            checkpoint.write_text(json.dumps(report))
            with self.assertRaises(ValueError):
                meta_pen._resume(checkpoint, [9, 10])

    def test_live_commits_before_each_drop_and_preserves_order(self):
        learner = Learner()
        sessions = [learner.session(3, HORIZON, s) for s in (41, 42)]
        episodes = [(620, [7, 0, 2], sessions[0]), (530, [9, 8, 1], sessions[1])]
        calls = []

        def submit(fn, seed, action):
            self.assertIs(fn, meta_pen._drop)
            first, indices, session = episodes[0 if seed >= 620 else 1]
            self.assertEqual(seed, first + len(session.events))
            self.assertIsNotNone(session.pending)
            self.assertEqual(action, indices[session.pending])
            calls.append((seed, action))
            done = Future()
            done.set_result((action / 12, action > 4, 2.0 * action))
            return done

        with patch.object(meta_pen, "_workers",
                          return_value=nullcontext(SimpleNamespace(submit=submit))):
            results = meta_pen.live(Path("unused"), episodes, 2)
        self.assertEqual(len(calls), 2 * HORIZON)
        for row, (start, indices, session) in zip(results, episodes, strict=True):
            self.assertEqual(row["first_seed"], start)
            self.assertEqual(row["chosen"], [indices[i] for i, _ in session.events])
            self.assertEqual(row["rewards"], [r for _, r in session.events])
            self.assertEqual(row["turns"], [2.0 * a for a in row["chosen"]])
            self.assertEqual(row["passes"], [a > 4 for a in row["chosen"]])
            self.assertEqual(len(row["chosen"]), HORIZON)

    def test_live_rejects_invalid_slot_maps_and_shared_sessions(self):
        session = Learner().session(3, HORIZON, 42)
        args = (1, [2, 3, 4], session)
        for episodes in ([args, args], [(1, [2, 2, 3], session)], [(1, [0, 1, 12], session)]):
            with self.assertRaises(ValueError):
                meta_pen.live(Path("unused"), episodes, 1)

    @unittest.skipUnless(os.getenv("WENG_ROOT"), "Requires Weng's checkout")
    def test_variants_rotate_the_unedited_loop(self):
        with TemporaryDirectory() as directory:
            work = Path(directory)
            meta_pen._stage(Path(os.environ["WENG_ROOT"]), work)
            eye = next(observations())
            intro, loop = runpy.run_path(str(work / "365b.py"))["play"](eye)
            self.assertEqual(len(loop), 48)
            distinct = set()
            for shift in meta_pen.OFFSETS:
                play = runpy.run_path(str(work / f"offset{shift}.py"))["play"]
                self.assertEqual(play(eye), (intro, loop[shift:] + loop[:shift]))
                distinct.add(tuple(map(tuple, play(eye)[1])))
            self.assertEqual(len(distinct), 12)

    @unittest.skipUnless(os.getenv("WENG_ROOT") and find_spec("mujoco"),
                         "Requires Weng's checkout and CPU MuJoCo")
    def test_zero_phase_repeats_original_drop(self):
        with TemporaryDirectory() as directory:
            work = Path(directory)
            meta_pen._stage(Path(os.environ["WENG_ROOT"]), work)
            meta_pen._init_worker(work)

            def run(name):
                return meta_pen._evaluate(meta_pen._model, meta_pen._data,
                                          meta_pen._friction, work / name, 382000, None)

            original = run("365b.py")
            reward, passed, turns = meta_pen._drop(382000, meta_pen.OFFSETS.index(0))
            self.assertEqual((passed, turns), original)
            self.assertEqual(reward, meta_pen._reward(*original))
