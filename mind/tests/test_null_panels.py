"""Test the per-decision calibration protocol and its charging units."""
import math
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from judge import null_panels as npanels


class NullPanelTests(unittest.TestCase):
    def test_all_100_windows_and_replacement_suffixes_are_disjoint(self):
        data = [bytes(range(256)) * 20 for _ in range(6)]
        windows = list(npanels.excerpts(data))
        self.assertEqual(sorted(row[0] for row in windows), list(range(100)))
        visited = set()
        for panel, world, offset, base, changed in windows:
            self.assertEqual(len(base), 100)
            self.assertEqual(base[:50], changed[:50])
            self.assertNotEqual(base, changed)
            self.assertEqual(changed[50:], data[world][offset+100:offset+150])
            for j in range(offset, offset+150):
                self.assertNotIn((world, j), visited)
                visited.add((world, j))

    def test_guard_runs_once_per_panel_with_no_interior_context_resets(self):
        def fake_score(data, world, **kwargs):
            return dict(bytes=100, program_bits=512, steps=6400, probs=[32768] * 800,
                        charged_bits=800 + 512 + 6400 / 65536)
        with patch.object(npanels, "Session") as session, patch.object(
            npanels, "paired_guard", wraps=npanels.paired_guard
        ) as guard:
            session.return_value.__enter__.return_value.score.side_effect = fake_score
            for job in npanels.excerpts([bytes(range(256)) * 16 for _ in range(6)]):
                result = npanels._decision(None, *job)
                self.assertFalse(result["accepted"])
                self.assertEqual(result["ties"], 100)
            self.assertEqual(guard.call_count, 100)
            self.assertEqual(session.call_count, 300)
            self.assertEqual(session.return_value.__enter__.return_value.score.call_count, 300)
            self.assertTrue(all(len(c.args[0]) == 100 for c in guard.call_args_list))

    def test_first_different_bit_is_still_private(self):
        original = [7] * 16
        base, altered = b"\x01\x00", b"\x01\x20"
        self.assertEqual(npanels._causal_prefix(base, altered, original, original), 11)
        with self.assertRaisesRegex(ValueError, "future"):
            npanels._causal_prefix(base, altered, original, [7] * 10 + [8] * 6)
        with self.assertRaisesRegex(ValueError, "did not change"):
            npanels._causal_prefix(base, base, original, original)

    def test_independent_repricing_and_program_charge_only_once(self):
        expected = 16 - 8 * math.log2(0.75) + 512 + 128 / 65536
        score = dict(bytes=2, steps=128, program_bits=512, charged_bits=expected, probs=[16384]*16)
        costs = npanels.byte_costs(b"\xff\x00", score)
        self.assertAlmostEqual(costs[0], 16 + 256 + 64 / 65536)
        self.assertAlmostEqual(sum(costs), expected)
        score["charged_bits"] += 1
        with self.assertRaisesRegex(ValueError, "disagree"):
            npanels.byte_costs(b"\xff\x00", score)


if __name__ == "__main__":
    unittest.main()
