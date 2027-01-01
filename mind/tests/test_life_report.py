"""Verify the published ledger offline. No checkpoint, binary or network needed."""
import csv
from hashlib import sha256
import json
from pathlib import Path
import struct
import unittest

import life_report as life


class LifetimeReportTests(unittest.TestCase):
    def setUp(self):
        root = Path("results")
        self.report = json.loads((root / "lifetime.json").read_text())
        table = (root / "lifetime.csv").read_bytes()
        receipt = (root / "continued-wake.json").read_bytes()
        self.assertEqual(sha256(table).hexdigest(), self.report["csv_sha256"])
        self.assertEqual(sha256(receipt).hexdigest(), self.report["receipt_sha256"])
        self.receipt = json.loads(receipt)
        self.rows = list(csv.DictReader(table.decode().splitlines()))
        for row in self.rows:
            for key in ("round", "world", "start", "bytes", "steps", "program_bits"):
                row[key] = int(row[key])
            for key in ("raw_bits", "charged_bits", "step_bits", "raw_bits_per_byte", "charged_bits_per_byte"):
                row[key] = float(row[key])

    def test_published_visit_order_and_prices(self):
        life.verify_visits(self.rows)
        self.assertEqual(len(self.rows), 48)
        for row in self.rows:
            self.assertEqual(row["charged_bits"], row["raw_bits"] + 1025)
            self.assertEqual(row["step_bits"], 1)
            for kind in ("raw", "charged"):
                self.assertEqual(row[f"{kind}_bits_per_byte"], row[f"{kind}_bits"]/512)
        for i in (0, 1):
            self.assertEqual(self.report["rounds"][i],
                             dict(round=i+1, **life.totals(self.rows[i*24:i*24+24])))
        self.assertEqual(self.report["total"], life.totals(self.rows))
        self.assertEqual(self.report["total"]["steps"], 3145728)
        self.assertEqual(self.report["total"]["bytes"], 24576)

    def test_wrong_order_rewind_and_repricing_fail(self):
        for field, value in (("world", 20), ("round", 1), ("start", 512),
                             ("charged_bits", 1), ("steps", 0), ("raw_bits", float("nan"))):
            with self.subTest(field=field), self.assertRaises(ValueError):
                life.verify_visits(self.rows[:24] + [{**self.rows[24], field: value}] + self.rows[25:])
        with self.assertRaises(ValueError):
            life.verify_visits(self.rows[:-1])

    def test_receipt_must_bind_the_payload_and_continuation(self):
        r = self.report
        ids = (r["checkpoint_sha256"], r["compressed_bytes"], self.rows[-1]["state_sha256"],
               r["state_bytes"])
        life.verify_receipt(self.receipt, *ids)
        for k, value in (("verified", False), ("state_bytes", 0), ("compressed_bytes", 0),
                         ("checkpoint_sha256", "0"*64), ("identical_next_predictions", 511),
                         ("after_sha256", r["state_sha256"])):
            with self.subTest(field=k), self.assertRaises(ValueError):
                life.verify_receipt({**self.receipt, k: value}, *ids)

    def test_tick_and_history_integrity_with_synthetic_state(self):
        state = bytearray(3258032)
        struct.pack_into("<6I2Q", state, 0, 0x4D494E44, 1, 16, 8, 0, 23, 233472, 912)
        worlds = {}
        for w in range(24):
            worlds[w] = ("test", "development", bytes([w]) * 1536)
            struct.pack_into("<QQ", state, 176 + w*67872, int.from_bytes(bytes([w])*8, "big"),
                             12288 if w < 9 else 8192)
        self.assertEqual(life.verify_state(state, worlds, self.rows), (233472, 912))
        for offset in (24, 32, 176, 184, 176 + 25*67872):
            state[offset] ^= 1
            with self.assertRaises(ValueError):
                life.verify_state(state, worlds, self.rows)
            state[offset] ^= 1


if __name__ == "__main__":
    unittest.main()
