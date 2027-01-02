"""Plot acquisition and the two registered Set comparisons from public prices."""
from hashlib import sha256
import json
from pathlib import Path

import numpy as np

from drift.figure import (CRITICAL, GRID, INK, MUTED, FuncFormatter, MaxNLocator,
                          acquisition, curves, frame, plt)
from hiring.controls import check

DEST = Path(__file__).with_name("results")
CONTROLS = ("Local", "Replay", "Kernel", "Exact", "Shuffle", "Additive")
INDICES = (284, 285, 287, 288, 292, 293)
FITS = (("Paired", "#6b4696", "o", .16, 128), ("Final", "#a14b13", "s", -.16, 1024))


def windows(deltas):
    """Open and closing savings in bits per byte from cumulative price differences."""
    return np.stack([deltas[..., 0] / 25, (deltas[..., 2] - deltas[..., 1]) / 100])


def savings(costs, trace, final_controls):
    """Return fit × window × destination × control. Collapse the repeated panels."""
    check(costs.shape == (16, 9, 2, 299, 3) and trace.shape == (9, 136, 3)
          and final_controls.shape == (9, 2, 3), "Set price dimensions")
    trial = np.take(costs[:, :, 1], (291, *INDICES), axis=2)
    check(np.array_equal(trial[:8], trial[8:]) and np.isfinite(trial).all()
          and np.isfinite(final_controls).all() and np.isfinite(trace).all(), "Unexpected paired prices")
    check(np.array_equal(trial[:8, :, 0], trace[:, :8].transpose(1, 0, 2))
          and np.array_equal(trial[0, :, 1], trace[:, -1])
          and np.all(trial[:, :, 1:5] == trial[:1, :, 1:5]), "Unmatched Set fits")
    paired = windows(trial[:8, :, 1:] - trial[:8, :, :1]).mean(axis=1)
    controls = np.concatenate((trial[0, :, 1:5], final_controls), axis=1)
    complete = windows(controls - trace[:, -2, None])
    return np.stack([paired, complete])


def read(dest=DEST):
    """Bind prices to both receipts and cross-check the values behind the plot."""
    receipt = json.loads((dest / "order.json").read_text())
    doc = json.loads((dest / "summary.json").read_text())
    hashes = {}
    for name in ("summary.json", "paths.npz"):
        hashes[name] = sha256((dest / name).read_bytes()).hexdigest()
        check(receipt["files"]["setread/results/" + name] == hashes[name], "Changed order input")
    check(doc["evidence"]["paths.npz"] == hashes["paths.npz"], "Changed Set prices")
    order = receipt["analysis"]
    check(doc["labels"][291] == "set" and order["control_names"] == list(CONTROLS),
          "Set labels")
    with np.load(dest / "paths.npz", allow_pickle=False) as data:
        series = curves(data["trace"])
        homes = savings(data["costs"], data["trace"], data["final_controls"])

    def same(x, y):
        return np.allclose(x, y, rtol=0, atol=1e-12)

    first = order["scores"][0]
    check(same(series[0], doc["history"]["means"][:4])
          and same(series, [first["original"], first["mean"]]), "Acquisition mismatch")
    for w, (metric, key, index) in enumerate(((3, "paired_early_controls", 0),
                                             (2, "paired_controls", 2))):
        check(same(homes[0, w].mean(axis=0), order[key][0])
              and same(homes[1, w].mean(axis=0), order["scores"][metric]["controls"]),
              "Order comparison mismatch")
        for i, (name, j) in enumerate(zip(CONTROLS, INDICES, strict=True)):
            label = name.lower() + "_set"
            check(doc["labels"][j] == label
                  and same(homes[0, w, :, i], doc["windows"][label][index]["homes"]),
                  "Set window mismatch")
    return series, homes


def comparison(fig, homes):
    """Use a common horizontal scale and one pair of estimates per control."""
    means = homes.mean(axis=2)
    radii = CRITICAL * homes.std(axis=2, ddof=1) / 3
    lo = min(0., (means - radii).min())
    hi = max(0., (means + radii).max())
    pad = max(.075 * (hi - lo), 1e-5)
    y = np.arange(len(CONTROLS))[::-1]
    for w, (x, name) in enumerate(((.519, "First 25 bytes"), (.768, "Last 100 bytes"))):
        ax = fig.add_axes([x, .262, .162, .39])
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
        fig.text(x + .192, .664, "Mean", color=MUTED, fontsize=11, ha="center", weight="bold")
        for i, (_, color, symbol, delta, _) in enumerate(FITS):
            ax.errorbar(means[i, w], y + delta, xerr=radii[i, w], fmt=symbol,
                        ms=7.5, color=color, mec="white", elinewidth=1.8, capsize=3.2)
            for pos, value in zip(y + delta, means[i, w], strict=True):
                ax.text(.192 / .162, pos, f"{value:+.4f}".replace("-", "−"),
                        transform=ax.get_yaxis_transform(), color=color, ha="center", va="center",
                        fontsize=10.4, fontfamily="DejaVu Sans Mono")
    for x, (name, color, symbol, _, size) in zip((.473, .721), FITS, strict=True):
        ax.plot(x, .147, symbol, ms=7.5, color=color, transform=fig.transFigure, clip_on=False)
        fig.text(x + .011, .147, f"{name} fit · {size:,} bytes per donor", va="center",
                 fontsize=11, weight="bold", color=color)


def figure(series, homes):
    fig = plt.figure(figsize=(18, 9.2), facecolor="white")
    fig.text(.038, .916, "Can a network trained elsewhere learn from local examples?",
             fontsize=22, weight="bold", color=INK)
    fig.text(.039, .863, "Set learns how to weigh past examples. Only the network weights move "
             "between domains. Both panels use fresh fragments from nine familiar domains.",
             fontsize=12, color=MUTED)
    for x, title, subtitle in (
            (.039, "Loss as donor history grows",
             "Mean prefix loss in raw bits per byte. Lower is better."),
            (.468, "Set against six controls at the start and end of the query",
             "Positive savings favor Set. Bars show descriptive 95% t intervals across nine paired domain means.")):
        fig.text(x, .788, title, weight="bold", color=INK, fontsize=14)
        fig.text(x, .749, subtitle, color=MUTED, fontsize=10.9)
    acquisition(fig, series)
    comparison(fig, homes)
    fig.text(.039, .078, "The learning curve weights the 25, 100 and 200-byte rates equally. "
             "All 2,520 orders end with the same donor material.", fontsize=10.8, color=MUTED)
    fig.text(.039, .040, "Sixteen seeds repeat eight historical panels twice. The domains share "
             "training histories. These exploratory comparisons cannot establish independent replication.",
             fontsize=10.8, color=MUTED)
    return fig


if __name__ == "__main__":
    fig = figure(*read())
    fig.savefig(DEST / "transfer.png", dpi=125, metadata={"Software": "Matplotlib"})
    plt.close(fig)
