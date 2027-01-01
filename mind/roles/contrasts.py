"""Paired effects of removing equally sized sets of predictive positions."""

from fractions import Fraction

import numpy as np

from hiring.controls import check
from innovation.report import HOMES, interval
from innovation.score import group


STAGES = ("Positions", "Cells", "Refit")
PREFIX = (25, 100, 200)


def _check(prices, shape):
    x = np.asarray(prices, dtype=np.float64)
    check(x.shape == shape, "Incomplete alignment panel")
    increments = np.diff(x, axis=-1, prepend=0.)
    check(np.isfinite(x).all() and np.all((increments > 0) & (increments <= [3200, 9600, 12800])),
          "Invalid cumulative prices")
    # Keep exact sums of binary64 prices until computing the descriptive t intervals.
    return np.frompyfunc(Fraction, 1, 1)(x)


def _summary(panel):
    total = panel.sum()
    homes = panel.sum(axis=0)
    seed = [float(v/9) for v in panel.sum(axis=1)]
    omitted = (total-homes)/(16*8)
    return dict(mean=float(total/(16*9)), seeds=seed, panel=group(seed),
                homes=[float(v/16) for v in homes], omit=[float(min(omitted)), float(max(omitted))])


def analyze(prices, base):
    """Compare removal zero with the other seven on the same observations."""
    prices = _check(prices, (16, 9, 3, 8, 3))
    base = _check(base, (16, 9, 3))
    loss = (prices-base[:, :, None, None, :])/np.array(PREFIX, dtype=object)
    excess = loss[..., -1].sum(axis=(0, 1))/(16*9)
    contrast = loss[:, :, :, 0, :] - loss[:, :, :, 1:, :].sum(axis=3)/7
    components = np.diff(contrast, axis=2, prepend=0)
    check(np.array_equal(components.sum(axis=2), contrast[:, :, 2]),
          "Changes do not reconstruct the final contrast")

    def rows(x):
        return [[_summary(x[:, :, i, j]) for j in range(3)] for i in range(3)]

    stats = rows(contrast)
    criteria = []
    for i, penalties in enumerate(excess):
        x = contrast[:, :, i, -1]
        total = x.sum()
        criteria.append(dict(largest=bool(penalties[0] > max(penalties[1:])),
                             threshold=bool(total*10 > 16*9),
                             lower=bool(stats[i][-1]["panel"]["lower"] > 0),
                             omission=bool(total > max(x.sum(axis=0)))))
    return dict(excess=excess.astype(float).tolist(), contrasts=stats, components=rows(components),
                criteria=criteria, specific=all(all(criteria[i].values()) for i in (0, 2)))


def render(results):
    """Render all paired contrasts without changing any intervention choice."""
    verdict = "met" if results["specific"] else "missed"
    lines = ["## Equal-size lag removals", "",
             f"The specificity criterion was **{verdict}**. The table shows mean excess loss at 200 bytes relative to the unmodified dynamic predictor. Values are raw bits per byte. A positive entry means removal raised the cost.", "",
             "| Stage | "+" | ".join(f"r = {j}" for j in range(8))+" |",
             "| --- |"+" ---: |"*8]
    for stage, values in zip(STAGES, results["excess"], strict=True):
        lines.append(f"| {stage} | "+" | ".join(f"{v:+.6f}" for v in values)+" |")
    lines.extend(["", "## Paired contrasts", "",
                  "Each contrast subtracts the average excess of residues 1 through 7 from the excess of residue 0. Positive values mean that removing multiples of eight was more damaging. Prefixes are cumulative. Descriptive 95% t intervals use eight panel means, each pairing seeds eight apart. Omission ranges remove one home at a time. All panels share the same nine homes.", "",
                  "| Stage | Bytes | Mean | Panel 95% | Drop one home |",
                  "| --- | ---: | ---: | ---: | ---: |"])
    for stage, rows in zip(STAGES, results["contrasts"], strict=True):
        for length, row in zip(PREFIX, rows, strict=True):
            lo, hi = row["omit"]
            lines.append(f"| {stage} | {length} | {row['mean']:+.6f} | {interval(row['panel'])} | [{lo:+.6f}, {hi:+.6f}] |")
    lines.extend(["", "Both Positions and Refit must meet all four strict conditions at 200 bytes. Cells is shown for comparison.", "",
                  "| Stage | Zero uniquely largest | Mean > 0.10 | Panel lower > 0 | All omissions > 0 |",
                  "| --- | ---: | ---: | ---: | ---: |"])
    for stage, row in zip(STAGES, results["criteria"], strict=True):
        cells = ["Yes" if row[k] else "No" for k in ("largest", "threshold", "lower", "omission")]
        lines.append(f"| {stage} | "+" | ".join(cells)+" |")

    lines.extend(["", "## Decomposition of the final contrast", "",
                  "The first term changes only positions. The next two terms are the additional effects of updating the cell assignments and refitting the table, respectively. A negative term offsets cost. The terms sum to the Refit contrast before rounding.", "",
                  "| Bytes | Positions | Cell update | Table refit | Total |",
                  "| ---: | ---: | ---: | ---: | ---: |"])
    for j, length in enumerate(PREFIX):
        terms = [rows[j]["mean"] for rows in results["components"]]
        terms.append(results["contrasts"][2][j]["mean"])
        lines.append(f"| {length} | "+" | ".join(f"{v:+.6f}" for v in terms)+" |")

    for label, field, names in (("Destination", "homes", HOMES), ("Seed", "seeds", range(1, 17))):
        headers = [f"{stage} {n}" for stage in STAGES for n in PREFIX]
        lines.extend(["", f"## {label} contrasts", "", f"| {label} | "+" | ".join(headers)+" |",
                      "| --- |"+" ---: |"*9])
        for i, name in enumerate(names):
            values = [r[field][i] for stage in results["contrasts"] for r in stage]
            lines.append(f"| {name} | "+" | ".join(f"{v:+.6f}" for v in values)+" |")
    lines.extend(["", "These repeated home comparisons measure sensitivity to relative lag positions. They cannot distinguish file encoding from periodicity in the process, test absolute starting alignment, or establish generalization to new kinds.", ""])
    return "\n".join(lines)
