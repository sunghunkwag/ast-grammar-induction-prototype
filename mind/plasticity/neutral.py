"""Independent neutral-baseline predictions for fixed lag multipliers."""

import numpy as np


def neutral(y, scales):
    """Return wire codes indexed by tick, multiplier vector and schedule/rate.

    Each multiplier vector gets eight private paths. Rates are 1/16, 1/4,
    1 and 4, first constant and then decaying. No fitted state survives a call.
    """
    y = np.asarray(y)
    scales = np.asarray(scales, dtype=np.float64)
    if y.shape != (1600,) or y.dtype.kind not in "biu" or not np.all((y == 0) | (y == 1)):
        raise ValueError("Expected 1600 binary integers")
    if (scales.ndim != 2 or scales.shape[1] != 64 or not len(scales)
            or not np.all(np.isfinite(scales) & (scales > 0))):
        raise ValueError("Expected one or more positive finite 64-lag scale vectors")

    k = len(scales)
    # Rate-major ordering lets each rate use the same rows of scaled features.
    multipliers = np.column_stack((np.ones(k), scales))
    coefficients = np.zeros((8*k, 65))
    increments = np.empty_like(coefficients).reshape(8, k, 65)
    rates = np.array([1/16, 1/4, 1, 4] * 2, dtype=np.float64)
    decay = (1 / np.sqrt(1 + np.arange(1600) / 64))[:, None]
    decayed = decay * rates[:4]
    result = np.empty((1600, k, 8), dtype=np.int64)

    # Rows share a padded history buffer. At tick t the right endpoint is
    # history[t+63], one place before the bit about to be disclosed.
    history = np.zeros(1600 + 64)
    lags = np.lib.stride_tricks.sliding_window_view(history, 64)[:, ::-1]
    x = np.ones(65)
    for t in range(1600):
        x[1:] = lags[t]
        logits = np.einsum("ij,j->i", coefficients, x).reshape(8, k)
        p = 1 / (1 + np.exp(-logits))
        result[t] = np.floor(65536 * p.T + 0.5).clip(1, 65535)

        observed = int(y[t])
        history[t+64] = 2 * observed - 1
        rates[4:] = decayed[t]
        step = (observed - p) * rates[:, None] / 65
        np.multiply(step[:, :, None], multipliers * x, out=increments)
        coefficients += increments.reshape(-1, 65)
        np.clip(coefficients, -4, 4, out=coefficients)
    return result
