"""Audit the public subset prices, source hashes and registered implementation gate.

Each subset receipt stores the minimum on each fragment and the query price of
its support winner. The 32 individual kernel losses, source streams and native
packets are not in these receipts. Replaying those measurements is separate.
"""
import csv
from fractions import Fraction
from hashlib import sha256
import json
from math import isfinite
from pathlib import Path

import numpy as np

from coalition.score import summarize
from coalition.screen import DEST, FILES
from compare import digest
from hiring.controls import check


NATIVE = ("pool", "ada_delay", "transfer", "cold")
PRICE = 5504 + Fraction(51200, 65536)


def _sources(doc):
    check(set(doc["files"]) == set(FILES), "Unexpected source inventory")
    for name, expected in doc["files"].items():
        check(len(bytes.fromhex(expected)) == 32, f"Malformed source digest for {name}")
        path = Path(name)
        if name == "build/coupled" and not path.exists():
            continue  # A source-only checkout does not contain the native executable.
        check(digest(path) == expected, f"Changed source {name}")
    check(doc["evidence"] == {k: digest(DEST/k) for k in ("visits.csv", "subsets.npz")},
          "Changed coalition receipts")

    priors = {}
    with Path("fusion/results/states.csv").open(newline="") as f:
        for row in csv.DictReader(f):
            key = int(row["seed"]), int(row["generation"])
            raw = bytes.fromhex(row["pool"])
            check(key not in priors and len(raw) == 64*4, "Invalid prior record")
            vector = np.frombuffer(raw, dtype="<f4")
            check(np.all((0 <= vector) & (vector <= 1)), "Invalid pooled lag weight")
            priors[key] = raw
    check(set(priors) == {(s, g) for s in range(1, 17) for g in range(1, 5)},
          "Incomplete prior records")
    for g in range(1, 5):
        check(all(priors[s, g] == priors[1, g] for s in range(2, 17)),
              f"Pooled prior varies across seeds at generation {g}")
    check(sha256(priors[1, 4]).hexdigest() == doc["prior_sha256"], "Prior digest mismatch")


def _choices(row, table):
    """Rebuild each eligible menu in tie order independent of the scoring code."""
    native = []
    for name in NATIVE:
        support, query = float(row["support_"+name]), float(row[name])
        check(0 < support <= 25600 and 0 < query <= 25600, "Invalid native cost")
        native.append((support, query, query))
    # The first two rows are uniform and private. The following 255 are
    # indexed by the ascending nonempty mask of the eight foreign homes.
    base = list(table[:2])
    full = list(table[:2])
    null = list(table[:2])
    permuted = iter(table[257:503])
    for mask in range(1, 256):
        price = table[mask+1]
        full.append(price)
        if mask == 255 or mask & (mask-1) == 0:
            base.append(price)
            null.append(price)
        else:
            null.append(next(permuted))
    check(len(base) == 11 and next(permuted, None) is None, "Bad mask inventory")

    def forward(menu):
        # Python's min keeps the first exact tie. Column two is already
        # priced on the query using the kernel chosen on support.
        return float(min(menu, key=lambda p: p[0])[2])

    values = {"native": forward(native)}
    for label, held, menu in (
        ("ref", "ref_fwd", native+base), ("oracle", "forward", native+full),
        ("null", "null_fwd", native+null), ("external", "external_fwd", full),
        ("external_ref", "external_ref_fwd", base),
    ):
        values[label] = min(float(p[1]) for p in menu)
        values[held] = forward(menu)
    for name, index in (("uniform", 0), ("private", 1), ("foreign", 256),
                        ("all_nine", 503), ("self", 504)):
        values[name], values[name+"_fwd"] = map(float, table[index, 1:])
    for key, cost in values.items():
        check(float(row[key]) == cost,
              f"Changed {key} for seed {row['seed']} home {row['world']}")
    return values["ref"], values["oracle"]


def _gate(doc, rows, prices):
    raw = reference = oracle = Fraction(0)
    for index, row in enumerate(rows):
        seed, world = divmod(index, 9)
        check((int(row["seed"]), int(row["world"])) == (seed+1, world), "Visit order mismatch")
        ref, best = _choices(row, prices[world])
        reference += Fraction(ref)
        oracle += Fraction(best)
        raw += Fraction(float(row["pool"]))
    paid = raw + len(rows)*PRICE
    gain = reference - oracle
    totals = dict(pool_bits=raw, paid_bits=paid, ref_bits=reference, oracle_bits=oracle,
                  gain_bits=gain, opportunity_pct=100*gain/paid, raw_opportunity_pct=100*gain/raw)
    check(all(abs(float(v)-doc["pooled"][k]) <= 1e-7 for k, v in totals.items()),
          "Pooled arithmetic mismatch")
    check(doc["decision"] == ("implement" if 50*gain >= paid else "omit"),
          "Exact opportunity decision mismatch")


def _work(doc, rows, prices):
    schedules, distinct = doc["unique_schedules"], doc["distinct"]
    check(len(schedules) == len(distinct) == 9, "Missing destination counters")
    for n, counts, table in zip(schedules, distinct, prices, strict=True):
        # Equal schedules must have identical compact prices. Several different
        # trajectories can have the same loss, so these are lower bounds only.
        check(type(n) is int and len(np.unique(table, axis=0)) <= n <= 505 and len(counts) == 2,
              "Inconsistent schedule count")
        for k, col in zip(counts, (table[:, 0], table[:, 1:]), strict=True):
            check(type(k) is int and np.unique(col).size <= k <= 32*n,
                  "Inconsistent distinct forecast count")
    count = 2*sum(schedules)  # Shared across seeds, separate support and query.
    expected = dict(used_pairs=count*sum(range(1600)),
                    computed_pairs=count*sum(200*(end-1) for end in range(200, 1601, 200)),
                    kernel_terms=count*1600*257*8*2, retrieval_forecasts=count*1600*32)
    check(all(doc[k] == v for k, v in expected.items()), "Search work mismatch")
    check(all(isfinite(doc[k]) and doc[k] > 0 for k in ("cpu_s", "elapsed_s")), "Invalid timing")
    sample, wake = rows[15*9], doc["wake"]
    check(wake["seed"] == 16 and wake["matched"] is True and wake["next_predictions"] == 119*8
          and wake["trace"] == sample["support_trace"] and wake["state"] == sample["support_state"]
          and all(len(bytes.fromhex(wake[k])) == 32 for k in ("suffix", "synchronized"))
          and wake["steps"] == (200+119+200)*256
          and doc["steps_with_wake"] == 144*2*2*51200 + wake["steps"],
          "Restart or physical step count mismatch")


def verify():
    doc = json.loads((DEST/"summary.json").read_text())
    _sources(doc)
    with (DEST/"visits.csv").open(newline="") as f:
        rows = list(csv.DictReader(f))
    check(len(rows) == 144, "Incomplete visit panel")
    with np.load(DEST/"subsets.npz", allow_pickle=False) as archive:
        check(archive.files == ["prices"], "Unexpected subset archive")
        prices = archive["prices"]
    check(prices.shape == (9, 505, 3) and prices.dtype == np.dtype("<f8")
          and np.all((0 < prices) & (prices <= 25600)) and np.all(prices[:, :, 1] <= prices[:, :, 2]),
          "Invalid support, query or support-chosen prices")
    _gate(doc, rows, prices)
    _work(doc, rows, prices)
    check(all(doc[k] == value for k, value in summarize(rows).items()), "Changed summary")
    return doc


if __name__ == "__main__":
    result = verify()
    print(result["decision"], result["pooled"]["opportunity_pct"], result["steps_with_wake"])
