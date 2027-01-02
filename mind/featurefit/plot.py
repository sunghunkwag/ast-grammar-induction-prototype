"""Compare the chronological and paired feature maps using public receipts."""
from hashlib import sha256
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import MaxNLocator, FuncFormatter
import numpy as np

from duration.plot import INK, MUTED, FOREIGN, AVERAGE, PRIVATE, LOCAL, frame
from regimes.plot import chronology, scale, signed, table

DEST = Path(__file__).with_name("results")
BASELINES = (("random_feature", "Random", PRIVATE, "o"),
             ("local_feature", "Local", LOCAL, "^"),
             ("replay_feature", "Replay", "#966611", "s"),
             ("online_feature", "Online", "#3E627E", "v"),
             ("detached_feature", "Detached", "#765099", "D"))


def read():
    receipt = json.loads((DEST / "order.json").read_text())
    for name in ("summary.json", "paths.npz"):
        expected = receipt["files"]["featurefit/results/" + name]
        if sha256((DEST / name).read_bytes()).hexdigest() != expected:
            raise ValueError(f"Changed feature evidence in {name}")
    doc = json.loads((DEST / "summary.json").read_text())
    analysis = receipt["analysis"]
    scores = analysis["scores"][0]

    def check(a, b):
        if not np.allclose(a, b, atol=1e-12, rtol=0):
            raise ValueError("Inconsistent historical or paired evidence")

    names = ("feature", *(r[0] for r in BASELINES))
    indices = [doc["labels"].index(k) for k in names]
    check(indices, [246, 243, 244, 245, 254, 248])
    with np.load(DEST / "paths.npz", allow_pickle=False) as archive:
        even = [m for m in range(1, 256) if m.bit_count() % 2 == 0]
        paths = archive["trace"][:, [8 + even.index(m) for m in (3, 15, 63, 255)]]
        final_detached = archive["final_detached"]
        prices = np.take(archive["costs"][:, :, 1], indices, axis=2)
    means = (paths / [25, 100, 200]).mean(axis=(0, 2))
    check(means, scores["original"])
    check(means, doc["history"]["means"][:4])
    check(means[-1], scores["mean"][-1])
    controls = np.r_[(prices[:, :, 1:5] / [25, 100, 200]).mean(axis=(0, 1, 3)),
                     (final_detached / [25, 100, 200]).mean()]
    check(controls[:4], doc["history"]["means"][5:9])
    check(controls - means[-1], scores["controls"])

    # Difference the paired prices before averaging, including when the
    # transfer rule is nearly identical to one of the five controls.
    gap = prices[:, :, 1:] - prices[:, :, :1]
    windows = np.diff(gap, axis=-1, prepend=0.) / [25, 75, 100]
    seeds = windows.mean(axis=1)
    panels = (seeds[:8] + seeds[8:]) / 2
    centers = panels.mean(axis=0)
    check(centers[:, 2], analysis["paired_controls"][0])
    radii = 2.3646242515927844 * panels.std(axis=0, ddof=1) / np.sqrt(8)
    for i, (key, *_) in enumerate(BASELINES):
        for j, entry in enumerate(doc["windows"][key]):
            check(panels[:, i, j], entry["panel"]["means"])
            check(centers[i, j] + np.array([-1, 1]) * radii[i, j],
                  [entry["panel"]["lower"], entry["panel"]["upper"]])
    return analysis, controls, centers, radii


def comparison(ax, centers, radii):
    frame(ax, "x")
    ax.axvline(0, color=INK, lw=1.2, zorder=1)
    extent = np.max(np.abs(centers) + radii)
    factor, suffix = scale(extent)
    for i, (_, label, color, marker) in enumerate(BASELINES):
        ax.errorbar(centers[i] * factor, np.arange(2, -1, -1) + (.31 - .155 * i),
                    xerr=radii[i] * factor, color=color, fmt=marker, ms=7.2, elinewidth=2,
                    mec="white", mew=1.0, label=label)
    bound = 1.08 * extent * factor if extent else .01
    ax.xaxis.set_major_locator(MaxNLocator(nbins=5, steps=[1, 2, 2.5, 5, 10]))
    ax.xaxis.set_major_formatter(FuncFormatter(lambda x, _: f"{x:.4g}".replace("-", "−")))
    ax.set(ylim=(-.51, 2.51), xlim=(-bound, bound), yticks=[2, 1, 0],
           yticklabels=["1–25", "26–100", "101–200"])
    ax.set_xlabel("Raw bits saved per byte" + suffix, fontsize=11, color=MUTED, labelpad=6)
    ax.legend(loc="lower center", bbox_to_anchor=(.47, 1.03), frameon=False, ncol=5,
              handlelength=1.4, handletextpad=.3, columnspacing=.78, labelcolor="linecolor", fontsize=9.8)


def figure(analysis, controls, centers, radii):
    scores = analysis["scores"][0]
    fig = plt.figure(figsize=(16.2, 10.2), facecolor="white")
    fig.text(.041, .936, "Can other domains teach a learner how to update its predictions?",
             weight="bold", color=INK, fontsize=23)
    status = "met" if analysis["chronological"] else "missed"
    fig.text(.042, .886, f"{scores['nonshrinking']:,} of 2,520 orders produced three positive, "
             f"nonshrinking gains. The chronological order {status} this criterion.",
             color=MUTED, fontsize=13)
    caption = chronology(fig.add_axes([.102, .409, .351, .288]), scores)
    comparison(fig.add_axes([.594, .409, .363, .288]), centers, radii)
    for x, title, subtitle in (
            (.042, "Loss as donor history accumulates", caption),
            (.529, "Paired savings by query window", "Positive values favor transfer. Rows show query byte positions.")):
        fig.text(x, .816, title, color=INK, fontsize=15.5, weight="bold")
        fig.text(x, .773, subtitle, color=MUTED, fontsize=10.8)

    table(fig, .042, .417, ("Raw bits per byte", "R1", "R2", "R3", "R4"),
          [("Chronological", scores["original"], FOREIGN),
           ("All orders, mean", scores["mean"], AVERAGE)], lambda x: f"{x:.6f}")
    for i, (_, label, color, _) in enumerate(BASELINES):
        x, y = .042 + .223 * (i % 2), .165 - .039 * (i // 2)
        fig.text(x, y, label, fontsize=10.2, weight="bold", color=color)
        fig.text(x + .194, y, f"{controls[i]:.6f}", ha="right", fontsize=10.2, color=color)
    table(fig, .529, .428, ("Raw bits saved per byte", "1–25", "26–100", "101–200"),
          [(b[1], centers[i], b[2]) for i, b in enumerate(BASELINES)], signed)
    fig.text(.042, .05, "Each round adds 256 bytes per donor. The left panel uses round four for Detached and weights all three prefix rates equally.",
             color=MUTED, fontsize=11)
    fig.text(.042, .018, "The paired comparison uses 128 bytes per donor and 16 seeds. Bars show descriptive 95% t intervals across eight historical panels.",
             color=MUTED, fontsize=11)
    return fig


if __name__ == "__main__":
    fig = figure(*read())
    fig.savefig(DEST / "curve.png", dpi=128, metadata={"Software": "Matplotlib"})
    plt.close(fig)
