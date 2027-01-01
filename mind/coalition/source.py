"""Reconstruct the nine raw lag priors from the original donor visits."""
import csv
from pathlib import Path

import numpy as np

STATES = Path("fusion/results/states.csv")


def _estimate(visit):
    """Native raw squared correlations with a fresh history for this visit."""
    bits = np.unpackbits(np.frombuffer(visit, dtype=np.uint8), bitorder="big")
    bits = bits.astype(np.float64)
    # A window ends at the outcome. Its preceding bits give lags 1 through 64.
    x = np.lib.stride_tricks.sliding_window_view(bits, 65)[:, 63::-1]
    y = bits[64:]
    n = len(y)
    sx, sy = x.sum(axis=0), y.sum()
    sxy = (x * y[:, None]).sum(axis=0)
    den = sx * (n - sx) * (n * sy - sy * sy)
    cov = n * sxy - sx * sy
    scores = np.divide(cov * cov, den, out=np.zeros(64), where=den > 0)
    peak = scores.max()
    if peak > 0:
        scores /= peak
    return scores.astype(np.float32)


def mean(sources):
    """Accumulate source rows in supplied order and round once after division."""
    rows = np.asarray(sources, dtype=np.float64)
    if rows.ndim != 2 or not len(rows) or rows.shape[1] != 64 or not np.isfinite(rows).all():
        raise ValueError("Expected one or more finite source vectors of length 64")
    total = np.zeros(64, dtype=np.float64)
    for row in rows:
        total += row
    return (total / len(rows)).astype(np.float32)


def recover(data):
    """Return fourth-generation source means after verifying all pooled priors."""
    if len(data) != 9 or any(not isinstance(d, bytes) or len(d) < 1024 for d in data):
        raise ValueError("Expected nine home streams with four 256-byte visits each")
    sources = np.zeros((9, 64), dtype=np.float32)
    expected = {}
    for generation in range(1, 5):
        end = generation * 256
        for row, stream in zip(sources, data):
            code = _estimate(stream[end-256:end])
            # Native publish rounds the subtraction, division and addition separately.
            row += (code - row) / np.float32(generation)
        prior = mean(sources).astype("<f4").tobytes()
        for seed in range(1, 17):
            expected[seed, generation] = prior

    with STATES.open(encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            key = int(row["seed"]), int(row["generation"])
            if bytes.fromhex(row["pool"]) != expected.pop(key, None):
                raise ValueError(f"Unexpected or mismatched pooled prior at {key}")
    if expected:
        raise ValueError("Missing pooled priors")
    return sources
