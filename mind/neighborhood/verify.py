"""Reconstruct the registered menu choices and gate without opening any stream."""
import csv
from fractions import Fraction
import json
from pathlib import Path

import numpy as np

from compare import digest
from hiring.controls import check
from neighborhood.score import summarize
from neighborhood.screen import DEST, FILES


TOL = 1e-7
NATIVE = ("pool", "ada_delay", "transfer", "cold")
METRICS = ("uniform", "private", "borrowed", "combined", "permuted", "shuffled_mix")
WIDTH = len(NATIVE) + 64*len(METRICS)
# Index order is the tie breaker, including all native paths before retrieval.
REFERENCE = tuple(range(4+2*64))
MENUS = (
    ("reference", "_ref", REFERENCE),
    ("oracle", "", REFERENCE + tuple(range(132, 260))),
    ("null", "_null", REFERENCE + tuple(range(260, 388))),
)


def _match(row, label, value):
    check(abs(float(row[label])-float(value)) <= TOL,
          f"Inconsistent {label} for seed {row['seed']}, home {row['world']}")


def _audit(rows, support, query):
    raw = reference = oracle = Fraction(0)
    for i, row in enumerate(rows):
        seed, world = divmod(i, 9)
        check((int(row["seed"]), int(row["world"])) == (seed+1, world),
              "Unaligned seed and home order")
        for prefix, costs in (("support_", support[i]), ("", query[i])):
            for j, name in enumerate(NATIVE):
                _match(row, prefix+name, costs[j])
            check(all(len(bytes.fromhex(row[prefix+k])) == 32 for k in ("trace", "state")),
                  "Invalid trace or state digest")
        for j, name in enumerate(METRICS):
            _match(row, name, min(query[i, 4+64*j:4+64*(j+1)]))

        # Sum the other eight in home order. Never subtract the held-out
        # support from a grand total, which could alter a near tie.
        other = sum(support[9*seed+w] for w in range(9) if w != world)
        minima = {}
        for name, suffix, menu in MENUS:
            minima[name] = min(query[i, j] for j in menu)
            _match(row, name, minima[name])
            for origin, history in (("own", support[i]), ("held", other)):
                # min keeps the first exact tie. The tolerance is for comparing
                # recorded losses only, never for selecting the winning path.
                chosen = min(menu, key=history.__getitem__)
                _match(row, origin+suffix, query[i, chosen])

        reference += Fraction(float(minima["reference"]))
        oracle += Fraction(float(minima["oracle"]))
        raw += Fraction(float(query[i, 0]))
    paid = raw + len(rows)*(5504 + Fraction(51200, 65536))
    return dict(pool_bits=raw, paid_bits=paid, reference_bits=reference,
                oracle_bits=oracle, gain_bits=reference-oracle)


def verify():
    doc = json.loads((DEST/"summary.json").read_text())
    check(doc["files"] == {k: digest(Path(k)) for k in FILES} and
          doc["evidence"] == {k: digest(DEST/k) for k in ("visits.csv", "losses.npz")},
          "Evidence drift")
    with (DEST/"visits.csv").open(newline="") as f:
        rows = list(csv.DictReader(f))
    check(len(rows) == 16*9, "Incomplete visit table")
    with np.load(DEST/"losses.npz", allow_pickle=False) as archive:
        support, query = archive["support"], archive["query"]
    for table in (support, query):
        check(table.shape == (144, WIDTH) and table.dtype == np.dtype("<f8")
              and np.all(np.isfinite(table)) and np.all((table > 0) & (table <= 25600)),
              "Invalid whole-visit path costs")
    totals = _audit(rows, support, query)
    check(all(abs(float(value)-doc["pooled"][k]) <= TOL for k, value in totals.items()),
          "Incorrect pooled bit totals")
    saved, paid = totals["gain_bits"], totals["paid_bits"]
    check(doc["decision"] == ("implement" if 50*saved >= paid else "omit") and
          abs(float(100*saved/paid)-doc["pooled"]["opportunity_pct"]) <= TOL,
          "Charged gate mismatch")
    summary = summarize(rows)
    check(all(doc[k] == v for k, v in summary.items()), "Summary mismatch")
    wake, sample = doc["wake"], rows[15*9]
    check(wake["seed"] == 16 and wake["matched"] is True and wake["next_predictions"] == 952
          and wake["trace"] == sample["support_trace"] and wake["state"] == sample["support_state"]
          and wake["steps"] == 256*(200+119+200)
          and doc["steps_with_wake"] == 144*2*2*51200 + wake["steps"],
          "Work or restart mismatch")
    return doc


if __name__ == "__main__":
    result = verify()
    print(result["decision"], result["pooled"]["opportunity_pct"], result["steps_with_wake"])
