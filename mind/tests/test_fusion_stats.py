"""Synthetic accounting fixtures. No observations or learned programs."""

import json
import math
import unittest

from fusion.stats import ARMS, METHODS, PROGRAM_BITS, analyze


HEADS = ("pool", "agree", "residual", "pool_frozen", "agree_frozen", "residual_frozen",
         "recent", "shuffle", "uniform", "local", "joint", "transfer", "cold", "solo",
         "solo_blend", "solo_local")


def set_rate(row, value):
    row.update(prefix25=25*value, prefix100=100*value, raw_bits=200*value,
               charged_bits=200*value + 5504 + row["steps"]/65536)


def records(gains=lambda method, seed: (1, 2, 3)):
    rows = []
    for seed in range(1, 17):
        for arm in HEADS:
            if arm in HEADS[:3]:
                a, b, c = gains(arm, seed)
                rates = (22, 22-a, 22-a-b, 22-a-b-c)
            elif arm.endswith("_frozen"):
                rates = (14,)*4  # Even a better frozen control must remain diagnostic.
            else:
                rates = (26, 25.5, 24.5, 23) if arm == "recent" else (24,)*4
            for g, value in enumerate(rates, 1):
                for w in range(9, 15):
                    row = dict(seed=seed, generation=g, world=w, arm=arm,
                               steps=256*(2304*g+200), program_bits=5504)
                    set_rate(row, value)
                    rows.append(row)
    return rows


class FusionStatsTests(unittest.TestCase):
    def test_order_diagnostic_frozen_and_csv_round_trip(self):
        self.assertEqual((ARMS, METHODS, PROGRAM_BITS), (HEADS, HEADS[:3], 5504))
        data = records()
        result = analyze(data)
        self.assertTrue(result["wall_pass"])
        self.assertEqual(result["qualified"], list(HEADS[:3]))
        self.assertEqual(result["seeds"], list(range(1, 17)))
        self.assertEqual(set(result["learning"]), set(HEADS))
        self.assertEqual(set(result["generations"]), {"1", "2", "3", "4"})
        for method, decision in result["methods"].items():
            others = set(HEADS) - {method}
            self.assertEqual(decision["required"], list(HEADS[6:]))
            self.assertEqual(set(decision["savings_minus"]), others)
            for label, gain in (("1->2", .5), ("2->3", 1), ("3->4", 1.5), ("1->4", 3)):
                contrast = decision["savings_minus"]["recent"][label]
                self.assertEqual(contrast["pairs"], [gain]*16)
                self.assertEqual((contrast["lower_adj"], contrast["upper_adj"]), (gain, gain))
            for g in result["generations"].values():
                self.assertEqual(set(g["arms"]), set(HEADS))
                self.assertEqual(set(g["minus"][method]), others)
                self.assertEqual(set(g["by_world"]), set(map(str, range(9, 15))))
                for contrasts in g["by_world"].values():
                    self.assertEqual(set(contrasts[method]), others)
            frozen = result["generations"]["4"]["minus"][method][method+"_frozen"]
            self.assertEqual(frozen["pairs"], [-2]*16)
        self.assertEqual(analyze({k: str(v) for k, v in r.items()} for r in reversed(data)), result)
        json.dumps(result, allow_nan=False)

    def test_fresh_prefix_weights_charged_bill_and_paired_intervals(self):
        data = records()
        for row in data:
            if row["arm"] == "pool" and row["generation"] == 1:
                row.update(prefix25=25*4, prefix100=100*8)
            if row["arm"] == "uniform" and row["generation"] == 4:
                set_rate(row, 16 + row["seed"] - 8 + 2*(row["world"]-9) - 5)
        result = analyze(data)
        first = result["generations"]["1"]["arms"]["pool"]
        self.assertEqual(first["raw_bpb"], {"25": 4, "100": 8, "200": 22})
        self.assertAlmostEqual(first["learning_cost"], (4+8+22)/3)
        self.assertAlmostEqual(first["charged_bpb"], 22 + (5504 + 256*2504/65536)/200)
        g4 = result["generations"]["4"]
        diff = g4["minus"]["agree"]["uniform"]
        self.assertEqual(diff["pairs"], list(range(-7, 9)))
        self.assertEqual((diff["wins"], diff["ties"]), (8, 1))
        for suffix, critical in (("", 2.131449545559323), ("_adj", 2.6937393191964856)):
            half = critical * math.sqrt(68/3) / 4
            self.assertAlmostEqual(diff["lower"+suffix], .5-half)
            self.assertAlmostEqual(diff["upper"+suffix], .5+half)
        self.assertEqual(g4["by_world"]["9"]["agree"]["uniform"]["mean"], -4.5)
        self.assertEqual(g4["by_world"]["14"]["agree"]["uniform"]["mean"], 5.5)
        self.assertFalse(result["wall_pass"])

    def test_adjusted_gain_and_same_seed_criteria(self):
        def gains(method, seed):
            if method == "residual":
                return (12 if seed == 1 else 1, 2, 3)
            if method == "agree":
                return tuple(0 if i == (seed-1)//4 else i+1 for i in range(3))
            return (2, 1, 3) if seed <= 4 else (1, 2, 3)

        result = analyze(records(gains))
        self.assertEqual(result["qualified"], ["pool"])
        self.assertEqual(result["learning"]["pool"]["qualifying_count"], 12)
        agree = result["learning"]["agree"]
        self.assertEqual(agree["qualifying_seeds"], [13, 14, 15, 16])
        for key in ("1->2", "2->3", "3->4"):
            self.assertEqual(agree["savings"][key]["wins"], 12)
            self.assertGreater(agree["savings"][key]["lower_adj"], 0)
        for arm, failure in (("agree", "same_twelve_seeds"), ("residual", "positive_intervals_adj")):
            checks = result["methods"][arm]["checks"]
            self.assertEqual([k for k, v in checks.items() if not v], [failure])

    def test_all_ten_controls_require_strict_adjusted_superiority(self):
        for tie in (False, True):
            data = records()
            for row in data:
                if row["generation"] == 4 and row["arm"] in HEADS[6:]:
                    set_rate(row, 16 if tie else 16 + (12 if row["seed"] == 1 else 1))
            result = analyze(data)
            self.assertFalse(result["wall_pass"])
            self.assertEqual(result["qualified"], [])
            for decision in result["methods"].values():
                for arm in HEADS[6:]:
                    self.assertEqual(decision["checks"]["g4_beats_"+arm], not tie)
                    self.assertFalse(decision["checks"]["g4_beats_"+arm+"_adj"])

    def test_coverage_finite_losses_and_budget(self):
        data = records()
        for bad in (data[:-1], data + [data[0]], data[:-1] + [data[0]]):
            with self.assertRaises(ValueError):
                analyze(bad)
        for key, bad in (("seed", True), ("seed", 17), ("generation", 2.5),
                         ("world", 8), ("arm", "unknown"), ("prefix25", -1),
                         ("prefix25", 3201), ("prefix100", 1), ("prefix100", 4401),
                         ("raw_bits", math.inf), ("prefix25", math.nan),
                         ("charged_bits", data[0]["charged_bits"] + 1/65536),
                         ("steps", data[0]["steps"]-1), ("program_bits", 3456)):
            with self.subTest(field=key, value=bad), self.assertRaises(ValueError):
                analyze([dict(data[0], **{key: bad}), *data[1:]])


if __name__ == "__main__":
    unittest.main()
