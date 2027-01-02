"""Constructed examples for analysis tests only. No experiment data needed."""
from io import StringIO
from itertools import product
from unittest import TestCase

from . import report


def fixture():
    yield ",".join(report.FIELDS)
    for s, g, t, arm, p in product(report.SEEDS, report.GENERATIONS, range(6), report.ARMS, report.PREFIXES):
        # All conditions share an arbitrary seed and world effect. Gains are 1, 2, 3.
        penalty = {"full": 0, "reset": 2, "scratch": 3}.get(arm, 4)
        raw = p + s * 10 + t + penalty - g * (g - 1) // 2
        yield f"{s},{g},t{t},{arm},{p},{raw},16,65536"


class AnalysisTests(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = list(fixture())

    def test_paired_effects_remove_shared_offsets(self):
        text = report.render(*report.read(StringIO("\n".join(self.rows))))
        self.assertIn("16/16 seeds achieved", text)
        self.assertIn("Overall pilot criterion **pass**", text)
        self.assertIn("| swap minus full | +4.000000 | +4.000000 |", text)
        self.assertIn("| scratch minus reset | +1.000000 | +1.000000 |", text)
        self.assertIn("| full | 281.50000 | 298.50000 |", text)
        self.assertEqual(report.FAMILY, 12)
        self.assertAlmostEqual(report.CRITICAL, 3.036283223)

    def test_same_seed_intersection(self):
        # Each transition improves in at least 12 seeds. Only four pass all three.
        curves = [[9, 9, 7, 4], [9, 8, 8, 5], [9, 8, 6, 6], [9, 8, 6, 3]] * 4
        count, steps, shape = report.wall(curves)
        self.assertEqual(count, 4)
        self.assertTrue(shape)
        self.assertEqual([m for m, _ in steps], [.75, 1.5, 2.25])
        self.assertTrue(all(m > lo for m, lo in steps))
        self.assertFalse(report.rising([2, 1, 3]))
        self.assertTrue(report.rising([1, 1, 1]))

    def test_invalid_rows(self):
        with self.assertRaisesRegex(ValueError, "Missing"):
            report.read(StringIO("\n".join(self.rows[:-1])))
        with self.assertRaisesRegex(ValueError, "Duplicate"):
            report.read(StringIO("\n".join(self.rows[:2] + self.rows[1:2])))
        for field, value in [(5, "nan"), (5, "inf"), (6, "-1"), (7, "-1"), (1, "0"), (3, "extra")]:
            first = self.rows[1].split(",")
            first[field] = value
            with self.subTest(field=field, value=value), self.assertRaises(ValueError):
                report.read(StringIO(self.rows[0] + "\n" + ",".join(first)))
        for field in (5, 6, 7):
            rows = self.rows.copy()
            row = rows[2].split(",")
            row[field] = "0"
            rows[2] = ",".join(row)
            with self.subTest(field=field), self.assertRaisesRegex(ValueError, "Decreasing"):
                report.read(StringIO("\n".join(rows)))
