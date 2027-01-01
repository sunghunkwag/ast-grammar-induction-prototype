"""External, pre-reveal logit corrections with private per-fragment coefficients."""
import numpy as np


_BASES = ("pool", "delayed", "transfer", "cold", "fresh0", "fresh14", "neutral")
_GROUPS = ("uniform", "adaptive", "foreign", "shuffled", "local_long", "freeze200", "reset200")
_RATES = (1/16, 1/4, 1, 4)
_HEADS = (1, 5, 6)
LABELS = _BASES + tuple(
    f"{group}_{_BASES[head]}_{schedule}_{eta}"
    for group in _GROUPS for head in _HEADS
    for schedule in ("constant", "decaying") for eta in _RATES
)


def paths(native, y, bank, adaptive):
    """Return 1,600 × 175 wire codes in LABELS order, with no learner interface.

    The caller supplies pre-reveal adaptive multipliers. Bank rows are foreign,
    historical local and shuffled foreign, in that order.
    """
    native, y = np.asarray(native), np.asarray(y)
    bank, adaptive = np.asarray(bank, dtype=np.float64), np.asarray(adaptive, dtype=np.float64)
    if (native.shape != (1600, 6) or native.dtype.kind not in "iu"
            or np.any((native < 1) | (native > 65535))):
        raise ValueError("Expected six valid wire codes per tick")
    if y.shape != (1600,) or y.dtype.kind not in "biuf" or not np.all((y == 0) | (y == 1)):
        raise ValueError("Expected 1600 binary observations")
    if (bank.shape != (3, 64) or adaptive.shape != (1600, 64)
            or any(not np.all(np.isfinite(a) & (a > 0)) for a in (bank, adaptive))):
        raise ValueError("Expected three fixed and 1600 online positive scale vectors")

    out = np.empty((1600, len(LABELS)), dtype=np.int64)
    out[:, :6] = native
    out[:, 6] = 32768
    base = out[:, _HEADS].astype(np.float64)
    offsets = np.repeat(np.log(base / (65536-base)), 8, axis=1)
    schedule = np.ones((1600, 2))
    schedule[:, 1] = 1 / np.sqrt(1 + np.arange(1600)/64)
    rates = np.tile(np.repeat(schedule, 4, axis=1), (1, 3)) * np.tile(_RATES, 6)

    # The same 24 baseline/schedule/rate combinations occur in every group.
    theta = np.zeros((7, 24, 65))
    scales = np.ones((7, 65))
    scales[2:, 1:] = bank[[0, 2, 1, 0, 0]]
    feature = np.zeros(65)
    feature[0] = 1
    for t in range(1600):
        scales[1, 1:] = adaptive[t]
        if t == 200:
            scales[5] = 0  # Freeze the intercept as well as the lag coefficients.
            scales[6] = 1  # Keep the learned coefficients and reset only the rates.
        logits = offsets[t] + np.einsum("ghi,i->gh", theta, feature)
        probability = 1 / (1 + np.exp(-logits))
        out[t, 7:] = np.clip(np.floor(65536*probability + .5), 1, 65535).ravel()

        # First use of the current outcome. The wire rounding never feeds back.
        bit = float(y[t])
        update = rates[t] * (bit-probability) / 65
        theta += update[:, :, None] * (scales*feature)[:, None, :]
        np.clip(theta, -4, 4, out=theta)
        feature[2:] = feature[1:-1]
        feature[1] = 2*bit - 1
    return out
