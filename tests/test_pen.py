import ast
from importlib.util import find_spec
import os
from pathlib import Path
import unittest

from weng_hl.pen import apply_edit, derive_edit, paired_trials, replay, summarize_pairs


class PoseEditTests(unittest.TestCase):
    def test_signed_offsets_transfer_to_a_different_table(self):
        tree = ast.parse(repr("A" * 176))
        target = ast.parse(repr("B" + "A" * 174 + "?"))
        edits = derive_edit(tree, target)
        self.assertEqual(edits, [(0, 0, 1), (21, 7, -2)])
        other = ast.parse(repr("D" * 176))
        edited = apply_edit(other, edits)
        expected = ast.parse(repr("E" + "D" * 174 + "B"))
        self.assertEqual(derive_edit(edited, expected), [])
        self.assertEqual(ast.literal_eval(other.body[0].value), "D" * 176)

    def test_reject_other_changes_and_invalid_edits(self):
        tree = ast.parse(repr("A" * 176))
        with self.assertRaises(ValueError):
            derive_edit(tree, ast.parse("x = " + repr("A" * 176)))
        for edit in ((0, 0, 226), (-1, 0, 1), (0, 8, 1)):
            with self.subTest(edit=edit), self.assertRaises(ValueError):
                apply_edit(tree, [edit])

    def test_paired_gains_and_losses(self):
        outcomes = [(False, True), (True, True), (True, False), (False, True)]
        summary = summarize_pairs([
            {"seed": i, "baseline_pass": a, "edited_pass": b}
            for i, (a, b) in enumerate(outcomes)
        ])
        self.assertEqual((summary["baseline_passes"], summary["edited_passes"]), (2, 3))
        self.assertEqual((summary["gains"], summary["losses"]), (2, 1))

    @unittest.skipUnless(os.getenv("WENG_ROOT") and find_spec("mujoco"),
                         "Requires WENG_ROOT, the LFS scene and CPU MuJoCo")
    def test_paired_physics(self):
        root = Path(os.environ["WENG_ROOT"])
        _, edited = replay(root)
        sim = paired_trials(root, edited, 845230, 2, 2)
        self.assertEqual([r["seed"] for r in sim["results"]], [845230, 845231])
        for row in sim["results"]:
            for arm in ("baseline", "edited"):
                self.assertIsInstance(row[arm + "_pass"], bool)
                self.assertGreaterEqual(row[arm + "_turns"], 0)

    @unittest.skipUnless(os.getenv("WENG_ROOT"), "Set WENG_ROOT to the upstream checkout")
    def test_official_policy_replay(self):
        report, _ = replay(Path(os.environ["WENG_ROOT"]))
        self.assertEqual(report["changed_targets"], 62)
        self.assertEqual(report["one_step_changes"], 55)
        self.assertAlmostEqual(report["max_abs_radians"], 0.042)
        self.assertEqual(report["matched_observations"], 576)
        self.assertEqual(report["distinct_control_loops"], 48)


if __name__ == "__main__":
    unittest.main()
