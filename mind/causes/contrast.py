"""Offline comparison of stop rules fitted to the same foreign observations."""

from fractions import Fraction
from math import sqrt
from statistics import fmean, stdev

import numpy as np

from innovation.report import HOMES


STAGE, JOINT, MIXTURE, MATCHED, NEVER, THRESHOLD, LOCAL = range(7)
NAMES = ("Stage", "Joint", "Mixture", "Local mixture", "Never", "Threshold", "Local stage")
PRIMARY = [52, 54, 57]
FITS = ((JOINT, STAGE), (MIXTURE, STAGE), (MIXTURE, JOINT))
PAIRS = FITS + tuple((i, j) for i in (STAGE, JOINT, MIXTURE)
                     for j in (NEVER, THRESHOLD, LOCAL, MATCHED)) + ((MATCHED, LOCAL),)


def panel(values):
    """Student interval on the eight paired donor panels, averaging destinations first."""
    if values.shape != (9, 8):
        raise ValueError("Expected nine destinations by eight panels")
    means = [fmean(col) for col in values.T]
    center = fmean(means)
    half = 2.3646242515927844 * stdev(means) / sqrt(8)
    return center, center-half, center+half


def _effect(values):
    mean, low, high = panel(values)
    return f"{mean:+.6f} [{low:+.6f}, {high:+.6f}]"


def diagnostic(history, costs):
    """Use exact sums of the archived binary64 rates and prefix prices at all boundaries."""
    def total(x):
        return sum(map(Fraction, x.ravel().tolist()))

    def savings(x):
        return total(x[..., STAGE])-total(x[..., MIXTURE])

    query = costs[:, :, 1]
    whole = query[..., 2]
    train = savings(history[..., 1])/72
    gain = savings(whole)/(72*200)
    late = (savings(whole)-savings(query[..., 1]))/(72*100)
    local = (total(whole[..., MATCHED])-total(whole[..., MIXTURE]))/(72*200)
    omit = [(savings(whole)-savings(row))/(64*200) for row in whole]
    return dict(train=float(train), gain=float(gain), late=float(late), local=float(local),
                omit=list(map(float, omit)), passed=bool(train > 0 and 2*gain >= train
                and late > 0 and local > 0 and min(omit) > 0))


def _controls(arrays, extra):
    """Align the three original controls to the unique panel axis."""
    bits = arrays["rules"][:8, :, 0, 2].swapaxes(0, 1)
    local = bits @ (1 << np.arange(12))
    threshold = sum(1 << i for i in (2, 5, 8, 11))
    controls = np.stack((np.zeros_like(local), np.full_like(local, threshold), local), axis=2)
    masks = np.concatenate((extra["masks"], controls), axis=2)

    def join(key):
        source = np.take(arrays[key], PRIMARY, axis=3)
        if not np.array_equal(source[:8], source[8:]):
            raise ValueError("Primary controls changed between repeated panels")
        return np.concatenate((extra[key], source[:8].swapaxes(0, 1)), axis=3)

    return masks, join("costs"), join("hashes")


def _history(h):
    out = ["## Historical objectives", "",
           "Each destination excludes itself. The same eight foreign fragments train each method in a "
           "panel. Stage fits stop decisions backwards. Joint tries all 4,096 rules under the same "
           "objective. Mixture tries them under the actual online mixture objective. The width column "
           "averages losses across 32 individual widths. The mixture starts uniformly and updates its "
           "weights after each observation.", "",
           "| Foreign fit | Individual widths | Online mixture |", "| --- | ---: | ---: |"]
    for name, (width, mix) in zip(NAMES[:3], h.mean(axis=(0, 1)), strict=True):
        out.append(f"| {name} | {width:.6f} | {mix:.6f} |")
    out.extend(["", "| Historical savings | Individual widths | Online mixture |",
                "| --- | ---: | ---: |"])
    for i, j in FITS:
        diff = h[:, :, j]-h[:, :, i]
        out.append(f"| {NAMES[i]} vs {NAMES[j]} | {_effect(diff[..., 0])} | {_effect(diff[..., 1])} |")
    return out


def _evaluation(masks, costs, hashes):
    out = ["## Evaluation with the online mixture", "",
           "Each method predicts support and query separately from a fresh private state. Neither "
           "fragment chooses the rule. Never retains one cause. Threshold adds a cause at the first "
           "score of at least two. Local stage and Local mixture use eight historical fragments "
           "from the destination with the corresponding fitting method. The first 25 bytes also "
           "form the first disjoint window.", "",
           "| Fragment | Method | First 25 | First 100 | All 200 | Bytes 26–100 | Bytes 101–200 |",
           "| --- | --- | ---: | ---: | ---: | ---: | ---: |"]
    for label, rows in zip(("Support", "Query"), costs.mean(axis=(0, 1)), strict=True):
        for name, row in zip(NAMES, rows, strict=True):
            rates = [*(row/[25, 100, 200]), *(np.diff(row)/[75, 100])]
            out.append(f"| {label} | {name} | " + " | ".join(f"{v:.6f}" for v in rates) + " |")
    out.extend(["", "## Paired savings and changes", "",
                "Each count is out of 72 destination and panel pairs. Different 12-bit masks can "
                "lead to the same sequence of wire forecasts. Query path changes compare digests "
                "of all 1,600 predictions.", "",
                "| Comparison | Support 200 | Query 200 | Last 100 of query | Changed rules | Changed query paths |",
                "| --- | ---: | ---: | ---: | ---: | ---: |"])
    for i, j in PAIRS:
        diff = costs[:, :, :, j]-costs[:, :, :, i]
        support, query = diff[:, :, 0], diff[:, :, 1]
        rules = np.count_nonzero(masks[..., i] != masks[..., j])
        paths = np.count_nonzero(hashes[:, :, 1, i] != hashes[:, :, 1, j])
        out.append(f"| {NAMES[i]} vs {NAMES[j]} | {_effect(support[..., 2]/200)} | "
                   f"{_effect(query[..., 2]/200)} | {_effect((query[..., 2]-query[..., 1])/100)} | "
                   f"{rules} | {paths} |")
    return out


def _destinations(history, costs, omit):
    out = ["## Savings by destination", "",
           "The first table compares Mixture with Stage under the online mixture objective. "
           "The last column drops that destination from the whole-query comparison.", "",
           "| Destination | History | Support | Query | Last 100 of query | Query omitting destination |",
           "| --- | ---: | ---: | ---: | ---: | ---: |"]
    train = history[:, :, STAGE, 1]-history[:, :, MIXTURE, 1]
    diff = costs[:, :, :, STAGE]-costs[:, :, :, MIXTURE]
    rows = np.column_stack((train.mean(axis=1), diff[..., 2].mean(axis=1)/200,
                            (diff[:, :, 1, 2]-diff[:, :, 1, 1]).mean(axis=1)/100, omit))
    for name, row in zip(HOMES, rows, strict=True):
        out.append(f"| {name} | " + " | ".join(f"{x:+.6f}" for x in row) + " |")
    out.extend(["", "Other whole-query savings separate joint optimization from the change of "
                "objective and compare Mixture with all four controls.", "",
                "| Destination | Joint vs Stage | Mixture vs Joint | vs Never | vs Threshold | vs Local stage | vs Local mixture |",
                "| --- | ---: | ---: | ---: | ---: | ---: | ---: |"])
    for name, q in zip(HOMES, costs[:, :, 1, :, 2], strict=True):
        pairs = ((JOINT, STAGE), (MIXTURE, JOINT), (MIXTURE, NEVER), (MIXTURE, THRESHOLD),
                 (MIXTURE, LOCAL), (MIXTURE, MATCHED))
        vals = ((q[:, j]-q[:, i]).mean()/200 for i, j in pairs)
        out.append(f"| {name} | " + " | ".join(f"{x:+.6f}" for x in vals) + " |")
    return out


def _work(extra, meta):
    counts = extra["vectors"]
    if counts.shape != (90,) or np.any((counts < 1) | (counts > 4096)):
        raise ValueError("Expected one distinct vector count per fragment")
    out = ["## Additional computation", "",
           f"The secondary calculation took {meta['cpu_s']:.2f} CPU seconds and "
           f"{meta['elapsed_s']:.2f} elapsed seconds. The compressed archive uses "
           f"{meta['bytes']:,} bytes. The final invocation reused {len(meta.get('reused', []))} "
           "fragment checkpoints. CPU includes reused measurements and elapsed time covers the "
           "final invocation. The [primary study](RESULTS.md) accounts separately for native "
           "training, restart checks, original searches and growth rounds. No native steps are "
           "added here. Reporting and offline verification are separate.", "",
           "Each fragment uses five schedules at 32 widths. Each forecast has four latent "
           "configurations and one grid price. Each distinct vector of schedules incurs 32 terms "
           "and one price per bit for the mask search. Counts sum distinct vectors within each fragment.", "",
           "| Data | Bits | Forecasts and grid prices each | Configurations | Masks | Vectors | Search terms | Search prices |",
           "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |"]
    for label, n, vec in (("Training", 1024, counts[:72]), ("Evaluation", 1600, counts[72:])):
        bits = len(vec)*n
        codes = bits*32*5
        total = int(vec.sum())
        out.append(f"| {label} | {bits:,} | {codes:,} | {4*codes:,} | {len(vec)*4096:,} | "
                   f"{total:,} | {total*n*32:,} | {total*n:,} |")
    paths = 4*8*18
    out.extend(["", f"Separate from search, repricing four fitted rules on eight panels and 18 "
                f"evaluation fragments generated {paths:,} paths, {paths*1600*32:,} mixture terms and "
                f"{paths*1600:,} wire prices. All 90 sets of residual bins and all five schedules per "
                "width were checked against the primary archive. The retrospective winners on all 18 fragments only "
                "check the primary search. Each transferred rule carries twelve bits."])
    return out


def render(doc, arrays, extra, meta):
    """Build the secondary report from verified receipts without accessing observations."""
    masks, costs, hashes = _controls(arrays, extra)
    history = extra["history"]
    d = diagnostic(history, costs)
    verdict = "met" if d["passed"] else "missed"
    rounds = ", ".join(f"{v:+.6f}" for v in doc["history"]["adjacent"])
    out = ["# Does a better historical objective improve transfer?", "",
           f"Mixture **{verdict} the registered diagnostic criterion**. Relative to Stage it saved "
           f"{d['train']:+.6f} bits per byte on training, {d['gain']:+.6f} over the full query and "
           f"{d['late']:+.6f} over the last 100 query bytes. Against the matched local search it saved "
           f"{d['local']:+.6f} over the full query. The smallest gain over Stage after omitting any "
           f"one destination was {min(d['omit']):+.6f}.", "",
           "The [diagnosis](../GENERALIZATION.md) requires positive historical savings, at least half "
           "that rate over 200 query bytes, positive late and matched local savings, and positive "
           "whole-query savings over Stage in all nine omissions. We apply these tests before rounding. "
           "This home analysis cannot change the primary opportunity decision, authorize native training "
           "or establish transfer to unseen domains.", "",
           "All rates are in raw bits per byte. Lower loss is better. Positive savings favor the first "
           "method. Brackets show descriptive 95% Student intervals over eight paired panel means, each "
           "averaging nine destinations. Seeds 9–16 repeat the first eight panels. We count each panel "
           "once. Shared sources and reused evaluation fragments make these comparisons dependent.", "",
           *_history(history), "", *_evaluation(masks, costs, hashes), "",
           *_destinations(history, costs, d["omit"]), "",
           f"The [primary growth rounds](RESULTS.md) gave adjacent savings of {rounds} bits per byte "
           "in the equally weighted mean of three prefix rates. They used progressively more history. "
           "The fits here all use eight fragments and cannot establish improvement over generations.", "",
           *_work(extra, meta), "",
           "[Receipt](objectives.json) · [Price certificate](objectives.npz) · [Generator](../contrast.py)"]
    return "\n".join(out)+"\n"
