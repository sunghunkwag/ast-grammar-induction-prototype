"""Synthetic accounting records only. No data streams or learners are used."""

import json
import math
import unittest

from trust.stats import ARMS, analyze


CONTROLS = ("errors", "disagreement", "intercept", "fresh", "frozen", "half",
            "transfer", "cold", "solo", "solo_blend")


def set_rate(row, rate):
    row.update(prefix25=25*rate, prefix100=100*rate, raw_bits=200*rate,
               charged_bits=200*rate + 3456 + row["steps"]/65536)


def records(gains=lambda seed: (1, 2, 3)):
    rows = []
    for s in range(1, 17):
        a, b, c = gains(s)
        joint = (22, 22-a, 22-a-b, 22-a-b-c)
        transfer = (26, 25.5, 24.5, 23)
        for g in range(1, 5):
            for arm in ("joint", *CONTROLS):
                rate = {"joint": joint, "transfer": transfer}.get(arm, (24,)*4)[g-1]
                for w in range(9, 15):
                    row = dict(seed=s, generation=g, arm=arm, world=w,
                               steps=256*(2304*g + 200), program_bits=3456)
                    set_rate(row, rate)
                    rows.append(row)
    return rows


class TrustStatsTests(unittest.TestCase):
    def test_all_arms_csv_pair_order_and_savings(self):
        self.assertEqual(ARMS, ("joint", *CONTROLS))
        data = records()
        result = analyze(data)
        self.assertTrue(result["wall_pass"])
        self.assertEqual(result["seeds"], list(range(1, 17)))
        self.assertEqual(set(result["learning"]), set(ARMS))
        self.assertEqual(set(result["generations"]), {"1", "2", "3", "4"})
        for g in result["generations"].values():
            self.assertEqual(set(g["arms"]), set(ARMS))
            self.assertEqual(set(g["minus_joint"]), set(CONTROLS))
            self.assertEqual(set(g["by_world"]), set(map(str, range(9, 15))))
            for contrasts in g["by_world"].values():
                self.assertEqual(set(contrasts), {"transfer", "solo", "solo_blend"})
        joint = result["learning"]["joint"]
        self.assertEqual(joint["qualifying_count"], 16)
        self.assertEqual(joint["savings"]["1->4"]["pairs"], [6]*16)
        for label, gain in (("1->2", .5), ("2->3", 1), ("3->4", 1.5), ("1->4", 3)):
            contrast = result["joint_minus_transfer"][label]
            self.assertEqual(contrast["pairs"], [gain]*16)
            self.assertEqual((contrast["lower"], contrast["upper"]), (gain, gain))
        csv = [{k: str(v) for k, v in row.items()} for row in reversed(data)]
        self.assertEqual(analyze(csv), result)
        json.dumps(result, allow_nan=False)

    def test_equal_prefix_weights_and_matched_tariff(self):
        data = records()
        for row in data:
            if row["arm"] == "joint" and row["generation"] == 1:
                row.update(prefix25=25*4, prefix100=100*8)
        first = analyze(data)["generations"]["1"]["arms"]["joint"]
        self.assertEqual(first["raw_bpb"], {"25": 4, "100": 8, "200": 22})
        self.assertAlmostEqual(first["learning_cost"], (4 + 8 + 22) / 3)
        self.assertAlmostEqual(first["charged_bpb"], 22 + (3456 + 256*2504/65536)/200)

    def test_seed_level_student_interval_and_world_contrasts(self):
        data = records()
        for row in data:
            if row["arm"] == "solo_blend" and row["generation"] == 4:
                # The world offsets cancel within each seed.
                delta = row["seed"] - 8 + 2*(row["world"] - 9) - 5
                set_rate(row, 16 + delta)
        result = analyze(data)
        g4 = result["generations"]["4"]
        contrast = g4["minus_joint"]["solo_blend"]
        self.assertEqual(contrast["pairs"], list(range(-7, 9)))
        self.assertEqual((contrast["wins"], contrast["ties"]), (8, 1))
        self.assertEqual(contrast["mean"], .5)
        # Sample variance of 16 consecutive integers is 68/3.
        half = 2.131449545559323 * math.sqrt(68/3) / 4
        self.assertAlmostEqual(contrast["lower"], .5 - half)
        self.assertAlmostEqual(contrast["upper"], .5 + half)
        self.assertEqual(g4["by_world"]["9"]["solo_blend"]["mean"], -4.5)
        self.assertEqual(g4["by_world"]["14"]["solo_blend"]["mean"], 5.5)
        self.assertEqual(g4["by_world"]["14"]["solo"]["pairs"], [8]*16)
        self.assertFalse(result["checks"]["g4_beats_solo_blend"])
        self.assertFalse(result["wall_pass"])

    def test_required_controls_and_components_each_block_on_tie(self):
        required = {"transfer", "cold", "fresh", "solo", "solo_blend", "errors", "disagreement"}
        for arm in CONTROLS:
            with self.subTest(arm=arm):
                data = records()
                for row in data:
                    if row["arm"] == arm and row["generation"] == 4:
                        set_rate(row, 16)
                result = analyze(data)
                failed = {k for k, v in result["checks"].items() if not v}
                self.assertEqual(failed, {f"g4_beats_{arm}"} if arm in required else set())
                self.assertEqual(result["wall_pass"], arm not in required)

    def test_disjoint_twelve_wins_do_not_pass(self):
        def disjoint_misses(seed):
            return tuple(0 if i == (seed-1)//4 else i+1 for i in range(3))

        result = analyze(records(disjoint_misses))
        joint = result["learning"]["joint"]
        for label in ("1->2", "2->3", "3->4"):
            self.assertEqual(joint["savings"][label]["wins"], 12)
            self.assertEqual(joint["savings"][label]["ties"], 4)
            self.assertGreater(joint["savings"][label]["lower"], 0)
        self.assertEqual(joint["qualifying_seeds"], [13, 14, 15, 16])
        self.assertEqual([k for k, v in result["checks"].items() if not v], ["same_twelve_seeds"])
        self.assertFalse(result["wall_pass"])

    def test_seed_boundary_aggregate_and_interval_requirements(self):
        for misses in (4, 5):
            result = analyze(records(lambda s: (2, 1, 3) if s <= misses else (1, 2, 3)))
            self.assertEqual(result["learning"]["joint"]["qualifying_count"], 16-misses)
            self.assertEqual(result["wall_pass"], misses == 4)
        self.assertTrue(analyze(records(lambda s: (1, 1, 1)))["wall_pass"])
        for bad, good, failing in (((4, 1, 1), (1, 1, 1), "aggregate_nonshrinking"),
                                   ((-2, 2, 3), (1, 2, 3), "positive_intervals")):
            result = analyze(records(lambda s: bad if s <= 4 else good))
            self.assertEqual(result["learning"]["joint"]["qualifying_count"], 12)
            self.assertEqual([k for k, v in result["checks"].items() if not v], [failing])
            self.assertFalse(result["wall_pass"])

    def test_invalid_records_fail_closed(self):
        data = records()
        for invalid in (data[:-1], data + [data[0]], data[:-1] + [data[0]]):
            with self.assertRaises(ValueError):
                analyze(invalid)
        for key, bad in (("seed", True), ("seed", 17), ("generation", 2.5),
                         ("world", 8), ("arm", "full"), ("prefix25", -1),
                         ("prefix25", 3201), ("prefix100", 1), ("prefix100", 4401),
                         ("raw_bits", math.inf), ("prefix25", math.nan),
                         ("charged_bits", data[0]["charged_bits"] + 1/65536),
                         ("steps", data[0]["steps"]-1), ("program_bits", 3455)):
            with self.subTest(field=key, bad=bad), self.assertRaises(ValueError):
                analyze([dict(data[0], **{key: bad}), *data[1:]])


if __name__ == "__main__":
    unittest.main()
