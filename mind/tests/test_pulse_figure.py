"""Synthetic price curves and paired windows for the hidden movement filter."""
from hashlib import sha256
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import numpy as np

from pulse import figure, score


def panel():
    trace = np.tile([100., 400., 800.], (9, 136, 1))
    costs = np.tile([100., 400., 800.], (16, 9, 2, 390, 1))
    masks = [m for m in range(1, 256) if m.bit_count() % 2 == 0]
    for i, m in enumerate(masks, 8):
        trace[:, i] -= (m.bit_count() / 2) * np.array([0., 6., 12.])
    costs[:, :, 1, 377, 2] -= np.arange(9)
    trace[:, -1] = costs[0, :, 1, 377]
    costs[:, :, 1, 383, 0] += np.arange(9)
    costs[:, :, 1, 327, 0] -= 4
    costs[:, :, 1, 385, 2] += np.tile(np.arange(8), 2)[:, None]
    costs[:, :, 1, 386, 1] += 10
    final = np.tile([100., 400., 800.], (9, 3, 1))
    final[:, 2, 2] -= 20
    return dict(trace=trace, costs=costs, final_controls=final)


def receipts(dest):
    arrays = panel()
    costs = arrays["costs"]
    hashes = np.full(costs.shape[:-1], b"0" * 64, dtype="S64")
    for group in ("setread", "edits", "align", "horizon", "factor", "parse", "lift"):
        (dest / group / "results").mkdir(parents=True)
    np.savez_compressed(dest / "setread/results/paths.npz", costs=costs[..., :299, :], hashes=hashes[..., :299])
    earlier = [*range(7), *range(299, 312)]
    np.savez_compressed(dest / "edits/results/paths.npz", costs=costs[..., earlier, :], hashes=hashes[..., earlier])
    prior = [*range(7), *range(312, 325)]
    np.savez_compressed(dest / "align/results/paths.npz", costs=costs[..., prior, :], hashes=hashes[..., prior])
    deps = [*range(7), *range(338, 351)]
    np.savez_compressed(dest / "factor/results/paths.npz", costs=costs[..., deps, :], hashes=hashes[..., deps])
    graphs = [*range(7), *range(325, 338)]
    np.savez_compressed(dest / "horizon/results/paths.npz", costs=costs[..., graphs, :], hashes=hashes[..., graphs])
    spans = [*range(7), *range(351, 364)]
    np.savez_compressed(dest / "parse/results/paths.npz", costs=costs[..., spans, :], hashes=hashes[..., spans])
    transformed = [*range(7), *range(364, 377)]
    np.savez_compressed(dest / "lift/results/paths.npz", costs=costs[..., transformed, :], hashes=hashes[..., transformed])
    keep = [*range(7), *range(377, 390)]
    np.savez_compressed(dest / "paths.npz", costs=costs[..., keep, :], hashes=hashes[..., keep],
                        **{k: arrays[k] for k in ("trace", "final_controls")},
                        **{k: hashes[0, :, 1, :136] for k in ("policy", "tags", "rules")})
    homes = figure.savings(**arrays)
    series = figure.curves(arrays["trace"]).tolist()

    def digest(path):
        return sha256(path.read_bytes()).hexdigest()

    def rows(a):
        return [a.mean(axis=0).tolist(), *[np.delete(a, k, axis=0).mean(axis=0).tolist() for k in range(9)]]

    def finals(a):
        means = rows(a)
        return dict(controls=means[0], omitted=[dict(controls=omission) for omission in means[1:]])

    inherited = {k: digest(dest / k) for k in ("setread/results/paths.npz", "edits/results/paths.npz", "align/results/paths.npz","horizon/results/paths.npz","factor/results/paths.npz","parse/results/paths.npz","lift/results/paths.npz")}
    summary = dict(history=dict(means=series[0]), files=inherited, labels=score.LABELS,
                   evidence={"paths.npz": digest(dest / "paths.npz")})
    (dest / "summary.json").write_text(json.dumps(summary))
    scores = [dict(original=series[0], mean=series[1]), {}, finals(homes[1, 1]), finals(homes[1, 0])]
    data = dict(control_names=figure.CONTROLS, scores=scores, paired_controls=rows(homes[0, 1]),
                paired_early_controls=rows(homes[0, 0]))
    files = {"pulse/results/" + name: digest(dest / name) for name in ("summary.json", "paths.npz")}
    receipt = dict(analysis=data, files={**files, **inherited})
    (dest / "order.json").write_text(json.dumps(receipt))
    return receipt


class PulseFigure(unittest.TestCase):
    def test_prices_and_history(self):
        data = panel()
        np.testing.assert_allclose(figure.curves(data["trace"]), [[3.96, 3.92, 3.88, 3.84]] * 2)
        gains = figure.savings(**data)
        self.assertEqual(gains.shape, (2, 2, 9, 8))
        np.testing.assert_allclose(gains[0, 0, :, 3], np.arange(9) / 25)
        np.testing.assert_allclose(gains[0, 0, :, 4], -.16)
        np.testing.assert_allclose(gains[0, 1, :, 0], -np.arange(9) / 100)
        np.testing.assert_allclose(gains[0, 1, :, 5], .035)
        np.testing.assert_allclose(gains[0, 1, :, 6], -.1)
        np.testing.assert_allclose(gains[1, 1, :, 7], .04)
        data["costs"][9, 1, 1, 385, 0] += 1
        with self.assertRaisesRegex(ValueError, "Unexpected paired"):
            figure.savings(**data)

    def test_early_comparisons_can_change_prices(self):
        data = panel()
        data["costs"][:, :, 1, 378, 0] += 1
        np.testing.assert_allclose(figure.savings(**data)[0, 0, :, 1], .04)
        data["costs"][:8, :, 1, 378, 0] += 1
        with self.assertRaisesRegex(ValueError, "Unexpected paired"):
            figure.savings(**data)

    def test_public_receipts(self):
        with TemporaryDirectory() as folder, patch.object(figure, "ROOT", Path(folder)):
            dest = Path(folder)
            receipt = receipts(dest)
            series, homes = figure.read(dest)
            np.testing.assert_allclose(series[0], [3.96, 3.92, 3.88, 3.84])
            np.testing.assert_allclose(homes[1, 1, :, 7], .04)
            receipt["analysis"]["scores"][2]["omitted"][4]["controls"][0] += .01
            (dest / "order.json").write_text(json.dumps(receipt))
            with self.assertRaisesRegex(ValueError, "Order comparison"):
                figure.read(dest)
            (dest / "lift/results/paths.npz").write_bytes(b"changed")
            with self.assertRaisesRegex(ValueError, "Changed inherited"):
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
                self.assertEqual(len(fig.axes[1].texts), 16)
                self.assertTrue(any("Exploratory" in t.get_text() for t in fig.texts))
                labels = list(fig.texts)
                for ax in fig.axes:
                    labels.extend([*ax.texts, ax.xaxis.label])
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
