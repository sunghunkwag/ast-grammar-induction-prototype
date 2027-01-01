"""Audit the signed-filter screen using public receipts and no learner input.

Forecast and filter hashes attest to equality, not how the trajectories were
generated. The extraction, fitting and restart themselves require replay.
"""
from fractions import Fraction
import json
from pathlib import Path
import re

import numpy as np

from compare import digest
from hiring.controls import check
from innovation.score import summarize
from innovation.screen import DEST, FILES


HEX = re.compile(r"[0-9a-f]{64}")
PREFIXES = (25, 100, 200)
BASE = tuple(range(12))
MENUS = {"base": BASE, "full": BASE+tuple(range(12, 18)), "null": BASE+tuple(range(18, 24))}
VISITS = 16*9
CHARGE = 5504 + Fraction(51200, 65536)


def _sources(doc):
    check(set(doc["files"]) == set(FILES), "Incorrect source inventory")
    for name, expected in doc["files"].items():
        check(HEX.fullmatch(expected), f"Malformed source hash for {name}")
        path = Path(name)
        if name == "build/coupled" and not path.exists():
            continue  # A source-only copy need not contain the compiled worker.
        check(digest(path) == expected, f"Changed source {name}")
    check(doc["evidence"] == {"paths.npz": digest(DEST/"paths.npz")}, "Changed path archive")


def _paths():
    with np.load(DEST/"paths.npz", allow_pickle=False) as archive:
        check(set(archive.files) == {"costs", "hashes", "states", "filters"},
              "Unexpected path archive")
        costs, hashes, states, filters = (archive[k] for k in ("costs", "hashes", "states", "filters"))
    check(costs.shape == (16, 9, 2, 24, 3) and costs.dtype == np.dtype("<f8")
          and np.all(np.isfinite(costs)), "Invalid path losses")
    # Each bit's code is in [1,65535]. Check each disjoint increment separately.
    increments = np.diff(costs, axis=-1, prepend=0.)
    check(np.all((0 < increments) & (increments <= 128*np.array([25, 75, 100]))),
          "Invalid cumulative prefix loss")
    for arr, shape in ((hashes, (16, 9, 2, 24)), (states, (16, 9, 2, 2)), (filters, (16, 9, 10))):
        check(arr.shape == shape and arr.dtype == np.dtype("S64") and
              all(HEX.fullmatch(x.decode("ascii")) for x in arr.flat), "Bad digest table")
    check(np.all(filters[:, :, 0] == filters[0, 0, 0]), "Identity filter varies")
    check(np.all(filters[:, :, 1:4] == filters[:1, :, 1:4]), "Local filters vary by seed")
    check(np.array_equal(filters[:8, :, 4:7], filters[8:, :, 4:7]), "Repeated donor panels differ")

    # Within one fragment, two identical decoded trajectories must incur the
    # same raw loss. A duplicated filter is run with the same empty worker.
    for s in range(16):
        for w in range(9):
            by_filter = {}
            for i, key in enumerate(filters[s, w]):
                pair = hashes[s, w, :, 4+2*i:6+2*i]
                check(np.array_equal(pair, by_filter.setdefault(key, pair)), "Duplicate filter drift")
    for w in range(9):
        for phase in range(2):
            by_trace = {}
            for seed in range(16):
                for key, rates in zip(hashes[seed, w, phase], costs[seed, w, phase], strict=True):
                    check(np.all(abs(rates-by_trace.setdefault(key, rates)) <= 1e-7),
                          "Equal decoded predictions have unequal prices")
    return costs, hashes, states, filters


def _decision(doc, costs):
    """Rebuild the whole-query minima and the policies selected on support only."""
    hindsight = {name: Fraction(0) for name in MENUS}
    forward = {name: [Fraction(0) for _ in PREFIXES] for name in MENUS}
    raw = Fraction(0)
    for support, query in costs.reshape(VISITS, 2, 24, 3):
        raw += Fraction(float(query[0, -1]))
        for name, menu in MENUS.items():
            hindsight[name] += Fraction(min(float(query[j, -1]) for j in menu))
            # The first exact support tie wins. No prefix can reselect the path.
            chosen = min(menu, key=lambda j: support[j, -1])
            for k, loss in enumerate(query[chosen]):
                forward[name][k] += Fraction(float(loss))
    ref, best = hindsight["base"], hindsight["full"]
    paid, saved = raw + VISITS*CHARGE, ref-best
    totals = dict(pool_bits=raw, paid_bits=paid, ref_bits=ref, oracle_bits=best,
                  gain_bits=saved, opportunity_pct=100*saved/paid, raw_opportunity_pct=100*saved/raw)
    for name in ("base", "null"):
        totals[f"oracle_full_vs_{name}_pct"] = 100*(hindsight[name]-best)/paid
        totals[f"forward_full_vs_{name}_pct"] = 100*(forward[name][-1]-forward["full"][-1])/paid
    for name, values in forward.items():
        for n, value in zip(PREFIXES, values, strict=True):
            totals[f"{name}_bpb{n}"] = value/(n*VISITS)
    check(all(abs(doc["pooled"][k]-float(v)) <= 1e-7 for k, v in totals.items()),
          "Inconsistent pooled or support-selected costs")
    check(doc["decision"] == ("implement" if 50*saved >= paid else "omit"),
          "Incorrect unrounded 2% decision")


def _work(doc, hashes, states):
    native, transformed = doc["wake"], doc["transformed_wake"]
    for receipt in (native, transformed):
        check(receipt["matched"] is True and receipt["next_predictions"] == (200-81)*8
              and receipt["steps"] == (200+119+200)*256, "Invalid restart receipt")
    check(native["seed"] == 16 and native["trace"] == states[15, 0, 0, 0].decode()
          and native["state"] == states[15, 0, 0, 1].decode()
          and all(HEX.fullmatch(native[k]) for k in ("suffix", "synchronized")),
          "Original support restart mismatch")
    check(transformed["seed"] == 16 and transformed["split_bytes"] == 81
          and all(HEX.fullmatch(transformed[k]) for k in
                  ("trace", "suffix", "state", "checkpoint", "synchronized"))
          and transformed["digests"] == [x.decode() for x in hashes[15, 0, 0, 16:18]],
          "Transformed support restart mismatch")
    steps = VISITS*2*(10+2)*51200
    check(doc["steps_with_wake"] == steps+native["steps"]+transformed["steps"],
          "Physical step count mismatch")


def verify():
    doc = json.loads((DEST/"summary.json").read_text())
    _sources(doc)
    costs, hashes, states, filters = _paths()
    _decision(doc, costs)
    _work(doc, hashes, states)
    check(all(doc[k] == v for k, v in summarize(costs, hashes, filters).items()),
          "Changed innovation summary")
    return doc


if __name__ == "__main__":
    result = verify()
    print(result["decision"], result["pooled"]["opportunity_pct"], result["steps_with_wake"])
