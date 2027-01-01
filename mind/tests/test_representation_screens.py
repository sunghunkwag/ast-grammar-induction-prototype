"""Boundary checks for diagnostic screens. No experimental observations."""
import copy
import unittest

from birth.screen import summarize as birth
from judge.lens_screen import _best
from lens.screen import summarize as lens


class ScreenTests(unittest.TestCase):
    def test_hidden_costs_hold_same_mask_within_window(self):
        rows = [[1,4],[3,2],[3,1],[3,1]]
        self.assertEqual(_best(rows,1),5)
        self.assertEqual(_best(rows,2),6)
        self.assertEqual(_best(rows,4),8)

    def test_priced_inclusive_cutoff(self):
        # Baseline charge plus 1543 raw bits is exactly 5000 bits.
        rows = [dict(seed=s,world=w,transfer=1543.,joint=1543.,best_bit=1443.,
                     best_byte=1450., best_block=1490.,best_world=1500.)
                for s in range(1,17) for w in range(9)]
        self.assertTrue(lens(rows)["eligible"])
        rows[0]["best_bit"] += .01
        self.assertFalse(lens(rows)["eligible"])
        rows[0]["best_block"] = 1430
        with self.assertRaises(ValueError):
            lens(rows)

    def test_birth_cannot_switch_within_a_stream(self):
        rows = []
        for s in range(1,17):
            for w in range(9):
                mask = s + w
                costs = [2463.5]*256
                costs[mask] -= 80
                rows.append(dict(seed=s,world=w,full=costs[0],local=costs[-1],
                                 best=min(costs),winning_mask=mask,mask_losses=costs))
        result = birth(rows)
        self.assertTrue(result["eligible"])
        self.assertEqual(result["overall"]["ceiling_pct"],2.)
        self.assertLess(result["overall"]["common_pct"],2.)
        broken = copy.deepcopy(rows)
        broken[0]["mask_losses"][1] += 2.
        with self.assertRaises(ValueError):
            birth(broken)
        with self.assertRaises(ValueError):
            birth(rows[1:] + [rows[-1]])


if __name__=="__main__":
    unittest.main()
