"""Render Drift's acquisition curve and paired late savings from aggregate prices."""
from hashlib import sha256
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter, MaxNLocator
import numpy as np

from hiring.controls import check

DEST = Path(__file__).with_name("results")
CONTROLS = ("Local", "Replay", "Grid", "Center", "Scramble", "Constant",
            "Static", "Error", "Point", "Diagonal", "Isotropic")
INDICES = (268, 269, 271, 272, 274, 275, 276, 281, 280, 279, 282)
INK, MUTED, GRID = "#152f42", "#435c70", "#dbe3e9"
TEAL, BLUE = "#007568", "#385e9b"
CRITICAL = 2.306004135204166  # Two-sided 95% Student interval, eight degrees of freedom.


def curves(trace):
    """Every subset of the same size appears equally often at its round."""
    check(trace.shape == (9, 136, 3) and np.isfinite(trace).all(), "Acquisition inventory")
    masks = np.array([m for m in range(1, 256) if m.bit_count() % 2 == 0])
    sizes = np.array([int(m).bit_count() for m in masks])
    rates = (trace[:, 8:-1] / [25, 100, 200]).mean(axis=(0, 2))
    first = [rates[masks == (1 << k) - 1].item() for k in (2, 4, 6, 8)]
    average = [rates[sizes == k].mean() for k in (2, 4, 6, 8)]
    return np.array([first, average])


def savings(costs):
    """Pair within seed and destination, then collapse duplicate training panels."""
    check(costs.shape == (16, 9, 2, 284, 3), "Paired price dimensions")
    prices = np.take(costs[:, :, 1], (273, *INDICES), axis=2)
    check(np.isfinite(prices).all() and np.array_equal(prices[:8], prices[8:]),
          "Unexpected paired prices")
    gaps = prices[:8, :, 1:] - prices[:8, :, :1]
    return (gaps[..., 2] - gaps[..., 1]).mean(axis=0) / 100


def read():
    doc = json.loads((DEST / "summary.json").read_text())
    archive = DEST / "paths.npz"
    check(sha256(archive.read_bytes()).hexdigest() == doc["evidence"]["paths.npz"],
          "Changed Drift evidence")
    with np.load(archive, allow_pickle=False) as data:
        series = curves(data["trace"])
        homes = savings(data["costs"])
    check(doc["labels"][273] == "drift" and np.allclose(
        series[0], doc["history"]["means"][:4], rtol=0, atol=1e-12), "Chronology mismatch")
    for i, (label, col) in enumerate(zip(CONTROLS, INDICES, strict=True)):
        key = label.lower() + "_drift"
        check(doc["labels"][col] == key and np.allclose(
            homes[:, i], doc["windows"][key][2]["homes"], rtol=0, atol=1e-12),
            "Final window mismatch")
    return series, homes


def frame(ax, axis):
    ax.set_axisbelow(True)
    ax.grid(axis=axis, color=GRID, lw=.8)
    ax.tick_params(length=0, pad=8, labelsize=10.5, colors=MUTED)
    for spine in ax.spines.values():
        spine.set_visible(False)


def acquisition(fig, series):
    ax = fig.add_axes([.096, .390, .326, .321])
    frame(ax, "y")
    gap = max(float(np.ptp(series)), .00001)
    ax.set_ylim(series.min() - .14 * gap, series.max() + .14 * gap)
    ax.yaxis.set_major_locator(MaxNLocator(5))
    places = min(7, max(3, 1 - int(np.floor(np.log10(gap)))))
    ax.yaxis.set_major_formatter(FuncFormatter(lambda x, _: f"{x:.{places}f}"))
    rounds = np.arange(1, 5)
    ax.set(xticks=rounds, xlim=(.85, 4.15))
    ax.plot(rounds, series[0], "-o", lw=2.4, ms=10, mfc="white", mew=2.4, color=TEAL)
    ax.plot(rounds, series[1], "--s", lw=2.1, ms=6.5, mec="white", mew=.9, color=BLUE)
    ax.set_xlabel("Round of donor experience", fontsize=11, color=MUTED, labelpad=8)
    for i in range(4):
        fig.text(.191 + .066 * i, .297, f"R{i + 1}", color=MUTED,
                 ha="center", va="center", fontsize=10.1, weight="bold")
    row_labels = ("Chronological", "All orders, mean")
    for row, (name, color) in enumerate(zip(row_labels, (TEAL, BLUE), strict=True)):
        y = .252 - .046 * row
        ax.plot(.043, y, "s" if row else "o", ms=6.5, mec=color, mew=1.6,
                mfc=color if row else "white", transform=fig.transFigure, clip_on=False)
        fig.text(.054, y, name, color=color, fontsize=10.5, weight="bold", va="center")
        for i, value in enumerate(series[row]):
            fig.text(.191 + .066 * i, y, f"{value:.6f}", color=color, ha="center",
                     va="center", fontsize=10.1, fontfamily="DejaVu Sans Mono")
    fig.text(.039, .141, "Each round adds 256 bytes from each of eight donors.",
             color=MUTED, fontsize=10.7)


def comparison(fig, homes):
    means = homes.mean(axis=0)
    radii = CRITICAL * homes.std(axis=0, ddof=1) / 3
    ax = fig.add_axes([.550, .209, .239, .507])
    frame(ax, "x")
    lo = min(0., float(np.min(means - radii)))
    hi = max(0., float(np.max(means + radii)))
    pad = max(.06 * (hi - lo), 1e-5)
    y = np.arange(len(CONTROLS))[::-1]
    ax.set(yticks=y, yticklabels=CONTROLS, ylim=(-.6, len(y) - .4), xlim=(lo - pad, hi + pad))
    ax.tick_params(axis="y", labelcolor=INK)
    ax.axvline(0, color=MUTED, lw=1.2)
    ax.errorbar(means, y, xerr=radii, fmt="o", ms=7.6, mfc=TEAL, mec="white",
                ecolor="#5e7e90", elinewidth=2, capsize=3, capthick=1.3)
    ax.xaxis.set_major_locator(MaxNLocator(5, steps=[1, 2, 2.5, 5, 10]))
    ax.xaxis.set_major_formatter(FuncFormatter(
        lambda x, _: f"{x:.4g}".replace("-", "−")))
    ax.set_xlabel("Bits saved per byte", fontsize=11, labelpad=8, color=MUTED)
    ax.text(1.05, 1.015, "Mean and 95% interval", transform=ax.transAxes,
            color=MUTED, fontsize=10.4, weight="bold")
    for pos, value, radius in zip(y, means, radii, strict=True):
        text = f"{value:+.4f}  [{value-radius:+.4f}, {value+radius:+.4f}]"
        ax.text(1.05, pos, text.replace("-", "−"), transform=ax.get_yaxis_transform(),
                fontsize=9.9, color=INK, va="center", fontfamily="DejaVu Sans Mono")


def figure(series, homes):
    fig = plt.figure(figsize=(16.8, 8.8), facecolor="white")
    fig.text(.038, .921, "Does transferring uncertainty dynamics improve prediction?",
             fontsize=22, weight="bold", color=INK)
    fig.text(.039, .863, "Drift estimates how much uncertainty to add after an unexpected bit. "
             "Both comparisons use fresh fragments from nine familiar domains.",
             fontsize=12.2, color=MUTED)
    for x, title, subtitle in (
            (.039, "Loss as donor history grows",
             "Mean prefix loss in raw bits per byte. Lower is better."),
            (.475, "Drift against each control over the final 100 bytes",
             "Positive savings favor Drift. Each fit uses 128 bytes per donor.")):
        fig.text(x, .788, title, weight="bold", color=INK, fontsize=14)
        fig.text(x, .749, subtitle, color=MUTED, fontsize=10.8)
    acquisition(fig, series)
    comparison(fig, homes)
    fig.text(.039, .078, "The learning curve gives equal weight to the rates at 25, 100 and 200 bytes. "
             "All 2,520 orders end with the same donor material.", fontsize=10.8, color=MUTED)
    fig.text(.039, .040, "The bars show descriptive 95% t intervals across nine paired domain means. "
             "Sixteen seeds cover eight historical panels twice. The training domains overlap.",
             fontsize=10.8, color=MUTED)
    return fig


if __name__ == "__main__":
    fig = figure(*read())
    fig.savefig(DEST / "dynamics.png", dpi=125, metadata={"Software": "Matplotlib"})
    plt.close(fig)
