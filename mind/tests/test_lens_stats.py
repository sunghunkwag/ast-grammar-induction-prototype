"""Deterministic synthetic scoring fixtures for the three-method decisions."""

import json
import math
import unittest

from lens.stats import ARMS, METHODS, PROGRAM_BITS, T_ADJ_DF15, analyze


HEADS = ("geometry", "credit", "memory", "geometry_reset", "credit_reset", "memory_reset",
         "geometry_frozen", "credit_frozen", "memory_frozen", "half", "joint", "transfer",
         "cold", "solo", "solo_blend", "solo_geometry", "solo_credit", "solo_memory")


def set_rate(row, rate):
    row.update(prefix25=25*rate, prefix100=100*rate, raw_bits=200*rate,
               charged_bits=200*rate + 3456 + row["steps"]/65536)


def records(gains=lambda arm, seed: (1, 2, 3)):
    rows = []
    for s in range(1, 17):
        for arm in HEADS:
            rates = (26, 25.5, 24.5, 23) if arm == "transfer" else (24,)*4
            if arm in HEADS[:3]:
                a, b, c = gains(arm, s)
                rates = (22, 22-a, 22-a-b, 22-a-b-c)
            for g, rate in enumerate(rates, 1):
                for w in range(9, 15):
                    row = dict(seed=s, generation=g, arm=arm, world=w,
                               steps=256*(2304*g+200), program_bits=3456)
                    set_rate(row, rate)
                    rows.append(row)
    return rows


class LensStatsTests(unittest.TestCase):
    def test_critical_value_by_independent_student_integral(self):
        # t = sqrt(15) tan(theta) gives a density proportional to cos(theta)^14.
        # Integrate from 0 to theta by the even-power reduction formula.
        def integral(theta):
            value = theta
            for n in range(2, 15, 2):
                value = (math.sin(theta)*math.cos(theta)**(n-1) + (n-1)*value) / n
            return value

        theta = math.atan(T_ADJ_DF15 / math.sqrt(15))
        self.assertAlmostEqual(integral(theta)/integral(math.pi/2), 1-.05/3, places=14)

    def test_complete_panel_order_csv_and_all_progress_contrasts(self):
        self.assertEqual((ARMS, METHODS, PROGRAM_BITS), (HEADS, HEADS[:3], 3456))
        data = records()
        result = analyze(data)
        self.assertTrue(result["wall_pass"])
        self.assertEqual(result["qualified"], list(HEADS[:3]))
        self.assertEqual(result["seeds"], list(range(1, 17)))
        self.assertEqual(set(result["learning"]), set(HEADS))
        self.assertEqual(set(result["generations"]), {"1", "2", "3", "4"})
        for method, decision in result["methods"].items():
            others = set(HEADS) - {method}
            self.assertEqual(set(decision["required"]), {method+"_reset", "half", "joint",
                             "transfer", "cold", "solo", "solo_blend", "solo_"+method})
            self.assertEqual(set(decision["savings_minus"]), others)
            for label, gain in (("1->2", .5), ("2->3", 1), ("3->4", 1.5), ("1->4", 3)):
                contrast = decision["savings_minus"]["transfer"][label]
                self.assertEqual(contrast["pairs"], [gain]*16)
                self.assertEqual((contrast["lower_adj"], contrast["upper_adj"]), (gain, gain))
            for g in result["generations"].values():
                self.assertEqual(set(g["arms"]), set(HEADS))
                self.assertEqual(set(g["minus"][method]), others)
                self.assertEqual(set(g["by_world"]), set(map(str, range(9, 15))))
                for contrasts in g["by_world"].values():
                    self.assertEqual(set(contrasts[method]), others)
        csv = [{k: str(v) for k, v in row.items()} for row in reversed(data)]
        self.assertEqual(analyze(csv), result)
        json.dumps(result, allow_nan=False)

    def test_equal_prefix_weights_prices_and_paired_world_means(self):
        data = records()
        for row in data:
            if row["arm"] == "geometry" and row["generation"] == 1:
                row.update(prefix25=25*4, prefix100=100*8)
            if row["arm"] == "cold" and row["generation"] == 4:
                # The six offsets sum to zero within each seed.
                delta = row["seed"] - 8 + 2*(row["world"]-9) - 5
                set_rate(row, 16 + delta)
        result = analyze(data)
        first = result["generations"]["1"]["arms"]["geometry"]
        self.assertEqual(first["raw_bpb"], {"25": 4, "100": 8, "200": 22})
        self.assertAlmostEqual(first["learning_cost"], (4+8+22)/3)
        self.assertAlmostEqual(first["charged_bpb"], 22 + (3456 + 256*2504/65536)/200)
        g4 = result["generations"]["4"]
        diff = g4["minus"]["credit"]["cold"]
        self.assertEqual(diff["pairs"], list(range(-7, 9)))
        self.assertEqual((diff["wins"], diff["ties"]), (8, 1))
        self.assertEqual(diff["mean"], .5)
        for suffix, critical in (("", 2.131449545559323), ("_adj", 2.6937393191964856)):
            half = critical * math.sqrt(68/3) / 4
            self.assertAlmostEqual(diff["lower"+suffix], .5-half)
            self.assertAlmostEqual(diff["upper"+suffix], .5+half)
        self.assertEqual(g4["by_world"]["9"]["credit"]["cold"]["mean"], -4.5)
        self.assertEqual(g4["by_world"]["14"]["memory"]["cold"]["mean"], 5.5)
        self.assertFalse(result["wall_pass"])

    def test_adjusted_contrast_can_fail_only_one_method(self):
        data = records()
        for row in data:
            if row["generation"] != 4:
                continue
            if row["arm"] == "solo_memory":
                set_rate(row, 16 + (12 if row["seed"] == 1 else 1))
            if row["arm"] == "memory_frozen":
                set_rate(row, 14)
        result = analyze(data)
        checks = result["methods"]["memory"]["checks"]
        self.assertEqual([k for k, v in checks.items() if not v], ["g4_beats_solo_memory_adj"])
        self.assertEqual(result["qualified"], ["geometry", "credit"])
        self.assertTrue(result["wall_pass"])

    def test_adjusted_gains_and_same_seed_requirement(self):
        def gains(method, seed):
            if method == "memory":
                return (12 if seed == 1 else 1, 2, 3)
            if method == "credit":
                return tuple(0 if i == (seed-1)//4 else i+1 for i in range(3))
            return (2, 1, 3) if seed <= 4 else (1, 2, 3)

        result = analyze(records(gains))
        self.assertEqual(result["learning"]["geometry"]["qualifying_count"], 12)
        self.assertEqual(result["qualified"], ["geometry"])
        credit = result["learning"]["credit"]
        self.assertEqual(credit["qualifying_seeds"], [13, 14, 15, 16])
        for key in ("1->2", "2->3", "3->4"):
            self.assertEqual(credit["savings"][key]["wins"], 12)
            self.assertGreater(credit["savings"][key]["lower_adj"], 0)
        for name, failure in (("credit", "same_twelve_seeds"), ("memory", "positive_intervals_adj")):
            checks = result["methods"][name]["checks"]
            self.assertEqual([k for k, v in checks.items() if not v], [failure])

    def test_all_required_final_ties_fail(self):
        data = records()
        for row in data:
            if row["generation"] == 4:
                set_rate(row, 16)
        result = analyze(data)
        self.assertFalse(result["wall_pass"])
        self.assertEqual(result["qualified"], [])
        for decision in result["methods"].values():
            for arm in decision["required"]:
                self.assertFalse(decision["checks"]["g4_beats_"+arm])
                self.assertFalse(decision["checks"]["g4_beats_"+arm+"_adj"])

    def test_missing_duplicate_invalid_and_mismatched_records_fail_closed(self):
        data = records()
        for bad in (data[:-1], data + [data[0]], data[:-1] + [data[0]]):
            with self.assertRaises(ValueError):
                analyze(bad)
        for key, bad in (("seed", True), ("seed", 17), ("generation", 2.5),
                         ("world", 8), ("arm", "unknown"), ("prefix25", -1),
                         ("prefix25", 3201), ("prefix100", 1), ("prefix100", 4401),
                         ("raw_bits", math.inf), ("prefix25", math.nan),
                         ("charged_bits", data[0]["charged_bits"] + 1/65536),
                         ("steps", data[0]["steps"]-1), ("program_bits", 3455)):
            with self.subTest(field=key, value=bad), self.assertRaises(ValueError):
                analyze([dict(data[0], **{key: bad}), *data[1:]])


if __name__ == "__main__":
    unittest.main()
