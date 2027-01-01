"""Audit the public plasticity archive without fitting scales or running learners.

The recorded hashes support consistency checks. Reconstructing pre-reveal
trajectories, fitted scale values and private states requires a separate replay.
"""
from fractions import Fraction
from hashlib import sha256
import json
from math import isfinite
from pathlib import Path
import re

import numpy as np

from compare import digest
from hiring.controls import check
from plasticity.score import summarize
from plasticity.screen import DEST, FILES


HEX = re.compile(r"[0-9a-f]{64}")
VISITS = 16*9
PREFIXES = (25, 100, 200)
CHARGE = 5504 + Fraction(51200, 65536)
BASE = tuple(range(55))
FOREIGN = tuple(range(55, 79))
MENUS = dict(base=BASE, full=BASE+FOREIGN, null=BASE+tuple(range(79, 103)), foreign=FOREIGN)
# The long-local diagnostic at 103:127 precedes both ablations.
ABLATIONS = {"freeze": 127, "reset": 151}


def _sources(doc):
    check(set(doc["files"]) == set(FILES), "Unexpected source inventory")
    for name, expected in doc["files"].items():
        check(HEX.fullmatch(expected), f"Malformed digest for {name}")
        path = Path(name)
        if name == "build/coupled" and not path.exists():
            continue  # Source-only checkouts omit the compiled worker.
        check(digest(path) == expected, f"Changed source {name}")
    check(doc["evidence"] == {"paths.npz": digest(DEST/"paths.npz")}, "Changed path archive")


def _paths():
    with np.load(DEST/"paths.npz", allow_pickle=False) as archive:
        check(set(archive.files) == {"costs", "hashes", "states", "scales"}, "Bad path inventory")
        costs, hashes, states, scales = (archive[k] for k in ("costs", "hashes", "states", "scales"))
    check(costs.shape == (16, 9, 2, 175, 3) and costs.dtype == np.dtype("<f8")
          and np.all(np.isfinite(costs)), "Invalid prefix costs")
    increments = np.diff(costs, axis=-1, prepend=0.)
    check(np.all((0 < increments) & (increments <= 128*np.array([25, 75, 100]))),
          "Invalid incremental costs")
    for arr, shape in ((hashes, (16, 9, 2, 175)), (states, (16, 9, 2, 3)), (scales, (16, 9, 3))):
        check(arr.shape == shape and arr.dtype == np.dtype("S64") and
              all(HEX.fullmatch(x.decode("ascii")) for x in arr.flat), "Bad digest table")
    check(np.array_equal(scales[:8, :, 0], scales[8:, :, 0]), "Foreign panel repetition drift")
    check(np.all(scales[:, :, 1] == scales[:1, :, 1]), "Historical local scale drift")
    check(np.all(costs[..., 6, :] == np.array(PREFIXES)*8), "Neutral forecast price mismatch")
    neutral = sha256((32768).to_bytes(2, "little")*1600).hexdigest().encode()
    check(np.all(hashes[..., 6] == neutral), "Neutral forecast digest mismatch")
    # The first private refresh is at 256 bits, after the first 200-bit prefix.
    check(np.array_equal(costs[..., 7:31, 0], costs[..., 31:55, 0]),
          "Private scale changed the initial prefix")
    for name, start in ABLATIONS.items():
        check(np.array_equal(costs[..., 55:79, 0], costs[..., start:start+24, 0]),
              f"Foreign and {name} prefixes differ before the intervention")
    return costs, hashes, states, scales


def _duplicates(costs, hashes, scales):
    for w in range(9):
        for phase in range(2):
            by_trace, by_scale = {}, {}
            for s in range(16):
                paths = hashes[s, w, phase]
                for key, prices in zip(paths, costs[s, w, phase], strict=True):
                    check(np.all(abs(prices-by_trace.setdefault(key, prices)) <= 1e-7),
                          "Identical decoded paths have different prices")
                # A native baseline can vary across seeds. Compare a group of
                # eight schedules and rates only when its baseline also matches.
                for scale, start in zip(scales[s, w], (55, 103, 79), strict=True):
                    for offset, baseline in enumerate((1, 5, 6)):
                        first = start + 8*offset
                        key = (scale, paths[baseline])
                        group = paths[first:first+8]
                        check(np.array_equal(group, by_scale.setdefault(key, group)),
                              "Same scale and baseline produced different predictions")


def _decision(doc, costs):
    """Accumulate exact fractions of the recorded binary64 losses."""
    raw = ref = oracle = Fraction(0)
    forward = {k: [Fraction(0) for _ in PREFIXES] for k in (*MENUS, *ABLATIONS)}
    for support, query in costs.reshape(VISITS, 2, 175, 3):
        raw += Fraction(float(query[0, 2]))
        ref += Fraction(min(float(query[j, 2]) for j in MENUS["base"]))
        oracle += Fraction(min(float(query[j, 2]) for j in MENUS["full"]))
        # Python min keeps the first exact support tie. No ablation or query
        # outcome can change the setting selected by the foreign-only menu.
        chosen = {k: min(ids, key=lambda j: support[j, 2]) for k, ids in MENUS.items()}
        for name, start in ABLATIONS.items():
            chosen[name] = start + chosen["foreign"] - FOREIGN[0]
        for name, j in chosen.items():
            for i, loss in enumerate(query[j]):
                forward[name][i] += Fraction(float(loss))
    paid, gain = raw + VISITS*CHARGE, ref-oracle
    totals = dict(pool_bits=raw, paid_bits=paid, ref_bits=ref, oracle_bits=oracle,
                  gain_bits=gain, opportunity_pct=100*gain/paid)
    for name, sums in forward.items():
        for n, value in zip(PREFIXES, sums, strict=True):
            totals[f"{name}_bpb{n}"] = value/(VISITS*n)
    check(all(abs(float(v)-doc["pooled"][k]) <= 1e-7 for k, v in totals.items()),
          "Incorrect gate totals or support selections")
    check(doc["decision"] == ("implement" if 50*gain >= paid else "omit"),
          "Incorrect unrounded opportunity decision")


def _work(doc, costs, hashes, states, scales):
    version = sha256(json.dumps(doc["files"], sort_keys=True).encode()).hexdigest()
    check(len(doc["work"]) == 16 and len(doc["labels"]) == len(set(doc["labels"])) == 175,
          "Missing seeds or path labels")
    check(doc["reused"] == sorted(set(doc["reused"])) and set(doc["reused"]) <= set(range(1, 17)),
          "Invalid resumed seed inventory")
    for i, receipt in enumerate(doc["work"]):
        h = sha256()
        for arr in (costs, hashes, states, scales):
            h.update(arr[i].tobytes())
        check(receipt["seed"] == i+1 and receipt["version"] == version
              and receipt["sha256"] == h.hexdigest() and receipt["steps"] == 9*2*3*51200
              and all(isfinite(receipt[k]) and receipt[k] > 0 for k in ("cpu_s", "elapsed_s")),
              "Invalid saved seed receipt")
    # Count enabled updates only. The implementation still computes shadow
    # arithmetic for the frozen group beyond the 200-bit boundary.
    check(doc["fits"] == 2*VISITS and doc["fit_rows"] == 2*VISITS*8*2*(512-64)
          and doc["shadow_predictions"] == 2*VISITS*1600*168
          and doc["evaluated_coordinates"] == 2*VISITS*65*168*1600
          and doc["enabled_coordinate_updates"] == 2*VISITS*65*(144*1600+24*200),
          "Unexpected fit, prediction or update counts")
    wake = doc["wake"]
    check(wake["seed"] == 16 and wake["matched"] is True and wake["next_predictions"] == 119*8
          and wake["trace"] == states[15, 0, 0, 0].decode()
          and wake["state"] == states[15, 0, 0, 1].decode()
          and all(HEX.fullmatch(wake[k]) for k in ("suffix", "synchronized"))
          and wake["steps"] == (200+119+200)*256
          and doc["steps_with_wake"] == VISITS*2*3*51200 + wake["steps"],
          "Restart or physical step count mismatch")


def verify():
    doc = json.loads((DEST/"summary.json").read_text())
    _sources(doc)
    costs, hashes, states, scales = _paths()
    _duplicates(costs, hashes, scales)
    _decision(doc, costs)
    _work(doc, costs, hashes, states, scales)
    check(all(doc[k] == v for k, v in summarize(costs, hashes, scales).items()), "Changed summary")
    return doc


if __name__ == "__main__":
    result = verify()
    print(result["decision"], result["pooled"]["opportunity_pct"], result["steps_with_wake"])
