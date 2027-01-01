"""Cross sample size with prior strength on the registered phrase queries."""
import json
from math import fsum
from pathlib import Path
import re
import signal
import time

import numpy as np

from compare import cpu, digest, lock
from hiring.controls import check
from hiring.run import interrupt
from innovation.report import HOMES
from innovation.screen import sha
from judge import home
from judge.phrases import bank
from judge.pooling import wire
from phrases import verify
from phrases.mixture import posterior, prior
from phrases.screen import DEST, OFFSETS, mix
from predictive.screen import streams
from renewal.report import write

OUTPUT = DEST/"history.json"
INPUTS = ("phrases/HISTORY.md", "phrases/history.py", "tests/test_phrases_history.py",
          "phrases/verify.py", "phrases/results/summary.json", "phrases/results/paths.npz")
GRIDS = ("mask", "profile")
STEPS = ("1 → 2", "2 → 3", "3 → 4", "Sum")


def weights(training):
    """Return both priors for each destination, sample size g and scale h."""
    x = np.asarray(training, dtype=np.float64)
    check(x.shape == (9, 8, 64) and np.all(np.isfinite(x) & (x >= 0)),
          "Expected historical segment prices")
    result = np.empty((2, 9, 4, 4, 64))
    profiles = np.empty((9, 4), dtype=np.int64)
    for w in range(9):
        other = np.delete(x, w, axis=0)
        for j in range(4):
            rows = other[:, :2*(j+1)].reshape(-1, 64)
            # Compare every eligible historical segment, never a sum,
            # tolerance threshold or any recipient forecast.
            _, index, count = np.unique(rows.T, axis=0, return_inverse=True, return_counts=True)
            size = count[index.reshape(-1)]
            profiles[w, j] = len(count)
            loss = np.array([fsum(col.tolist()) for col in rows.T])
            for k in range(4):
                mass = np.exp2((loss.min()-loss)*((k+1)/(j+1))/128.)
                result[0, w, j, k] = mass/mass.sum()
                equal = mass/size
                result[1, w, j, k] = equal/equal.sum()
            check(np.array_equal(result[0, w, j, j], prior(rows)), "Changed diagonal prior")
    check(np.all(np.diff(profiles, axis=1) >= 0), "A profile split was reversed")
    return result, profiles


def work():
    paths = 2*9*4*4
    ticks = 9*1600
    return dict(native_steps=0, training_segments_reused=72, grid_paths=paths,
                mixture_prices=paths*1600, posterior_entries=paths*1600*64,
                parser_ticks=ticks*64, suffix_ticks=ticks, mask_checks=9*64,
                mask_prices=ticks*64, diagonal_checks=9*4, prefix_checks=9*4*3)


def replay(a, priors):
    """Require all 64 individual mask checks as well as the diagonal replay."""
    costs = np.empty((2, 9, 4, 4, 3))
    tags = np.empty((2, 9, 4, 4), dtype="U64")
    for w, stream in enumerate(streams()):
        y = np.unpackbits(np.frombuffer(stream[OFFSETS[1]:OFFSETS[1]+200],
                                       dtype=np.uint8)).astype(np.int64)
        p = bank(y)[0]
        q = wire(p)
        check(np.array_equal([sha(v, "<u2").encode() for v in q.T], a["hashes"][0, w, 1, 41::2])
              and np.array_equal(home.price(y, q), a["costs"][0, w, 1, 41::2]),
              "Changed chronological parser bank")
        paths = np.column_stack([wire(mix(p, posterior(y, p, b)))
                                 for b in priors[:, w].reshape(-1, 64)])
        costs[:, w] = home.price(y, paths).reshape(2, 4, 4, 3)
        tags[:, w] = np.array([sha(q, "<u2") for q in paths.T]).reshape(2, 4, 4)
    return dict(costs=costs.tolist(), hashes=tags.tolist())


def effects(grid):
    """Equal-weight average of both orders of changing sample and confidence."""
    z = np.asarray(grid, dtype=np.float64)
    check(z.shape == (9, 4, 4) and np.isfinite(z).all(), "Invalid grid")
    j = np.arange(3)
    low, high = z[:, j, j], z[:, j+1, j+1]
    more, stronger = z[:, j+1, j], z[:, j, j+1]
    data = ((more-low)+(high-stronger))/2
    scale = ((stronger-low)+(high-more))/2
    delta = high-low
    steps = np.stack((data, scale, delta), axis=2)
    steps = np.concatenate((steps, steps.sum(axis=1, keepdims=True)), axis=1)
    check(np.allclose(steps[:, :, :2].sum(axis=2), steps[:, :, 2], rtol=0, atol=1e-12)
          and np.allclose(steps[:, -1, 2], z[:, 3, 3]-z[:, 0, 0], rtol=0, atol=1e-12),
          "Sample and confidence effects do not reconstruct the cost increase")
    mean = steps.mean(axis=0)
    omitted = (steps.sum(axis=0)-steps)/8
    bounds = np.stack((omitted.min(axis=0), omitted.max(axis=0)), axis=2)
    _, confidence, total = mean[-1]
    return dict(mean_cost=z.mean(axis=0).tolist(), steps=steps.tolist(), mean=mean.tolist(),
                omit=bounds.tolist(), dominant=bool(confidence > total/2 > 0 and bounds[-1, 1, 0] > 0))


def analyze(a, primary, priors, profiles, record):
    costs = np.asarray(record["costs"], dtype=np.float64)
    tags = np.asarray(record["hashes"])
    check(costs.shape == (2, 9, 4, 4, 3) and tags.shape == costs.shape[:-1]
          and np.isfinite(costs).all() and all(re.fullmatch("[0-9a-f]{64}", x) for x in tags.flat),
          "Invalid replay layout")
    parts = np.diff(costs, prepend=0., axis=-1)
    check(np.all((parts > 0) & (parts <= [3200, 9600, 12800])), "Invalid prefix prices")
    for w in range(9):
        seen = {}
        for tag, price in zip(tags[:, w].flat, costs[:, w].reshape(-1, 3), strict=True):
            check(np.array_equal(seen.setdefault(tag, price), price), "Same path, different cost")
        for j in range(4):
            check(tags[0, w, j, j] == a["grown_hashes"][w, j].decode()
                  and np.array_equal(costs[0, w, j, j], a["grown"][w, j]),
                  "Changed diagonal replay")
    rates = (costs/[25, 100, 200]).mean(axis=-1)
    effective = 1/np.square(priors).sum(axis=-1)
    check(np.all((effective >= 1-1e-12) & (effective <= 64+1e-12)), "Invalid mask count")
    results = dict(profiles=profiles.tolist())
    for k, name in enumerate(GRIDS):
        results[name] = dict(**effects(rates[k]), effective=effective[k].tolist(),
                             mean_effective=effective[k].mean(axis=0).tolist())
    # The primary study reported savings. This diagnosis reports excess cost.
    check(np.allclose(np.array(results["mask"]["mean"])[:3, 2],
                      -np.asarray(primary["history"]["adjacent"]), rtol=0, atol=1e-12),
          "Wrong sign relative to primary savings")
    return results


def render(doc):
    results = doc["results"]
    lines = ["# Separating additional observations from prior confidence", "",
             "The [registered intervention](../HISTORY.md) replays the same nine queries as the [primary study](RESULTS.md). Each row g adds historical segments from the other homes. Each column h sets the strength of their prior evidence. The diagonal of the original grid reproduces all 36 original paths and 108 prefix costs exactly. Positive changes here mean **higher cost**, reversing the sign of the primary savings.", "",
             "Scores give equal weight to raw loss per byte at 25, 100 and 200 bytes. On each diagonal step the observation effect averages both changes in g at fixed h. The confidence effect averages both changes in h at fixed g. Together they reconstruct the cost change at every destination. Omission ranges remove each destination in turn. There is one deterministic trajectory per condition and home, with no seed-level inference.", "",
             "## Distinct historical profiles", "",
             "Profiles match only when all eligible historical segment losses agree exactly. The sensitivity grid assigns each profile one unit of initial mass split evenly across its members before applying historical evidence. Identical historical prices need not imply identical future forecasts.", "",
             "| Destination | g1 | g2 | g3 | g4 |", "| --- | ---: | ---: | ---: | ---: |"]
    for name, row in zip(HOMES, results["profiles"], strict=True):
        lines.append(f"| {name} | "+" | ".join(map(str, row))+" |")
    for key, title in zip(GRIDS, ("Original mass per mask", "Equal starting mass per profile"), strict=True):
        r = results[key]
        sample, confidence, total = r["mean"][-1]
        verdict = "met" if r["dominant"] else "missed"
        lines.extend(["", "## "+title, "",
                      f"Across three steps the mean cost changed by {total:+.7f} bits per byte. Additional observations contributed {sample:+.7f} and confidence contributed {confidence:+.7f}. The dominance criterion was **{verdict}**. It requires a positive total increase, a confidence contribution greater than half the increase and a positive confidence effect after every single omission.", "",
                      "Mean loss in bits per byte, with the mean effective number of masks in parentheses. The effective count is the reciprocal of the sum of squared prior weights.", "",
                      "| Sample | h1 | h2 | h3 | h4 |", "| --- | ---: | ---: | ---: | ---: |"])
        for i, row in enumerate(r["mean_cost"]):
            cells = [f"{v:.7f} ({n:.2f})" for v, n in zip(row, r["mean_effective"][i], strict=True)]
            lines.append(f"| g{i+1} | "+" | ".join(cells)+" |")
        lines.extend(["", "### Means and leave-one-home ranges", "",
                      "| Step | Observations | Confidence | Total change |", "| --- | ---: | ---: | ---: |"])
        for step, row, bounds in zip(STEPS, r["mean"], r["omit"], strict=True):
            cells = [f"{v:+.7f} [{lo:+.7f}, {hi:+.7f}]" for v, (lo, hi) in zip(row, bounds, strict=True)]
            lines.append(f"| {step} | "+" | ".join(cells)+" |")
        lines.extend(["", "### Changes by destination", "",
                      "| Destination | Step | Observations | Confidence | Total change |",
                      "| --- | --- | ---: | ---: | ---: |"])
        for name, rows in zip(HOMES, r["steps"], strict=True):
            for step, row in zip(STEPS, rows, strict=True):
                lines.append(f"| {name} | {step} | "+" | ".join(f"{v:+.7f}" for v in row)+" |")
    w = doc["work"]
    lines.extend(["", "## Verification and cost", "",
                  f"The intervention reused {w['training_segments_reused']} historical segment price vectors and recomputed {w['parser_ticks']:,} dictionary ticks and {w['suffix_ticks']:,} suffix ticks. All {w['mask_checks']} individual query paths matched the primary bank by digest and prefix costs. Repricing these used {w['mask_prices']:,} wire forecasts. The two grids used {w['grid_paths']} paths, {w['posterior_entries']:,} posterior entries and {w['mixture_prices']:,} mixture forecasts. No new native steps were used.",
                  "",
                  f"The run used {doc['cpu_s']:.3f} CPU seconds and {doc['elapsed_s']:.3f} elapsed seconds including the primary archive check. The [receipt](history.json) records the files, prefix costs, digests and diagnostics in grid, destination, g, h order. Run `python3 -m phrases.history` from `mind` for an offline check. Fresh replay requires the original verified home streams and a separate checkout with both secondary result files absent. This exploratory decomposition does not change the implementation decision.", ""])
    return "\n".join(lines)


def main():
    start, used = time.monotonic(), cpu()
    primary = verify.verify()
    files = {name: digest(Path(name)) for name in INPUTS}
    with np.load(DEST/"paths.npz", allow_pickle=False) as f:
        a = dict(f)
    priors, profiles = weights(a["training"])
    if OUTPUT.exists():
        doc = json.loads(OUTPUT.read_text())
        check(doc["files"] == files and doc["work"] == work() and
              analyze(a, primary, priors, profiles, doc["replay"]) == doc["results"],
              "Changed history intervention")
    else:
        with lock():
            signal.signal(signal.SIGTERM, interrupt)
            check(not OUTPUT.exists(), "History intervention already complete")
            record = replay(a, priors)
            result = analyze(a, primary, priors, profiles, record)
            check(files == {name: digest(Path(name)) for name in INPUTS}, "Changed sources")
            doc = dict(files=files, work=work(), replay=record, results=result,
                       elapsed_s=time.monotonic()-start, cpu_s=cpu()-used)
            tmp = OUTPUT.with_suffix(".tmp")
            tmp.write_text(json.dumps(doc, separators=(",", ":"), allow_nan=False)+"\n")
            tmp.replace(OUTPUT)
    write(DEST/"HISTORY.md", render(doc))
    for key in GRIDS:
        print(key, doc["results"][key]["mean"][-1], "dominant", doc["results"][key]["dominant"])


if __name__ == "__main__":
    main()
