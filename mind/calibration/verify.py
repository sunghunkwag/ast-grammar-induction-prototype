"""Recalculate the calibration gate and fixed support decisions from public prices.

The archive contains endpoint losses. The intermediate prefix receipts can be
checked for consistency but reconstructing them would require the predictions.
"""
import csv
from fractions import Fraction
import json
from pathlib import Path
import re

import numpy as np

from calibration.score import summarize
from calibration.screen import DEST, FILES
from compare import digest
from hiring.controls import check


HEX = re.compile(r"[0-9a-f]{64}")
CHARGE = 5504 + Fraction(51200, 65536)


def _menus():
    """Enumerate the registered choices independently, preserving exact ties."""
    menus = dict(pool=(0,), delayed=(1,), native=tuple(range(6)))
    groups = ("bins", "local", "two_local", "foreign", "both", "permuted", "shuffled_pair")
    offset = 6
    for group in groups:
        size = 24 if group == "bins" else 72
        menus[group] = tuple(range(offset, offset+size))
        offset += size
    menus["base"] = menus["native"] + menus["bins"] + menus["local"] + menus["two_local"]
    menus["full"] = menus["base"] + menus["foreign"] + menus["both"]
    menus["null"] = menus["base"] + menus["permuted"] + menus["shuffled_pair"]
    for name in ("base", "full", "null"):
        # Within a grouping and depth, two pooled heads occupy the first
        # twelve positions and two fresh heads occupy the remaining twelve.
        menus["fresh_"+name] = tuple(j for j in menus[name]
                                     if j in (4, 5) or (j >= 6 and (j-6) % 24 >= 12))
    return menus


def _sources(doc):
    check(set(doc["files"]) == set(FILES), "Unexpected source inventory")
    for name, expected in doc["files"].items():
        check(HEX.fullmatch(expected), f"Malformed digest for {name}")
        path = Path(name)
        if name == "build/coupled" and not path.exists():
            continue  # Compiled workers are absent from a source-only checkout.
        check(digest(path) == expected, f"Changed source {name}")
    check(doc["evidence"] == {k: digest(DEST/k) for k in ("prices.npz", "visits.csv")},
          "Changed calibration evidence")
    if "labels" in doc:
        labels = doc["labels"]
        check(isinstance(labels, list) and len(labels) == len(set(labels)) == 462 and
              all(isinstance(label, str) and label for label in labels), "Invalid path labels")


def _audit(doc, rows, endpoints):
    menus = _menus()
    raw = reference = oracle = Fraction(0)
    for i, (row, (support, query)) in enumerate(zip(rows, endpoints, strict=True)):
        seed, world = divmod(i, 9)
        check((int(row["seed"]), int(row["world"])) == (seed+1, world), "Unexpected visit order")
        for prefix in ("support_", ""):
            check(int(row[prefix+"steps"]) == 3*51200 and
                  all(HEX.fullmatch(row[prefix+k]) for k in ("trace", "state")),
                  "Invalid native work or digest")
        minima, selected = {}, {}
        for name, menu in menus.items():
            # min retains the first exact tie. Select only from the support,
            # then check the query's cumulative price at the same index.
            winner = min(menu, key=support.__getitem__)
            best = min(float(query[j]) for j in menu)
            rates = tuple(float(row[f"{name}_{n}"]) for n in (25, 100, 200))
            a, b, c = rates
            check(float(row[name+"_path"]) == winner and float(row[name+"_best"]) == best
                  and c == query[winner], f"Invalid {name} choice or endpoint at visit {i}")
            check(0 < a <= 25*128 and 0 < b-a <= 75*128 and 0 < c-b <= 100*128
                  and selected.setdefault(winner, rates) == rates,
                  f"Invalid or inconsistent {name} prefix at visit {i}")
            minima[name] = Fraction(best)
        raw += minima["pool"]
        reference += minima["base"]
        oracle += minima["full"]
    paid = raw + len(rows)*CHARGE
    gain = reference - oracle
    totals = dict(pool_bits=raw, paid_bits=paid, ref_bits=reference, oracle_bits=oracle,
                  gain_bits=gain, opportunity_pct=100*gain/paid)
    check(all(abs(float(v)-doc["pooled"][k]) <= 1e-7 for k, v in totals.items()),
          "Changed pooled arithmetic")
    check(doc["decision"] == ("implement" if 50*gain >= paid else "omit"),
          "Incorrect unrounded opportunity gate")


def _restart(doc, rows):
    wake, sample = doc["wake"], rows[15*9]
    check(wake["seed"] == 16 and wake["matched"] is True and wake["next_predictions"] == 119*8
          and wake["trace"] == sample["support_trace"] and wake["state"] == sample["support_state"]
          and all(HEX.fullmatch(wake[k]) for k in ("suffix", "synchronized"))
          and wake["steps"] == (200+119+200)*256
          and doc["steps_with_wake"] == 144*2*3*51200 + wake["steps"],
          "Restart or physical work mismatch")


def verify():
    doc = json.loads((DEST/"summary.json").read_text())
    _sources(doc)
    with (DEST/"visits.csv").open(newline="") as f:
        rows = list(csv.DictReader(f))
    check(len(rows) == 144, "Incomplete visit panel")
    with np.load(DEST/"prices.npz", allow_pickle=False) as archive:
        check(archive.files == ["endpoints"], "Unexpected price archive")
        endpoints = archive["endpoints"]
    check(endpoints.shape == (144, 2, 462) and endpoints.dtype == np.dtype("<f8")
          and np.all((0 < endpoints) & (endpoints <= 25600)), "Invalid endpoint costs")
    _audit(doc, rows, endpoints)
    _restart(doc, rows)
    check(all(doc[k] == value for k, value in summarize(rows).items()), "Changed summary")
    return doc


if __name__ == "__main__":
    result = verify()
    print(result["decision"], result["pooled"]["opportunity_pct"], result["steps_with_wake"])
