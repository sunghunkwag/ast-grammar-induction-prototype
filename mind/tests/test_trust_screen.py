"""Pure accounting and causal grouping checks using synthetic numbers only."""
import math
import unittest

from trust import screen


def panel(gain=90):
    # Each billed world costs 4,000 bits. Only the eight later worlds can
    # benefit from transfer, so a 90-bit saving in each gives exactly 2%.
    rows, groups = [], []
    for seed in range(1, 17):
        for world in range(9):
            full = 2463.5
            costs = dict(full=full, cold=full + (16 if world else 0),
                         local=full + (8 if world else 0),
                         best=full - (gain if world else 0),
                         best_matrix=full - (135 if world else 0))
            rows.append(dict(seed=seed, world=world, **costs))
            for cell in range(8):
                groups.append(dict(seed=seed, world=world, cell=cell, count=256,
                                   **{k: x / 8 for k, x in costs.items()}))
    return rows, groups


def forecasts():
    # Disagree only on the fourth bit so its group can be identified uniquely.
    full = [(32768, 32000)] * 8
    cold = [(32768, 33000)] * 8
    local = full.copy()
    full[3] = (49152, 32000)
    cold[3] = (16384, 33000)
    return full, cold, local, [(32000, 0.)] * 8, [(33000, 0.)] * 8


class TraceTests(unittest.TestCase):
    def test_group_boundaries(self):
        self.assertEqual(screen.cell(0, 0.1, 0.1, 30000, 34096), 7)
        self.assertEqual(screen.cell(0, 0.1, 0.1, 34095, 30000), 6)
        self.assertEqual(screen.cell(-0.01, 0.1, 0.09, 34096, 30000), 1)
        self.assertEqual(screen.cell(-0.01, 0.1, 0.09, 30000, 30000), 0)

    def test_first_different_bit_uses_previous_error(self):
        left = screen.reduce_trace(b"\x00", *forecasts())
        right = screen.reduce_trace(b"\x1f", *forecasts())
        # The fourth bit belongs to cell 7 on both paths. Once revealed it
        # moves the next four bits into opposite error bins.
        self.assertEqual([x["count"] for x in left], [0, 0, 4, 0, 0, 0, 3, 1])
        self.assertEqual([x["count"] for x in right], [0, 0, 0, 0, 0, 0, 7, 1])
        cheap = -math.log2(0.75)
        for cells, costly in ((left, "full"), (right, "cold")):
            self.assertEqual(cells[7][costly], 2)
            self.assertAlmostEqual(cells[7]["best"], cheap)
            self.assertAlmostEqual(screen.losses(cells)["best"], 7 + cheap)
        self.assertEqual(screen.losses(left)["best_matrix"], 8)
        self.assertAlmostEqual(screen.losses(right)["best_matrix"], 7 + cheap)

    def test_hindsight_takes_minimum_per_bit(self):
        full, cold, local, fv, cv = forecasts()
        cells = screen.reduce_trace(b"\xf0", [full[3]] * 8, [cold[3]] * 8, local, fv, cv)
        sums = screen.losses(cells)
        cheap = -math.log2(0.75)
        self.assertAlmostEqual(sums["full"], 8 + 4 * cheap)
        self.assertAlmostEqual(sums["cold"], sums["full"])
        self.assertEqual(sums["local"], 8)
        self.assertAlmostEqual(sums["best"], 8 * cheap)
        self.assertAlmostEqual(sums["best_matrix"], 4 + 4 * cheap)

    def test_inconsistent_observers_and_lengths(self):
        for i in range(5):
            paths = forecasts()
            a, b = paths[i][4]
            paths[i][4] = (a, b + 1) if i < 3 else (a + 1, b)
            with self.subTest(path=i), self.assertRaisesRegex(ValueError, "observer"):
                screen.reduce_trace(b"\x00", *paths)
            paths = forecasts()
            paths[i].pop()
            with self.subTest(short=i), self.assertRaises(ValueError):
                screen.reduce_trace(b"\x00", *paths)
        with self.assertRaises(ValueError):
            screen.reduce_trace(b"\x00\x00", *forecasts())


class ScreenTests(unittest.TestCase):
    def test_accounting_and_coverage(self):
        result = screen.summarize(*panel())
        overall = result["overall"]
        self.assertEqual(result["steps"], 5 * 144 * 32768)
        self.assertEqual(result["matched_full_forecasts"], 144 * 2048)
        self.assertEqual(result["matched_states"], 16)
        self.assertEqual(overall["full_charged"], 144 * 4000)
        self.assertEqual(overall["saved_bits"], 16 * 8 * 90)
        self.assertEqual(overall["matched_best_charged"], 144 * 3920)
        self.assertAlmostEqual(overall["raw_pct"], 100 * 80 / 2463.5)
        self.assertEqual(overall["matrix_only_pct"], 3)
        self.assertEqual(overall["two_program_pct"], 100 * (80 - 1536.5) / 4000)
        self.assertEqual(result["pooled_cell_pct"], 0)
        self.assertEqual(result["seed_pct"]["pairs"], [2] * 16)
        self.assertEqual(result["by_world"][0]["saved_bits"], 0)
        self.assertEqual(result["by_world"][8]["matched_pct"], 2.25)
        self.assertEqual([r["count"] for r in result["groups"]], [144 * 256] * 8)

    def test_decision_uses_unrounded_matched_percentage(self):
        for delta in (-2**-20, 0, 2**-20):
            with self.subTest(delta=delta):
                result = screen.summarize(*panel(90 + delta))
                score = result["overall"]["matched_pct"]
                self.assertEqual(result["threshold_pct"], 2)
                self.assertEqual(round(score, 6), 2)
                self.assertEqual(score, 100 * (90 + delta) * 8 / 36000)
                self.assertEqual(result["eligible"], delta >= 0)

    def test_bad_panel_or_group_budget(self):
        rows, groups = panel()
        for bad in (rows[:-1], rows[:-1] + [rows[0]]):
            with self.assertRaisesRegex(ValueError, "home comparison"):
                screen.summarize(bad, groups)
        for bad in (groups[:-1], groups[:-1] + [groups[0]]):
            with self.assertRaisesRegex(ValueError, "group comparison"):
                screen.summarize(rows, bad)
        for field in ("count", "full", "cold", "local", "best", "best_matrix"):
            # Preserve the global total while violating two world budgets.
            bad = [dict(x) for x in groups]
            bad[0][field] += 1
            bad[8][field] -= 1
            with self.subTest(field=field), self.assertRaisesRegex(ValueError, "Groups disagree"):
                screen.summarize(rows, bad)

    def test_impossible_hindsight_costs(self):
        row = dict(full=11, cold=9, local=8, best=6, best_matrix=7)
        for field, value in (("best", 10), ("best_matrix", 9), ("best", 0),
                             ("best_matrix", -1), ("best", math.nan)):
            with self.subTest(field=field, value=value), self.assertRaises(ValueError):
                screen.prices([dict(row, **{field: value})])


if __name__ == "__main__":
    unittest.main()
