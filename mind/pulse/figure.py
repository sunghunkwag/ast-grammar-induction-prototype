"""Reconstruct the exploratory acquisition curve and the registered Pulse contrasts."""
from hashlib import sha256
import json
from pathlib import Path

import numpy as np

from drift.figure import (CRITICAL, GRID, INK, MUTED, FuncFormatter, MaxNLocator,
                          acquisition, curves, frame, plt)
from pulse import order_check, score
from hiring.controls import check

DEST = Path(__file__).with_name("results")
CONTROLS = ("Local", "Replay", "Level", "Blend", "Axis", "Shuffled", "Independent", "Reset")
INDICES = (377, 378, 382, 383, 327, 385, 386, 387)
ROOT = Path(__file__).resolve().parents[1]
FITS = (("Paired", "#6b4696", "o", .185, 128), ("Final", "#a14b13", "s", -.185, 1024))


def windows(gaps):
    """Separate the first 25 and last 100 bytes using the cumulative prefix prices."""
    return np.stack([gaps[..., 0] / 25, (gaps[..., 2] - gaps[..., 1]) / 100])


def savings(costs, trace, final_controls):
    """Return fit × window × destination × control, collapsing repeated training panels."""
    check(costs.shape == (16, 9, 2, 390, 3) and trace.shape == (9, 136, 3)
          and final_controls.shape == (9, 3, 3), "Pulse price dimensions")
    trial = np.take(costs[:, :, 1], (384, *INDICES), axis=2)
    check(np.array_equal(trial[:8], trial[8:]) and np.isfinite(trial).all()
          and np.isfinite(final_controls).all() and np.isfinite(trace).all(), "Unexpected paired prices")
    check(np.array_equal(trial[:8, :, 0], trace[:, :8].transpose(1, 0, 2))
          and np.array_equal(trial[0, :, 1], trace[:, -1])
          and np.all(trial[:, :, 1:6] == trial[:1, :, 1:6]), "Unmatched Pulse fits")
    refs = np.concatenate((trial[0, :, 1:6], final_controls), axis=1)
    paired = windows(trial[:8, :, 1:] - trial[:8, :, :1])
    final = windows(refs - trace[:, -2, None])
    return np.stack((paired.mean(axis=1), final))


def omissions(values):
    """Return the full mean followed by means after omitting each destination."""
    return np.vstack((values.mean(axis=0), (values.sum(axis=0) - values) / 8))


def read(dest=DEST):
    """Bind all eight price archives and verify means and every omission against the order receipt."""
    receipt = json.loads((dest / "order.json").read_text())
    doc = json.loads((dest / "summary.json").read_text())
    for name in ("summary.json", "paths.npz"):
        digest = sha256((dest / name).read_bytes()).hexdigest()
        check(receipt["files"]["pulse/results/" + name] == digest, "Changed order input")
        if name == "paths.npz":
            check(doc["evidence"][name] == digest, "Changed Pulse prices")
    for key in ("setread/results/paths.npz", "edits/results/paths.npz","align/results/paths.npz","horizon/results/paths.npz","factor/results/paths.npz","parse/results/paths.npz","lift/results/paths.npz"):
        check(doc["files"][key] == receipt["files"][key] == sha256((ROOT / key).read_bytes()).hexdigest(),
              "Changed inherited prices")
    order = receipt["analysis"]
    check(doc["labels"] == list(score.LABELS) and order["control_names"] == list(CONTROLS)
          and doc["labels"][384] == "pulse", "Pulse labels")
    for j, name in zip(INDICES, CONTROLS, strict=True):
        expected = "axis_horizon" if name == "Axis" else name.lower().replace(" ", "_") + "_pulse"
        check(doc["labels"][j] == expected, "Control order")
    with np.load(dest / "paths.npz", allow_pickle=False) as data, np.load(
            ROOT / "lift/results/paths.npz", allow_pickle=False) as lift, np.load(
            ROOT / "parse/results/paths.npz", allow_pickle=False) as parse, np.load(
            ROOT / "factor/results/paths.npz", allow_pickle=False) as factor, np.load(
            ROOT / "horizon/results/paths.npz", allow_pickle=False) as horizon, np.load(
            ROOT / "align/results/paths.npz", allow_pickle=False) as align, np.load(
            ROOT / "edits/results/paths.npz", allow_pickle=False) as edits, np.load(
            ROOT / "setread/results/paths.npz", allow_pickle=False) as sets:
        costs = order_check.expand(data, lift, parse, factor, horizon, align, edits, sets)["costs"]
        series = curves(data["trace"])
        homes = savings(costs, data["trace"], data["final_controls"])

    def same(a, b):
        return np.shape(a) == np.shape(b) and np.allclose(a, b, rtol=0, atol=1e-12)

    first = order["scores"][0]
    check(same(series[0], doc["history"]["means"]) and same(series, [first["original"], first["mean"]]),
          "Acquisition mismatch")
    for w, (metric, key) in enumerate(((3, "paired_early_controls"), (2, "paired_controls"))):
        entry = order["scores"][metric]
        finals = [row["controls"] for row in (entry, *entry["omitted"])]
        check(same(omissions(homes[0, w]), order[key]) and same(omissions(homes[1, w]), finals),
              "Order comparison mismatch")
    return series, homes


def comparison(fig, homes):
    """Use the same axis in both windows to compare early and late effects."""
    means = homes.mean(axis=2)
    radii = CRITICAL * homes.std(axis=2, ddof=1) / 3
    lo = min(0., (means - radii).min())
    hi = max(0., (means + radii).max())
    pad = max(.09 * (hi - lo), 1e-5)
    y = np.arange(len(CONTROLS))[::-1]
    for w, (x, name) in enumerate(((.535, "First 25 bytes"), (.775, "Last 100 bytes"))):
        ax = fig.add_axes([x, .251, .150, .404])
        frame(ax, "x")
        ax.set(yticks=y, yticklabels=CONTROLS if w == 0 else [""] * len(y),
               ylim=(-.5, len(y) - .5), xlim=(lo - pad, hi + pad))
        ax.tick_params(axis="y", labelcolor=INK, labelsize=11)
        ax.axvline(0, color=MUTED, lw=1.2)
        for pos in y[:-1]:
            ax.axhline(pos - .5, color=GRID, lw=.6)
        ax.xaxis.set_major_locator(MaxNLocator(4, steps=[1, 2, 2.5, 5, 10]))
        ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:.3g}".replace("-", "−")))
        ax.set_xlabel("Bits saved per byte", fontsize=11, color=MUTED, labelpad=8)
        ax.set_title(name, fontsize=12, loc="left", color=INK, weight="bold", pad=10)
        fig.text(x + .183, .667, "Mean", color=MUTED, fontsize=11, ha="center", weight="bold")
        for i, (_, color, symbol, delta, _) in enumerate(FITS):
            ax.errorbar(means[i, w], y + delta, xerr=radii[i, w], fmt=symbol,
                        ms=7.5, color=color, mec="white", elinewidth=1.8, capsize=3.2)
            for pos, value in zip(y + delta, means[i, w], strict=True):
                ax.text(.183 / .150, pos, f"{value:+.4f}".replace("-", "−"),
                        transform=ax.get_yaxis_transform(), color=color, ha="center", va="center",
                        fontsize=10.3, fontfamily="DejaVu Sans Mono")
    for x, (name, color, symbol, _, size) in zip((.483, .727), FITS, strict=True):
        ax.plot(x, .147, symbol, ms=7.5, color=color, transform=fig.transFigure, clip_on=False)
        fig.text(x + .011, .147, f"{name} fit · {size:,} bytes per donor", va="center",
                 fontsize=11, weight="bold", color=color)


def figure(series, homes):
    fig = plt.figure(figsize=(18, 10.3), facecolor="white")
    fig.text(.038, .917, "Can a shared movement state learned on other streams help predict new bits?",
             fontsize=22, weight="bold", color=INK)
    fig.text(.039, .865, "Exploratory replay on previously used queries from nine familiar domains. "
             "Pulse transfers probabilities. Each recipient estimates its own hidden state.",
             fontsize=12, color=MUTED)
    for x, title, subtitle in (
            (.039, "Loss as donor history grows",
             "Mean prefix loss in raw bits per byte. Lower is better."),
            (.466, "Pulse against eight controls during adaptation",
             "Positive savings favor Pulse. Bars show descriptive 95% t intervals across nine paired domain means.")):
        fig.text(x, .788, title, weight="bold", color=INK, fontsize=14)
        fig.text(x, .749, subtitle, color=MUTED, fontsize=10.9)
    acquisition(fig, series)
    comparison(fig, homes)
    fig.text(.039, .081, "Independent tracks each coordinate separately. Reset forgets the state after each block. Shuffled disrupts training order. "
             "Axis uses the four latest changes.",
             color=INK, fontsize=10.8, weight="bold")
    fig.text(.039, .042, "Loss weights the 25, 100 and 200-byte rates equally. All 2,520 orders end with the same "
             "donor material. Sixteen seeds repeat eight historical panels twice.", color=MUTED, fontsize=10.8)
    return fig


if __name__ == "__main__":
    fig = figure(*read())
    fig.savefig(DEST / "transfer.png", dpi=125, metadata={"Software": "Matplotlib"})
    plt.close(fig)
