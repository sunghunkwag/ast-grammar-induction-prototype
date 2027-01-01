"""Verify the public cursor prices and counts without opening any stream.

The archive supports checking consistency of reported rates and selections.
Reconstructing pointer events and pre-reveal timing requires an independent replay.
"""
from fractions import Fraction
from hashlib import sha256
import json
from math import isfinite
from pathlib import Path
import re

import numpy as np

from compare import digest
from cursor.probe import history_summary
from cursor.score import LABELS, summarize
from cursor.screen import DEST, FIELDS, FILES, STEPS, work
from hiring.controls import check


HEX = re.compile(r"[0-9a-f]{64}")
PREFIXES = (25, 100, 200)
VISITS = 16*9
CHARGE = 5504 + Fraction(51200, 65536)
BASE = tuple(range(28))
MENUS = {"base": BASE, "full": BASE+tuple(range(35, 42)), "null": BASE+tuple(range(42, 49))}


def _sources(doc):
    check(set(doc["files"]) == set(FILES), "Unexpected source inventory")
    for name, expected in doc["files"].items():
        check(HEX.fullmatch(expected), f"Malformed digest for {name}")
        path = Path(name)
        if name == "build/coupled" and not path.exists():
            continue  # The compiled worker is absent in a source-only checkout.
        check(digest(path) == expected, f"Changed source {name}")
    check(doc["evidence"] == {"paths.npz": digest(DEST/"paths.npz")}, "Changed path archive")


def _archive():
    check(FIELDS == ("costs", "hashes", "states", "rates", "usage"), "Changed receipt order")
    shapes = dict(costs=(16, 9, 2, 63, 3), hashes=(16, 9, 2, 63), states=(16, 9, 2, 3),
                  rates=(16, 9, 3), usage=(16, 9, 2, 8, 5), grown=(9, 4, 2, 3),
                  grown_hashes=(9, 4, 2), grown_rates=(9, 4))
    with np.load(DEST/"paths.npz", allow_pickle=False) as archive:
        check(sorted(archive.files) == sorted(shapes), "Invalid archive inventory")
        arrays = {k: archive[k] for k in shapes}
    for k, a in arrays.items():
        check(a.shape == shapes[k], f"Wrong {k} dimensions")
        if k in ("costs", "grown"):
            check(a.dtype == np.dtype("<f8") and np.all(np.isfinite(a)), f"Invalid {k} costs")
            added = np.diff(a, axis=-1, prepend=0.)
            check(np.all((added > 0) & (added <= 128*np.array([25, 75, 100]))),
                  "Invalid cumulative prices")
        elif k == "usage":
            check(a.dtype == np.dtype("<i8") and np.all((0 <= a) & (a < 1600)), "Bad usage counts")
        else:
            check(a.dtype == np.dtype("S64") and all(HEX.fullmatch(v.decode()) for v in a.flat),
                  f"Malformed {k} digest")
    neutral = sha256((32768).to_bytes(2, "little")*1600).hexdigest().encode()
    check(np.all(arrays["costs"][..., 6, :] == 8*np.array(PREFIXES))
          and np.all(arrays["hashes"][..., 6] == neutral), "Incorrect neutral forecast")
    return arrays


def _usage(a):
    u = a["usage"]
    carried, mismatch, active, both, active_errors = np.moveaxis(u, -1, 0)
    # Tick zero has no pointer and tick one only permits a new one. Both
    # active and inactive mismatches must be subsets of carried pointers.
    check(np.all((carried <= 1598) & (both <= active) & (both <= carried)
                 & (active_errors <= both) & (active_errors <= mismatch)
                 & (mismatch-active_errors <= carried-both)
                 & (active+carried-both <= 1599)), "Inconsistent pointer usage")
    check(np.all(carried[..., [0, 7]] == 0) and np.all(mismatch[..., 1] == 0),
          "Forbidden carry or mismatch")
    check(np.all(active[..., 0] <= active[..., 1]) and np.all(active[..., 1] <= active[..., 2])
          and np.all(active[..., 7] <= active[..., 4]), "Expanding pointer eligibility lost active ticks")
    # Without an active carried pointer, choosing the best pointer has the
    # same probability as forcing the new one with the same reliability rule.
    for group, fresh in ((1, 0), (2, 0), (4, 7)):
        mask = both[..., group] == 0
        copies = a["hashes"][..., 7::7]
        check(np.array_equal(copies[..., group][mask], copies[..., fresh][mask]),
              "Inactive carry changed a standalone prediction")


def _duplicates(a):
    rates = a["rates"]
    check(np.array_equal(rates[:8, :, 0], rates[8:, :, 0]), "Repeated foreign panel drift")
    check(np.all(rates[:, :, 2] == rates[:1, :, 2]), "Historical local rate drift")
    for w in range(9):
        for phase in range(2):
            prices, copies, counts = {}, {}, {}
            for seed in range(16):
                hashes = a["hashes"][seed, w, phase]
                for key, loss in zip(hashes, a["costs"][seed, w, phase], strict=True):
                    check(np.array_equal(loss, prices.setdefault(key, loss)), "Duplicate price drift")
                foreign, shuffled, local = rates[seed, w]
                # Only the standalone copy has no seed-dependent native mixture.
                keys = (("exact",), ("clean",), ("private",), ("fixed", foreign),
                        ("adapt", foreign), ("adapt", shuffled), ("adapt", local),
                        ("restart", foreign))
                for key, trace, usage in zip(keys, hashes[7::7], a["usage"][seed, w, phase], strict=True):
                    check(copies.setdefault(key, trace) == trace and
                          np.array_equal(counts.setdefault(key, usage), usage), "Repeated rule drift")
            if phase == 1:
                for g, prior in enumerate(a["grown_rates"][w]):
                    for j, name in enumerate(("adapt", "restart")):
                        trace = a["grown_hashes"][w, g, j]
                        loss = a["grown"][w, g, j]
                        check(copies.setdefault((name, prior), trace) == trace and
                              np.array_equal(prices.setdefault(trace, loss), loss),
                              "Repeated history forecast drift")


def _decision(doc, costs):
    raw = Fraction(0)
    minima = {name: Fraction(0) for name in MENUS}
    forward = {name: [Fraction(0) for _ in PREFIXES] for name in MENUS}
    for support, query in costs.reshape(VISITS, 2, 63, 3):
        raw += Fraction(float(query[0, 2]))
        for name, menu in MENUS.items():
            minima[name] += Fraction(min(float(query[j, 2]) for j in menu))
            # min retains the first exact tie in the registered menu order.
            chosen = min(menu, key=lambda j: support[j, 2])
            for i, loss in enumerate(query[chosen]):
                forward[name][i] += Fraction(float(loss))
    paid, gain = raw + VISITS*CHARGE, minima["base"]-minima["full"]
    totals = dict(pool_bits=raw, paid_bits=paid, ref_bits=minima["base"], oracle_bits=minima["full"],
                  gain_bits=gain, opportunity_pct=100*gain/paid)
    for other in ("base", "null"):
        totals[f"oracle_full_vs_{other}_pct"] = 100*(minima[other]-minima["full"])/paid
        totals[f"forward_full_vs_{other}_pct"] = 100*(forward[other][-1]-forward["full"][-1])/paid
    for name, values in forward.items():
        for n, value in zip(PREFIXES, values, strict=True):
            totals[f"{name}_bpb{n}"] = value/(VISITS*n)
    check(all(abs(float(v)-doc["pooled"][k]) <= 1e-7 for k, v in totals.items()),
          "Inconsistent aggregate prices")
    check(doc["decision"] == ("implement" if 50*gain >= paid else "omit"),
          "Incorrect unrounded 2% decision")


def _work(doc, arrays):
    version = sha256(json.dumps(doc["files"], sort_keys=True).encode()).hexdigest()
    check(len(doc["work"]) == 16 and doc["labels"] == list(LABELS) and len(set(LABELS)) == 63,
          "Missing seeds or path labels")
    check(doc["reused"] == sorted(set(doc["reused"])) and set(doc["reused"]) <= set(range(1, 17)),
          "Invalid reused seed inventory")
    for i, receipt in enumerate(doc["work"]):
        h = sha256()
        for key in FIELDS:
            h.update(arrays[key][i].tobytes())
        check(receipt["seed"] == i+1 and receipt["version"] == version and
              receipt["sha256"] == h.hexdigest() and receipt["steps"] == STEPS == 9*2*3*51200
              and all(isfinite(receipt[k]) and receipt[k] > 0 for k in ("cpu_s", "elapsed_s")),
              "Invalid saved seed receipt")
    sample, wake = arrays["states"][15, 0, 0], doc["wake"]
    check(wake["seed"] == 16 and wake["matched"] is True and wake["next_predictions"] == 119*8
          and wake["trace"] == sample[0].decode() and wake["state"] == sample[1].decode()
          and all(HEX.fullmatch(wake[k]) for k in ("suffix", "synchronized"))
          and wake["steps"] == (200+119+200)*256
          and doc["steps_with_wake"] == 16*STEPS + wake["steps"]
          and doc["physical"] == work(), "Restart or physical work mismatch")


def verify():
    doc = json.loads((DEST/"summary.json").read_text())
    _sources(doc)
    arrays = _archive()
    _usage(arrays)
    _duplicates(arrays)
    _decision(doc, arrays["costs"])
    _work(doc, arrays)
    check(doc["history"] == history_summary(arrays["grown"], arrays["costs"]),
          "Changed history results")
    check(all(doc[k] == v for k, v in summarize(arrays["costs"], arrays["hashes"]).items()),
          "Changed screen summary")
    return doc


if __name__ == "__main__":
    result = verify()
    print(result["decision"], result["pooled"]["opportunity_pct"], result["steps_with_wake"])
