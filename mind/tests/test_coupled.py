"""Offline fixtures for the matched interaction-layer decision."""

import json
import math
import unittest

from coupled.stats import ARMS, GENERATIONS, PROGRAM_BITS, SEEDS, WORLDS, analyze


SHARED = ("pool", "joint", "transfer", "cold", "solo", "solo_blend", "solo_local")
VARIANTS = ("ada", "norm", "shrink")
HEADS = SHARED + (
    "ada", "ada_self", "ada_delay", "ada_reset", "ada_frozen",
    "norm", "norm_self", "norm_delay", "norm_reset", "norm_frozen",
    "shrink", "shrink_self", "shrink_delay", "shrink_reset", "shrink_frozen",
    "solo_ada", "solo_norm", "solo_shrink",
)


def set_rate(row, rate):
    row.update(prefix25=25*rate, prefix100=100*rate, raw_bits=200*rate,
               charged_bits=200*rate + 14752 + row["steps"]/65536)


def records(gains=lambda arm, seed: (1, 2, 3)):
    rows = []
    for seed in range(1, 17):
        for arm in HEADS:
            if arm in VARIANTS:
                a, b, c = gains(arm, seed)
                rates = (20, 20-a, 20-a-b, 20-a-b-c)
            else:
                # Frozen is deliberately better than every successful method.
                rates = (10,) * 4 if arm.endswith("_frozen") else (17,) * 4
            for g, rate in enumerate(rates, 1):
                for w in range(9, 15):
                    row = dict(seed=seed, generation=g, world=w, arm=arm,
                               steps=256*(2304*g+200), program_bits=14752)
                    set_rate(row, rate)
                    rows.append(row)
    return rows


class CoupledTests(unittest.TestCase):
    def test_matched_csv_panel_and_frozen_diagnostics(self):
        self.assertEqual(ARMS, HEADS)
        self.assertEqual(PROGRAM_BITS, 14752)
        self.assertEqual(SEEDS, tuple(range(1, 17)))
        self.assertEqual(GENERATIONS, (1, 2, 3, 4))
        self.assertEqual(WORLDS, tuple(range(9, 15)))
        rows = records()
        self.assertEqual(len(rows), 9600)
        result = analyze({k: str(v) for k, v in r.items()} for r in reversed(rows))
        json.dumps(result, allow_nan=False)
        self.assertEqual(result["qualified"], list(VARIANTS))
        self.assertTrue(result["wall_pass"])
        self.assertEqual(result["seeds"], list(SEEDS))
        self.assertEqual(set(result["learning"]), set(HEADS))
        for m in VARIANTS:
            decision = result["methods"][m]
            controls = [*SHARED, m+"_self", m+"_delay", m+"_reset", "solo_"+m]
            self.assertEqual(decision["required"], controls)
            self.assertEqual(decision["savings_minus"]["pool"]["1->4"]["pairs"], [6]*16)
            for generation in result["generations"].values():
                self.assertEqual(set(generation["arms"]), set(HEADS))
                self.assertEqual(set(generation["minus"][m]), set(HEADS)-{m})
            diff = result["generations"]["4"]["minus"][m][m+"_frozen"]
            self.assertEqual(diff["pairs"], [-4]*16)

    def test_prefix_weighting_and_intervals_over_seeds(self):
        rows = records()
        for r in rows:
            if r["arm"] == "pool" and r["generation"] == 1:
                r.update(prefix25=25*3, prefix100=100*7)
            if r["arm"] == "solo_blend" and r["generation"] == 4:
                set_rate(r, 16 + (r["seed"]-8.5)/8 + (r["world"]-11.5)/2)
        result = analyze(rows)
        first = result["generations"]["1"]["arms"]["pool"]
        self.assertEqual(first["raw_bpb"], {"25": 3., "100": 7., "200": 17.})
        self.assertEqual(first["learning_cost"], 9.)
        self.assertEqual(first["charged_bpb"], 17 + (14752 + 256*2504/65536)/200)
        g4 = result["generations"]["4"]
        contrast = g4["minus"]["ada"]["solo_blend"]
        self.assertEqual(contrast["pairs"], [2+(s-8.5)/8 for s in SEEDS])
        for suffix, critical in (("", 2.131449545559323), ("_adj", 2.6937393191964856)):
            half = critical * math.sqrt(68/3) / 32
            self.assertAlmostEqual(contrast["lower"+suffix], 2-half)
            self.assertAlmostEqual(contrast["upper"+suffix], 2+half)
        self.assertEqual(g4["by_world"]["9"]["ada"]["solo_blend"]["mean"], .75)
        self.assertEqual(g4["by_world"]["14"]["ada"]["solo_blend"]["mean"], 3.25)

    def test_joint_seed_count_and_adjusted_gain_bounds(self):
        def gains(arm, seed):
            if arm == "ada":
                return (2, 1, 3) if seed <= 4 else (1, 2, 3)
            if arm == "norm":
                return tuple(0 if (seed-1)//4 == i else i+1 for i in range(3))
            return (12 if seed == 1 else 1, 2, 3)

        result = analyze(records(gains))
        self.assertEqual(result["qualified"], ["ada"])
        self.assertEqual(result["learning"]["ada"]["qualifying_count"], 12)
        norm = result["learning"]["norm"]
        self.assertEqual(norm["qualifying_seeds"], [13, 14, 15, 16])
        for key in ("1->2", "2->3", "3->4"):
            self.assertEqual(norm["savings"][key]["wins"], 12)
            self.assertGreater(norm["savings"][key]["lower_adj"], 0)
        for m, failure in (("norm", "same_twelve_seeds"), ("shrink", "positive_intervals_adj")):
            checks = result["methods"][m]["checks"]
            self.assertEqual([k for k, v in checks.items() if not v], [failure])

    def test_aggregate_and_method_specific_requirements(self):
        def gains(arm, seed):
            if arm == "ada":
                return (4, 1, 2) if seed <= 4 else (1, 1, 2)
            return (2, 2, 2)

        rows = records(gains)
        for r in rows:
            if r["generation"] == 4 and r["arm"] == "solo_norm":
                set_rate(r, 14)
        result = analyze(rows)
        self.assertEqual(result["qualified"], ["shrink"])
        self.assertEqual(result["learning"]["ada"]["qualifying_count"], 12)
        self.assertFalse(result["methods"]["ada"]["checks"]["aggregate_nonshrinking"])
        self.assertFalse(result["methods"]["norm"]["checks"]["g4_beats_solo_norm_adj"])

    def test_all_eleven_final_controls_require_strict_wider_bounds(self):
        for tie in (False, True):
            rows = records()
            for r in rows:
                if r["generation"] == 4 and r["arm"] not in VARIANTS:
                    set_rate(r, 14 if tie else 14 + (12 if r["seed"] == 1 else 1))
            result = analyze(rows)
            self.assertFalse(result["wall_pass"])
            self.assertEqual(result["qualified"], [])
            for decision in result["methods"].values():
                self.assertEqual(len(decision["required"]), 11)
                for control in decision["required"]:
                    self.assertEqual(decision["checks"]["g4_beats_"+control], not tie)
                    self.assertFalse(decision["checks"]["g4_beats_"+control+"_adj"])

    def test_reject_unmatched_panels_prices_and_nonfinite_values(self):
        rows = records()
        for invalid in (rows[:-1], rows + [rows[0]], rows[:-1] + [rows[0]]):
            with self.assertRaises(ValueError):
                analyze(invalid)
        for key, bad in (("seed", True), ("seed", 17), ("generation", .5), ("world", 8),
                         ("arm", "ada_delayed"), ("steps", rows[0]["steps"]-1),
                         ("program_bits", 5504), ("prefix25", -1), ("prefix25", 3201),
                         ("prefix100", 1), ("prefix100", 11000), ("raw_bits", math.inf),
                         ("raw_bits", 15000), ("charged_bits", rows[0]["charged_bits"]+1/65536),
                         ("prefix25", "nan")):
            with self.subTest(field=key, value=bad), self.assertRaises(ValueError):
                analyze([dict(rows[0], **{key: bad}), *rows[1:]])


if __name__ == "__main__":
    unittest.main()
