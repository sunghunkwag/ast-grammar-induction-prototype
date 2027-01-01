"""Plot chronological transfer and paired adaptation from published prices only."""
from hashlib import sha256
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import MaxNLocator, FormatStrFormatter
import numpy as np


DEST = Path(__file__).with_name("results")
INK, MUTED, LINE = "#112E44", "#485F72", "#DDE5EA"
FOREIGN, AVERAGE, PRIVATE, LOCAL = "#145DA0", "#596879", "#007567", "#B3451C"


def read():
    receipt = json.loads((DEST / "order.json").read_text())
    for name in ("summary.json", "paths.npz"):
        if sha256((DEST / name).read_bytes()).hexdigest() != receipt["files"]["duration/results/" + name]:
            raise ValueError(f"Changed duration evidence in {name}")
    doc = json.loads((DEST / "summary.json").read_text())
    analysis = receipt["analysis"]
    scores = analysis["scores"][0]

    def check(a, b):
        if not np.allclose(a, b, atol=1e-12, rtol=0):
            raise ValueError("Inconsistent order, history or window prices")

    with np.load(DEST / "paths.npz", allow_pickle=False) as a:
        path = a["trace"][np.arange(9)[:, None], 1, a["grown_masks"]]
        costs = np.take(a["costs"][:, :, 1], [84, 83, 86], axis=2)
    means = (path / [25, 100, 200]).mean(axis=(0, 2))
    check(means, scores["original"])
    check(means, doc["history"]["means"][:4])
    check(means[-1], scores["mean"][-1])
    controls = (costs[:, :, 1:] / [25, 100, 200]).mean(axis=(0, 1, 3))
    check(controls - means[-1], np.take(scores["controls"], [0, 2]))

    # The paired rule uses one segment per donor. It is distinct from round four.
    window = np.diff(costs, axis=-1, prepend=0.) / [25, 75, 100]
    deltas = (window[:, :, 1:] - window[:, :, :1]).mean(axis=1)
    panels = (deltas[:8] + deltas[8:]) / 2
    centers = panels.mean(axis=0)
    radii = 2.3646242515927844 * panels.std(axis=0, ddof=1) / np.sqrt(8)
    for i, name in enumerate(("private_hazard", "local_duration")):
        for j, entry in enumerate(doc["windows"][name]):
            check(panels[:, i, j], entry["panel"]["means"])
            check(centers[i, j] + np.array([-1, 1]) * radii[i, j],
                  [entry["panel"]["lower"], entry["panel"]["upper"]])
    return analysis, controls, window.mean(axis=(0, 1)), radii


def frame(ax, grid):
    ax.spines[:].set_visible(False)
    ax.tick_params(colors=MUTED, labelsize=11, pad=7, length=0)
    ax.grid(axis=grid, color=LINE, lw=.9)
    ax.set_axisbelow(True)
    axis = ax.yaxis if grid == "y" else ax.xaxis
    axis.set_major_locator(MaxNLocator(nbins=5, steps=[1, 2, 2.5, 5, 10]))
    axis.get_offset_text().set_visible(False)


def tick_format(values):
    span = np.ptp(values)
    digits = 3 if span == 0 else max(2, min(8, int(np.ceil(-np.log10(span / 10)))))
    return FormatStrFormatter(f"%.{digits}f")


def history(ax, scores):
    frame(ax, "y")
    layers = [("Mean of all orders", "mean", AVERAGE, "--", "s"),
              ("Chronological", "original", FOREIGN, "-", "o")]
    for name, key, color, line, mark in layers:
        ax.plot(range(1, 5), scores[key], lw=2.5, ls=line, color=color, label=name,
                marker=mark, ms=9, mec="white", mew=1.2)
    values = np.array([scores["mean"], scores["original"]])
    ax.yaxis.set_major_formatter(tick_format(values))
    ax.set(xticks=range(1, 5), xlim=(.77, 4.23))
    ax.margins(y=.18)
    handles, labels = ax.get_legend_handles_labels()
    ax.legend(handles[::-1], labels[::-1], loc="lower center", bbox_to_anchor=(.5, 1.02),
              frameon=False, ncol=2, labelcolor="linecolor", fontsize=11)
    ax.set_xlabel("History round", fontsize=11, labelpad=6, color=MUTED)


def windows(ax, rates, radii):
    frame(ax, "x")
    delta = rates[1:] - rates[0]
    ax.axvline(0, color=INK, lw=1.2, zorder=1)
    for i, (name, color, marker) in enumerate((("Private hazard", PRIVATE, "o"),
                                               ("Local duration", LOCAL, "s"))):
        ax.errorbar(delta[i], np.arange(2, -1, -1) + (.14 if i == 0 else -.14),
                    xerr=radii[i], color=color, fmt=marker, ms=8, elinewidth=2.2,
                    mec="white", mew=1.2, label=name)
    extent = np.max(np.abs(delta) + radii)
    bound = 1.1 * extent if extent else .001
    ax.xaxis.set_major_formatter(tick_format([-bound, bound]))
    ax.set(ylim=(-.52, 2.52), xlim=(-bound, bound), yticks=[2, 1, 0],
           yticklabels=["1–25", "26–100", "101–200"])
    ax.set_xlabel("Bits saved per byte", fontsize=11, color=MUTED, labelpad=6)
    ax.legend(loc="lower center", bbox_to_anchor=(.5, 1.02), frameon=False, ncol=2,
              labelcolor="linecolor", fontsize=11)


def table(fig, x, width, labels, rows):
    positions = np.linspace(x + width * .47, x + width, len(labels))
    for i, (name, values, color) in enumerate(rows):
        y = .274 - .043 * i
        fig.text(x, y, name, color=color, fontsize=10.6, weight="bold")
        for col, value in zip(positions, values, strict=True):
            fig.text(col, y, value if i == 0 else f"{value:.5f}", ha="right",
                     color=color, fontsize=10.6, weight="bold" if i == 0 else "regular")


def figure(analysis, controls, rates, radii):
    scores = analysis["scores"][0]
    fig = plt.figure(figsize=(14.5, 8.8), facecolor="white")
    fig.text(.042, .934, "Duration transfer across nine familiar domains",
             weight="bold", color=INK, fontsize=23)
    count = scores["nonshrinking"]
    status = "met" if analysis["chronological"] else "missed"
    fig.text(.043, .884, f"{count:,} of 2,520 orders produced three positive, nonshrinking gains. "
             f"The chronological order {status} this criterion.", color=MUTED, fontsize=13)
    for x, title, caption in (
            (.043, "How loss changes with more history", "Mean prefix loss in bits per byte. Lower is better."),
            (.542, "Savings in separate query windows", "Positive values favor transfer. Rows show query byte positions.")):
        fig.text(x, .804, title, color=INK, fontsize=15.5, weight="bold")
        fig.text(x, .765, caption, color=MUTED, fontsize=10.8)
    history(fig.add_axes([.116, .412, .348, .28]), scores)
    windows(fig.add_axes([.611, .412, .344, .28]), rates, radii)

    rounds = ("R1", "R2", "R3", "R4")
    table(fig, .043, .43, rounds, [
        ("Loss in bits per byte", rounds, INK),
        ("Chronological", scores["original"], FOREIGN),
        ("Mean of all orders", scores["mean"], AVERAGE)])
    fig.text(.043, .145, f"Private hazard   {controls[0]:.5f}", color=PRIVATE, fontsize=10.6, weight="bold")
    fig.text(.267, .145, f"Local duration   {controls[1]:.5f}", color=LOCAL, fontsize=10.6, weight="bold")
    spans = ("1–25", "26–100", "101–200")
    table(fig, .542, .417, spans, [
        ("Loss in bits per byte", spans, INK),
        ("Transfer", rates[0], FOREIGN),
        ("Private hazard", rates[1], PRIVATE),
        ("Local duration", rates[2], LOCAL)])

    fig.text(.043, .078, "Each round adds 256 bytes per donor. Loss averages the 25, 100 and 200-byte prefix rates equally. All orders share the same queries.",
             color=MUTED, fontsize=11)
    fig.text(.043, .038, "The paired window test uses 128 bytes per donor and 16 seeds. Bars show descriptive 95% t intervals over eight historical panels.",
             color=MUTED, fontsize=11)
    return fig


def main():
    fig = figure(*read())
    fig.savefig(DEST / "curve.png", dpi=128, metadata={"Software": "Matplotlib"})
    plt.close(fig)


if __name__ == "__main__":
    main()
