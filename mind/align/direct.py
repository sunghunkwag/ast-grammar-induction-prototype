"""Independent integer replay of the finite alignment screen.

Coordinates are (block, policy, reference lag), with a separate mass plane
for each alignment mode. No model or state is imported from the primary judge.
"""
from itertools import product

import numpy as np

from judge.referee import _LOSS

_LAW = np.asarray(list(product((16, 0, 4, 64, 112), (128, 0, 64, 224))), dtype=np.int64)
_ONE = 1 << 20
_FEE = np.array([0, *(int(x * _ONE + .5) for x in _LOSS[1:])], dtype=np.int64)
_LAGS = np.arange(1, 49, dtype=np.int64)
_START = 64
_BLOCK = 16
_MAX_MASS = max(48 * 3**16, _ONE + 3 * 48 // 2)
# The largest per-state normalization multiplies by 2^20. Issuance uses
# 2^13 instead. Both denominators, including rounding, fit the same bound.
if (7 * _ONE + 4) * 256 * _MAX_MASS > np.iinfo(np.int64).max:
    raise ArithmeticError("Alignment mass exceeds signed accumulator")


def _bits(y):
    y = np.asarray(y)
    if (y.ndim != 1 or y.dtype.kind not in "iub" or not 80 <= y.size <= 1600
            or y.size % _BLOCK or not ((y == 0) | (y == 1)).all()):
        raise ValueError("Expected a complete binary fragment")
    return y.astype(np.int64, copy=False)


def context(y):
    """Exclusive counts of disagreements from each lag's cumulative trace."""
    y = _bits(y)
    t = np.arange(_START, len(y))
    # Entry i is the count up to, but excluding, tick 48 + i.
    end = np.arange(48, len(y))[:, None]
    misses = np.zeros((len(end) + 1, 48), dtype=np.int64)
    np.cumsum(y[end] != y[end - _LAGS], axis=0, out=misses[1:])
    past = misses[t - 52] - misses[t - 64]
    last = misses[t - 48] - misses[t - 52]
    j = past.argmin(axis=1)
    row = np.arange(len(t))
    # A missing neighbor has cost five and therefore can never win.
    padded = np.pad(last, ((0, 0), (1, 1)), constant_values=5)
    r = last[row, j]
    c = np.zeros(len(y), dtype=np.int64)
    c[t] = (8 * (past[row, j] <= 2) + 4 * (r >= 2)
            + 2 * (padded[row, j + 2] < r) + (padded[row, j] < r))
    return c


def actions(y, rules):
    r = np.asarray(rules)
    if (r.ndim != 2 or not len(r) or r.shape[1] != 16 or r.dtype.kind not in "iu"
            or not ((0 <= r) & (r < len(_LAW))).all()):
        raise ValueError("Invalid action table")
    which = r.astype(np.int64, copy=False).T[context(y)]
    which[:_START] = 0
    return which


def _initial(y, t, lags):
    a = t[:, None, None] - np.arange(1, 17)[None, :, None]
    k = np.count_nonzero(y[a] == y[a - lags], axis=1)
    start = (3**k)[:, None, :]
    return start, np.zeros_like(start), np.zeros_like(start)


def _prune(state):
    flat = np.concatenate(state, axis=-1)
    chosen = flat.argmax(axis=-1, keepdims=True)
    retained = np.where(np.arange(144) == chosen, flat, 0)
    return tuple(np.split(retained, 3, axis=-1))


def _flow(state, index):
    """Send each source's residual mass to M after debiting valid moves."""
    m, i, d = state
    o = _LAW[index, 0, None]
    e = _LAW[index, 1, None]
    ins = np.zeros((*index.shape, 48), dtype=np.int64)
    delete = np.zeros_like(ins)
    ins[..., 1:] = m[..., :-1] * o + i[..., :-1] * e
    delete[..., :-1] = m[..., 1:] * o + d[..., 1:] * e
    stay = np.broadcast_to((m + i + d) * 256, ins.shape).copy()
    stay[..., :-1] -= ins[..., 1:]
    stay[..., 1:] -= delete[..., :-1]
    return stay, ins, delete


def _issue(flow, ref):
    m, i, d = flow
    copy = m + d
    prior = (copy + i).sum(axis=-1)
    # Numerators out of eight are 1 or 7 for copying and 4 for insertion.
    one = (copy * (1 + 6 * ref) + 4 * i).sum(axis=-1)
    return (8192 * one + prior // 2) // prior


def _posterior(flow, ref, outcome):
    m, i, d = flow
    likelihood = np.where(ref == outcome, 7, 1)
    weighted = m * likelihood, i * 4, d * likelihood
    total = sum(x.sum(axis=-1, keepdims=True) for x in weighted)
    return tuple((_ONE * x + total // 2) // total for x in weighted)


def _run(y, choices, *, shuffle=False, prune=False, counterfactual=False):
    """Execute a schedule. Counterfactual column zero evolves the shared state."""
    lags = 1 + ((17 * (_LAGS - 1)) % 48) if shuffle else _LAGS
    t = np.arange(_START, len(y), _BLOCK)
    state = _initial(y, t, lags)
    if prune:
        state = _prune(state)
    out = np.full(choices.shape, 32768, dtype=np.int64)
    for offset in range(_BLOCK):
        stamp = t + offset
        ref = y[stamp[:, None, None] - lags]
        flow = _flow(state, choices[stamp])
        out[stamp] = _issue(flow, ref)
        if counterfactual:
            flow = tuple(m[:, :1] for m in flow)
        state = _posterior(flow, ref, y[stamp, None, None])
        if prune:
            state = _prune(state)
    return out


def _bank(y, *, fixed):
    grid = np.broadcast_to(np.arange(len(_LAW)), (len(y), len(_LAW)))
    return _run(y, grid, counterfactual=fixed)


def _loss(y, q):
    return _FEE[np.where(y[:, None] == 1, q, 65536 - q)]


def train(y):
    y = _bits(y)
    losses = _loss(y, _bank(y, fixed=True))
    table = np.zeros((16, len(_LAW)), dtype=np.int64)
    np.add.at(table, context(y)[_START:], losses[_START:])
    return table


def fit(stats):
    data = np.asarray(stats)
    if (data.shape[-2:] != (16, len(_LAW)) or data.dtype.kind not in "iu"
            or (data < 0).any()):
        raise ValueError("Invalid alignment statistics")
    return data.argmin(axis=-1)


def predict(y, rules, mode="align"):
    y = _bits(y)
    ids = actions(y, rules)
    if mode == "teacher":
        return np.take_along_axis(_bank(y, fixed=True), ids, axis=1)
    if mode == "short":
        ids = 4 * (ids // 4) + 1
    elif mode not in ("align", "flat", "shuffle", "single"):
        raise ValueError("Unknown alignment replay mode")
    return _run(y, ids, shuffle=mode == "shuffle", prune=mode == "single")


def _grid(y, q):
    """Retain the exact likelihood product of each filter as a Python integer."""
    weight = [1] * q.shape[1]
    codes = []
    for bit, row in zip(y.tolist(), q.tolist(), strict=True):
        denominator = sum(weight)
        numerator = sum(w * p for w, p in zip(weight, row, strict=True))
        codes.append((numerator + denominator // 2) // denominator)
        weight = [w * (p if bit else 65536 - p) for w, p in zip(weight, row, strict=True)]
    return np.array(codes, dtype=np.int64)


def _winners(rows):
    """Select before adding each disclosed fee. Ties go to the first law."""
    return (rows.cumsum(axis=0) - rows).argmin(axis=1)


def controls(y):
    y = _bits(y)
    c = context(y)
    fees = _loss(y, _bank(y, fixed=True))
    replay = np.zeros((len(y), 1), dtype=np.int64)
    for k in range(16):
        selected = np.flatnonzero(c[_START:] == k) + _START
        replay[selected, 0] = _winners(fees[selected])
    rigid = np.full_like(replay, 5)
    bank = _bank(y, fixed=False)
    leader = bank[np.arange(len(y)), _winners(_loss(y, bank))]
    return np.column_stack((_run(y, replay), bank[:, 5], bank[:, 0],
                            _run(y, rigid, prune=True), _grid(y, bank), leader))
