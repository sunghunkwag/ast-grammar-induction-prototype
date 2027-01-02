"""Synthetic Set curves, interval groups and receipt checks."""
from hashlib import sha256
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import numpy as np

from setread import figure


def panel():
    trace = np.tile([100., 400., 800.], (9, 136, 1))
    costs = np.tile([100., 400., 800.], (16, 9, 2, 299, 1))
    masks = [m for m in range(1, 256) if m.bit_count() % 2 == 0]
    for i, m in enumerate(masks, 8):
        trace[:, i] -= (m.bit_count() / 2) * np.array([1., 4., 8.])
    homes = np.arange(9)
    costs[:, :, 1, 284, 0] += homes
    costs[:, :, 1, 284, 2] -= homes
    trace[:, -1] = costs[0, :, 1, 284]
    costs[:, :, 1, 292, 0] += np.tile(np.arange(8), 2)[:, None]
    costs[:, :, 1, 293, 1] += 10
    final = np.tile([100., 400., 800.], (9, 2, 1))
    final[:, 1, 2] -= 20
    return dict(trace=trace, costs=costs, final_controls=final)


def receipts(dest):
    arrays = panel()
    np.savez_compressed(dest / "paths.npz", **arrays)
    homes = figure.savings(**arrays)
    series = figure.curves(arrays["trace"]).tolist()
    labels, windows = [""] * 299, {}
    labels[291] = "set"
    for i, (j, name) in enumerate(zip(figure.INDICES, figure.CONTROLS, strict=True)):
        labels[j] = name.lower() + "_set"
        windows[labels[j]] = [{"homes": homes[0, 0, :, i].tolist()}, {},
                              {"homes": homes[0, 1, :, i].tolist()}]
    def digest(name):
        return sha256((dest / name).read_bytes()).hexdigest()
    summary = dict(history=dict(means=series[0]), windows=windows, labels=labels,
                   evidence={"paths.npz": digest("paths.npz")})
    (dest / "summary.json").write_text(json.dumps(summary))
    savings = homes.mean(axis=2).tolist()
    scores = [dict(original=series[0], mean=series[1]), {}, dict(controls=savings[1][1]),
              dict(controls=savings[1][0])]
    data = dict(control_names=figure.CONTROLS, scores=scores,
                paired_controls=[savings[0][1]], paired_early_controls=[savings[0][0]])
    files = {"setread/results/" + name: digest(name) for name in ("summary.json", "paths.npz")}
    receipt = dict(analysis=data, files=files)
    (dest / "order.json").write_text(json.dumps(receipt))
    return receipt


class SetFigure(unittest.TestCase):
    def test_prices_and_history(self):
        data = panel()
        np.testing.assert_allclose(figure.curves(data["trace"]), [[3.96, 3.92, 3.88, 3.84]] * 2)
        gains = figure.savings(**data)
        self.assertEqual(gains.shape, (2, 2, 9, 6))
        np.testing.assert_allclose(gains[0, 0, :, 0], np.arange(9) / 25)
        np.testing.assert_allclose(gains[0, 1, :, 0], -np.arange(9) / 100)
        np.testing.assert_allclose(gains[0, 0, :, 4], .14)
        np.testing.assert_allclose(gains[0, 1, :, 5], -.1)
        np.testing.assert_allclose(gains[1, 0, :, 4], .16)
        np.testing.assert_allclose(gains[1, 1, :, 5], -.04)
        data["costs"][9, 1, 1, 292, 0] += 1
        with self.assertRaisesRegex(ValueError, "Unexpected paired"):
            figure.savings(**data)

    def test_public_receipts(self):
        with TemporaryDirectory() as folder:
            dest = Path(folder)
            receipt = receipts(dest)
            series, homes = figure.read(dest)
            np.testing.assert_allclose(series[0], [3.96, 3.92, 3.88, 3.84])
            np.testing.assert_allclose(homes[1, 1, :, 5], -.04)
            receipt["analysis"]["scores"][2]["controls"][0] += .01
            (dest / "order.json").write_text(json.dumps(receipt))
            with self.assertRaisesRegex(ValueError, "Order comparison"):
                figure.read(dest)
            (dest / "paths.npz").write_bytes(b"unexpected")
            with self.assertRaisesRegex(ValueError, "Changed order input"):
                figure.read(dest)

    def test_figure_layout(self):
        data = panel()
        for flat in (False, True):
            series, gains = figure.curves(data["trace"]), figure.savings(**data)
            if flat:
                series[:] = 4
                gains[:] = 0
            fig = figure.figure(series, gains)
            try:
                fig.canvas.draw()
                self.assertEqual(fig.axes[1].get_xlim(), fig.axes[2].get_xlim())
                titles = [ax.get_title(loc="left") for ax in fig.axes[1:]]
                self.assertEqual(titles, ["First 25 bytes", "Last 100 bytes"])
                labels = list(fig.texts)
                for ax in fig.axes:
                    labels.extend([*ax.texts, ax.xaxis.label])
                    # Tick locators often supply extra ticks outside the drawn limits.
                    for ticks, limits, axis in ((ax.get_xticklabels(), ax.get_xlim(), 0),
                                                (ax.get_yticklabels(), ax.get_ylim(), 1)):
                        labels.extend(t for t in ticks if limits[0] <= t.get_position()[axis] <= limits[1])
                bounds = [s.get_window_extent() for s in labels if s.get_text()]
                for i, box in enumerate(bounds):
                    self.assertGreaterEqual(min(box.x0, box.y0), 0)
                    self.assertLessEqual(box.x1, fig.bbox.width)
                    self.assertLessEqual(box.y1, fig.bbox.height)
                    self.assertFalse(box.count_overlaps(bounds[:i]), box)
            finally:
                figure.plt.close(fig)
