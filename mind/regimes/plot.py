"""Public chronological and paired views of the registered read policies."""
from hashlib import sha256
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import MaxNLocator, FuncFormatter
import numpy as np

from duration.plot import INK, MUTED, FOREIGN, AVERAGE, PRIVATE, LOCAL, frame

DEST = Path(__file__).with_name("results")
DENY = "#765099"
BASELINES = (("private_regime", "Private mixture", PRIVATE, "o"),
             ("deny", "Reads denied", DENY, "D"),
             ("local_regime", "Local fit", LOCAL, "s"))


def read():
    receipt = json.loads((DEST / "order.json").read_text())
    for name in ("summary.json", "paths.npz"):
        if sha256((DEST / name).read_bytes()).hexdigest() != receipt["files"]["regimes/results/" + name]:
            raise ValueError(f"Changed regime evidence in {name}")
    doc = json.loads((DEST / "summary.json").read_text())
    analysis = receipt["analysis"]
    scores = analysis["scores"][0]

    def check(a, b):
        if not np.allclose(a, b, atol=1e-12, rtol=0):
            raise ValueError("Inconsistent chronological, order or paired evidence")

    indices = [doc["labels"].index(k) for k in ("regime", *(r[0] for r in BASELINES))]
    check(indices, [96, 95, 90, 98])
    with np.load(DEST / "paths.npz", allow_pickle=False) as archive:
        paths = archive["trace"][np.arange(9)[:, None], 1, archive["grown_masks"]]
        prices = np.take(archive["costs"][:, :, 1], indices, axis=2)
    means = (paths / [25, 100, 200]).mean(axis=(0, 2))
    check(means, scores["original"])
    check(means, doc["history"]["means"][:4])
    check(means[-1], scores["mean"][-1])
    controls = (prices[:, :, 1:] / [25, 100, 200]).mean(axis=(0, 1, 3))
    check(controls - means[-1], scores["controls"])

    # Difference first, preserving the registered arithmetic for small gaps.
    gap = prices[:, :, 1:] - prices[:, :, :1]
    window = np.diff(gap, axis=-1, prepend=0.) / [25, 75, 100]
    seeds = window.mean(axis=1)
    panels = (seeds[:8] + seeds[8:]) / 2
    centers = panels.mean(axis=0)
    radii = 2.3646242515927844 * panels.std(axis=0, ddof=1) / np.sqrt(8)
    for i, (key, *_) in enumerate(BASELINES):
        for j, entry in enumerate(doc["windows"][key]):
            check(panels[:, i, j], entry["panel"]["means"])
            check(centers[i, j] + np.array([-1, 1]) * radii[i, j],
                  [entry["panel"]["lower"], entry["panel"]["upper"]])
    return analysis, controls, centers, radii


def scale(extent):
    """Show small differences in labeled powers of ten, with zero kept exact."""
    if 0 < extent < .01:
        exponent = int(np.floor(np.log10(extent)))
        return 10.0 ** -exponent, rf" ($\times 10^{{{exponent}}}$)"
    return 1., ""


def chronology(ax, scores):
    frame(ax, "y")
    values = np.array([scores["original"], scores["mean"]])
    span = np.ptp(values)
    if 0 < span < .0001:
        factor, unit = scale(span)
        values = (values - values[0, 0]) * factor
        caption = "Loss change from chronological R1 in bits per byte" + unit
    else:
        caption = "Mean prefix loss in bits per byte. Lower is better."
    layers = [("Chronological", FOREIGN, "-", "o"), ("All orders, mean", AVERAGE, "--", "s")]
    for i in (1, 0):
        label, color, style, marker = layers[i]
        ax.plot(range(1, 5), values[i], lw=2.5, ls=style, color=color, label=label,
                marker=marker, ms=8.5, mec="white", mew=1.2)
    low, high = values.min(), values.max()
    margin = .16 * (high - low) if high > low else .001
    digits = max(2, int(np.ceil(-np.log10(margin))) + 1)
    ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:.{digits}f}".replace("-", "−")))
    ax.set(xticks=range(1, 5), xlim=(.78, 4.22), ylim=(low - margin, high + margin))
    handles, labels = ax.get_legend_handles_labels()
    ax.legend(handles[::-1], labels[::-1], frameon=False, ncol=2, fontsize=11,
              loc="lower center", bbox_to_anchor=(.5, 1.03), labelcolor="linecolor")
    ax.set_xlabel("History round", fontsize=11, labelpad=6, color=MUTED)
    return caption


def windows(ax, centers, radii):
    frame(ax, "x")
    ax.axvline(0, color=INK, lw=1.2, zorder=1)
    extent = np.max(np.abs(centers) + radii)
    factor, suffix = scale(extent)
    for i, (_, label, color, marker) in enumerate(BASELINES):
        ax.errorbar(centers[i] * factor, np.arange(2, -1, -1) + (.22 - .22 * i),
                    xerr=radii[i] * factor, color=color, fmt=marker, ms=7.5, elinewidth=2.1,
                    mec="white", mew=1.2, label=label)
    bound = 1.08 * extent * factor if extent else .01
    ax.xaxis.set_major_locator(MaxNLocator(nbins=5, steps=[1, 2, 2.5, 5, 10]))
    ax.xaxis.set_major_formatter(FuncFormatter(lambda x, _: f"{x:.4g}".replace("-", "−")))
    ax.set(ylim=(-.52, 2.52), xlim=(-bound, bound), yticks=[2, 1, 0],
           yticklabels=["1–25", "26–100", "101–200"])
    ax.set_xlabel("Bits saved per byte" + suffix, fontsize=11, color=MUTED, labelpad=6)
    ax.legend(loc="lower center", bbox_to_anchor=(.5, 1.03), frameon=False, ncol=3,
              handletextpad=.35, columnspacing=1.05, labelcolor="linecolor", fontsize=10.2)


def table(fig, x, width, headers, rows, formatter):
    cols = np.linspace(x + width * .47, x + width, len(headers) - 1)
    for i, (name, values, color) in enumerate([(headers[0], headers[1:], INK), *rows]):
        y = .279 - .041 * i
        fig.text(x, y, name, color=color, fontsize=10.5, weight="bold")
        for col, value in zip(cols, values, strict=True):
            fig.text(col, y, value if i == 0 else formatter(value), ha="right",
                     color=color, fontsize=10.5, weight="bold" if i == 0 else "regular")


def signed(value):
    return f"{value:+.5g}".replace("-", "−") if value else "0"


def figure(analysis, controls, centers, radii):
    scores = analysis["scores"][0]
    fig = plt.figure(figsize=(15.5, 9.3), facecolor="white")
    fig.text(.041, .934, "Reusing dormant profiles across nine familiar domains",
             weight="bold", color=INK, fontsize=23)
    status = "met" if analysis["chronological"] else "missed"
    fig.text(.042, .884, f"{scores['nonshrinking']:,} of 2,520 orders produced three positive, "
             f"nonshrinking gains. The chronological order {status} this criterion.",
             color=MUTED, fontsize=13)
    caption = chronology(fig.add_axes([.106, .408, .352, .284]), scores)
    windows(fig.add_axes([.604, .408, .353, .284]), centers, radii)
    for x, title, subtitle in (
            (.042, "Loss as donor history accumulates", caption),
            (.537, "Paired savings by query window", "Positive values favor transfer. Rows show query byte positions.")):
        fig.text(x, .805, title, color=INK, fontsize=15.5, weight="bold")
        fig.text(x, .765, subtitle, color=MUTED, fontsize=10.8)

    table(fig, .042, .427, ("Loss in bits per byte", "R1", "R2", "R3", "R4"),
          [("Chronological", scores["original"], FOREIGN),
           ("All orders, mean", scores["mean"], AVERAGE)], lambda x: f"{x:.6f}")
    for i, (_, label, color, _) in enumerate(BASELINES):
        fig.text(.042 + i * .152, .153, f"{label}   {controls[i]:.5f}", fontsize=9.4,
                 weight="bold", color=color)
    table(fig, .537, .42, ("Bits saved per byte", "1–25", "26–100", "101–200"),
          [(b[1], centers[i], b[2]) for i, b in enumerate(BASELINES)], signed)
    fig.text(.042, .084, "Each history round adds 256 bytes per donor. Loss weights the 25, 100 and 200-byte prefix rates equally. All orders use the same queries.",
             color=MUTED, fontsize=11)
    fig.text(.042, .045, "The paired comparison uses 128 bytes per donor and 16 seeds. Bars show descriptive 95% t intervals over eight historical panels.",
             color=MUTED, fontsize=11)
    return fig


if __name__ == "__main__":
    fig = figure(*read())
    fig.savefig(DEST / "curve.png", dpi=128, metadata={"Software": "Matplotlib"})
    plt.close(fig)
