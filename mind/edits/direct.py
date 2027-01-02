"""Independent chronological interpreter for the delayed-edit opportunity test."""
from math import log2

import numpy as np

_SCALE = 1 << 20
_PRICES = np.array([0] + [int(-log2(i / 65536) * _SCALE + .5)
                          for i in range(1, 65536)], dtype=np.int64)
_MODES = ("local", "replay", "greedy", "fixed", "random", "root", "exhaustive",
          "edit", "shuffle", "shallow", "direct", "unchecked", "no_bin")
_WIDTH = np.arange(2, 18)
_POSITION = np.cumsum(_WIDTH) - _WIDTH
_RANGE = ((1, 9), (9, 73), (73, 585))
_DEPTH = np.repeat([0, 1, 2], [1, 8, 64])
_LIMIT = 128 * 7 * _SCALE


def _addresses():
    """Compile the eight-slot address for each program and four-bit input."""
    table = np.zeros((16, 585), dtype=np.int32)
    for node in range(1, 585):
        parent, op = divmod(node - 1, 8)
        pred = (np.arange(16) >> (op % 4)) & 1
        table[:, node] = 2 * table[:, parent] + pred
    # A separate arena for each position keeps the position implicit in the key.
    return table + 8 * np.arange(585, dtype=np.int32)


_ADDRESS = _addresses()


def _bits(y):
    y = np.asarray(y)
    if (y.ndim != 1 or not 1 <= y.size <= 1600 or y.dtype.kind not in "biuf"
            or not np.all((y == 0) | (y == 1))):
        raise ValueError("Expected one bounded bit stream")
    return y.astype(np.int32, copy=False)


def bank(y):
    """Query all nodes, then update the visited cells once the bit is disclosed."""
    bits = _bits(y)
    out = np.empty((len(bits), 16, 585), dtype=np.uint16)
    total = np.zeros(152 * 585 * 8, dtype=np.int32)
    hits = np.zeros_like(total)
    history = np.zeros(34 + len(bits), dtype=np.int32)
    for t in range(len(bits)):
        phase = t % _WIDTH
        lag1 = history[34 + t - _WIDTH]
        lag2 = history[34 + t - 2 * _WIDTH]
        prev = history[33 + t] * (phase != 0)
        row = lag1 + 2 * lag2 + 4 * prev + 8 * (lag1 ^ lag2)
        idx = ((_POSITION + phase) * (585 * 8))[:, None] + _ADDRESS[row]

        n = total[idx] + 1
        p = np.clip(((2 * hits[idx] + 1) * 32768 + n // 2) // n, 512, 65024)
        # Replace each raw node estimate by its emitted forecast in depth order.
        for start, stop in _RANGE:
            level = p[:, start:stop].reshape(16, -1, 8)
            parent = p[:, (start - 1) // 8:(stop - 1) // 8, None]
            err = level[:, :, 4:]
            err[:] = np.where(parent >= 32768, 65536 - err, err)
            level[:] = (level + parent + 1) // 2
        out[t] = p

        bit = bits[t]
        history[t + 34] = bit
        observed = np.full(p.shape, bit, dtype=np.int32)
        observed[:, 1:].reshape(16, 73, 8)[:, :, 4:] = (
            (p[:, :73, None] >= 32768) != bit)
        # Each node has its own eight cells, so every index here is distinct.
        hits[idx] += observed
        total[idx] += 1
    return out


def gain(y, q):
    """Signed parent minus child prices in units of 2**-20 bits."""
    bits = _bits(y)
    q = np.asarray(q)
    if (q.shape != (len(bits), 16, 585) or q.dtype.kind not in "iu" or
            q.min() < 512 or q.max() > 65024):
        raise ValueError("Invalid width bank")
    rows = []
    for t in range(0, len(bits), 128):
        codes = q[t:t + 128].astype(np.int32)
        codes[bits[t:t + 128] == 0] = 65536 - codes[bits[t:t + 128] == 0]
        price = _PRICES[codes].sum(axis=0)
        rows.append(price[:, :73, None] - price[:, 1:].reshape(16, 73, 8))
    return np.stack(rows)


def _gains(g):
    g = np.asarray(g)
    if (g.ndim != 4 or g.shape[1:] != (16, 73, 8) or len(g) > 13 or
            g.dtype.kind != "i" or np.any((g < -_LIMIT) | (g > _LIMIT))):
        raise ValueError("Invalid block gains")
    return g.astype(np.int64, copy=False)


def _bin(delta):
    # Each threshold itself remains in the lower bin.
    return ((delta > -2 * _SCALE).astype(np.intp) + (delta > 0) + (delta > 2 * _SCALE))


def stats(g):
    """Sufficient statistics using only pairs of consecutive complete blocks."""
    g = _gains(g)
    group = (_DEPTH[:, None] * 8 + np.arange(8)) * 4
    cells = (group + _bin(g[:-1])).ravel()
    sums = np.zeros(96, dtype=np.int64)
    np.add.at(sums, cells, g[1:].ravel())
    counts = np.bincount(cells, minlength=96)
    return np.stack((sums, counts), axis=1).reshape(3, 8, 4, 2)


def fit(stats, no_bin=False):
    """Pool before smoothing. Divmod keeps negative half ties exact."""
    s = np.asarray(stats)
    if (s.shape[-4:] != (3, 8, 4, 2) or s.dtype.kind != "i" or
            np.any((s[..., 0] < -(1 << 59)) | (s[..., 0] > (1 << 59))) or
            np.any((s[..., 1] < 0) | (s[..., 1] > (1 << 59)))):
        raise ValueError("Invalid proposal statistics")
    s = s.astype(np.int64, copy=False)
    if no_bin:
        s = np.repeat(s.sum(axis=-2, keepdims=True), 4, axis=-2)
    den = s[..., 1] + 16
    whole, remainder = np.divmod(s[..., 0], den)
    return whole + (2 * remainder >= den)


def schedule(g, laws, mode="edit", *, return_actions=False):
    """Issue the incumbent during validation. Record the chosen action at proposal."""
    g = _gains(g)
    laws = np.asarray(laws)
    if (mode not in _MODES or not len(g) or laws.ndim != 4 or not len(laws) or
            laws.shape[1:] != (3, 8, 4) or laws.dtype.kind != "i"):
        raise ValueError("Invalid scheduling inputs")
    active = np.zeros((len(g), len(laws), 16), dtype=np.int16)
    actions = np.full_like(active, -1)
    if mode == "random":
        random = np.random.default_rng(41723).integers(0, 8, size=(13, 16))

    for b in range(len(g) - 1):
        current = active[b + 1]
        current[:] = active[b]
        if mode == "root":
            continue
        if mode == "exhaustive":
            k, w = np.nonzero(current < 73)
            price = g[b, w, current[k, w]]
            chosen = np.argmax(price, axis=1)
            actions[b, k, w] = chosen
            better = price.max(axis=1) > 0
            current[k[better], w[better]] = 8 * current[k[better], w[better]] + 1 + chosen[better]
            continue

        if b > 0:
            k, w = np.nonzero(actions[b - 1] >= 0)
            proposed = actions[b - 1, k, w]
            parent = current[k, w]
            accept = (g[b, w, parent, proposed] > 0) | (mode == "unchecked")
            current[k[accept], w[accept]] = (8 * parent + 1 + proposed)[accept]
        if b + 2 >= len(g):
            continue
        k, w = np.nonzero(current < (1 if mode == "shallow" else 73))
        parent = current[k, w]
        delta = g[b, w, parent]
        if mode == "fixed":
            chosen = b % 8
        elif mode == "random":
            chosen = random[b, w]
        elif mode == "greedy":
            chosen = delta.argmax(axis=1)
        else:
            lookup = laws
            if mode == "replay":
                lookup = np.broadcast_to(fit(stats(g[:b + 1])), laws.shape)
            possible = np.arange(4 if mode == "direct" else 8)
            rows = (possible + 4) % 8 if mode == "shuffle" else possible
            bins = _bin(delta[:, possible])
            scores = lookup[k[:, None], _DEPTH[parent, None], rows, bins]
            chosen = scores.argmax(axis=1)
        actions[b, k, w] = chosen
    return (active, actions) if return_actions else active
