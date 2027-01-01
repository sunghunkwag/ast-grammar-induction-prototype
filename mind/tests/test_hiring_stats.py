"""Deterministic accounting fixtures only. No learner, observations or trained state."""
import json
import math
import unittest

from hiring.stats import analyze


ARMS = ("full", "legacy", "local", "frozen", "rule_only", "cold", "solo")


def records(gains=lambda seed: (1, 2, 3)):
    rows = []
    for s in range(1, 17):
        a, b, c = gains(s)
        full = (22, 22-a, 22-a-b, 22-a-b-c)
        legacy = (26, 25.5, 24.5, 23)
        for g in range(1, 5):
            steps = 128 * (2304 * g + 200)
            for arm in ARMS:
                rate = {"full": full, "legacy": legacy}.get(arm, (24,) * 4)[g-1]
                for w in range(9, 15):
                    rows.append(dict(seed=s, generation=g, arm=arm, world=w,
                                     prefix25=25*rate, prefix100=100*rate, raw_bits=200*rate,
                                     steps=steps, program_bits=1536,
                                     charged_bits=200*rate + 1536 + steps/65536))
    return rows


class HiringStatsTests(unittest.TestCase):
    def test_complete_panel_csv_order_and_paired_savings(self):
        data = records()
        result = analyze(data)
        self.assertTrue(result["wall_pass"])
        self.assertEqual(result["seeds"], list(range(1, 17)))
        self.assertEqual(result["learning"]["full"]["qualifying_count"], 16)
        self.assertEqual(result["learning"]["full"]["savings"]["1->4"]["pairs"], [6]*16)
        for key, gain in (("1->2", 0.5), ("2->3", 1), ("3->4", 1.5), ("1->4", 3)):
            contrast = result["full_minus_legacy"][key]
            self.assertEqual(contrast["pairs"], [gain]*16)
            self.assertEqual((contrast["lower"], contrast["upper"]), (gain, gain))
        csv_rows = [{k: str(v) for k, v in row.items()} for row in reversed(data)]
        self.assertEqual(analyze(csv_rows), result)
        json.dumps(result, allow_nan=False)

    def test_prefix_rates_have_equal_weight_and_tariffs_apply_to_final_loss(self):
        data = records()
        for row in data:
            if row["arm"] == "full" and row["generation"] == 1:
                row.update(prefix25=25*4, prefix100=100*8)
        first = analyze(data)["generations"]["1"]["arms"]["full"]
        self.assertEqual(first["raw_bpb"], {"25": 4, "100": 8, "200": 22})
        self.assertAlmostEqual(first["learning_cost"], (4 + 8 + 22) / 3)
        self.assertAlmostEqual(first["charged_bpb"], 22 + (1536 + 128*2504/65536)/200)

    def test_seed_level_student_interval_signs_and_per_kind_contrasts(self):
        data = records()
        for r in data:
            if r["arm"] == "legacy" and r["generation"] == 4:
                # Six world offsets average to zero for each training seed.
                delta = r["seed"] - 8 + 2*(r["world"] - 9) - 5
                rate = 16 + delta
                r.update(prefix25=25*rate, prefix100=100*rate, raw_bits=200*rate,
                         charged_bits=200*rate + 1536 + r["steps"]/65536)
        result = analyze(data)
        g4 = result["generations"]["4"]
        diff = g4["minus_full"]["legacy"]
        self.assertEqual(diff["pairs"], list(range(-7, 9)))
        self.assertEqual((diff["wins"], diff["ties"]), (8, 1))
        self.assertEqual(diff["mean"], 0.5)
        # Sample variance of 16 consecutive integers is 68/3. Never use 96
        # seed/world combinations as independent observations.
        half = 2.131449545559323 * math.sqrt(68/3) / 4
        self.assertAlmostEqual(diff["lower"], 0.5-half)
        self.assertAlmostEqual(diff["upper"], 0.5+half)
        self.assertEqual(g4["by_world"]["9"]["legacy"]["mean"], -4.5)
        self.assertEqual(g4["by_world"]["14"]["legacy"]["mean"], 5.5)
        self.assertEqual(g4["by_world"]["9"]["solo"]["pairs"], [8]*16)
        self.assertFalse(result["checks"]["g4_beats_legacy"])
        self.assertFalse(result["wall_pass"])

    def test_twelve_separate_wins_do_not_imply_twelve_joint_winners(self):
        def disjoint_misses(seed):
            group = (seed - 1) // 4
            return tuple(0 if i == group else i + 1 for i in range(3))

        result = analyze(records(disjoint_misses))
        full = result["learning"]["full"]
        for key in ("1->2", "2->3", "3->4"):
            self.assertEqual(full["savings"][key]["wins"], 12)
            self.assertEqual(full["savings"][key]["ties"], 4)
            self.assertGreater(full["savings"][key]["lower"], 0)
        self.assertEqual(full["qualifying_seeds"], [13, 14, 15, 16])
        self.assertEqual([k for k, v in result["checks"].items() if not v], ["same_twelve_seeds"])
        self.assertFalse(result["wall_pass"])

    def test_positive_gains_must_be_nonshrinking_within_seed(self):
        for misses in (4, 5):
            result = analyze(records(lambda s: (2, 1, 3) if s <= misses else (1, 2, 3)))
            full = result["learning"]["full"]
            self.assertTrue(full["aggregate_nonshrinking"])
            self.assertEqual(full["qualifying_count"], 16-misses)
            self.assertEqual(result["wall_pass"], misses == 4)
        self.assertTrue(analyze(records(lambda _: (1, 1, 1)))["wall_pass"])

    def test_aggregate_and_uncertainty_requirements_are_independent(self):
        for bad, good, failing in (((4, 1, 1), (1, 1, 1), "aggregate_nonshrinking"),
                                   ((-2, 2, 3), (1, 2, 3), "positive_intervals")):
            result = analyze(records(lambda s: bad if s <= 4 else good))
            self.assertEqual(result["learning"]["full"]["qualifying_count"], 12)
            self.assertEqual([k for k, v in result["checks"].items() if not v], [failing])
            self.assertFalse(result["wall_pass"])

    def test_final_control_ties_do_not_pass_strict_superiority(self):
        for arm in ("legacy", "local", "cold", "solo"):
            data = records()
            for row in data:
                if row["arm"] == arm and row["generation"] == 4:
                    row.update(prefix25=400, prefix100=1600, raw_bits=3200,
                               charged_bits=3200 + 1536 + row["steps"]/65536)
            result = analyze(data)
            self.assertFalse(result["checks"][f"g4_beats_{arm}"])
            self.assertFalse(result["wall_pass"])

    def test_fail_closed_on_bad_coverage_prices_and_measurements(self):
        data = records()
        for invalid in (data[:-1], data + [data[0]], data[:-1] + [data[0]]):
            with self.assertRaises(ValueError):
                analyze(invalid)
        for key, bad in (("seed", 0), ("seed", True), ("arm", "other"), ("generation", 5),
                         ("world", 8), ("prefix25", -1), ("prefix25", 3201),
                         ("prefix100", 1), ("prefix100", 4401), ("raw_bits", math.inf),
                         ("prefix25", math.nan), ("charged_bits", math.nan),
                         ("charged_bits", data[0]["charged_bits"] + 1 / 65536),
                         ("steps", data[0]["steps"] - 1), ("program_bits", 1535)):
            with self.subTest(field=key, bad=bad), self.assertRaises(ValueError):
                analyze([dict(data[0], **{key: bad}), *data[1:]])


if __name__ == "__main__":
    unittest.main()
