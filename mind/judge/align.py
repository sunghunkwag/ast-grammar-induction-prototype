"""Causal, finite-precision alignment paths for the external opportunity judge.

Independent 16-tick filters can run side by side. Each column carries only
previously disclosed reference bits and its own normalized posterior. Actions
can change subsequent posteriors even when the issued codes happen to agree.
"""
from itertools import product

import numpy as np

from hiring.controls import check
from judge.cycle import LOSS

SCALE = 1 << 20
D = 48
BAND = np.arange(1, D+1, dtype=np.int64)
SHUFFLE = 1 + (17*(BAND-1)) % D
LAW = np.asarray(list(product((16, 0, 4, 64, 112), (128, 0, 64, 224))), dtype=np.int64)
RIGID = 5
UNITS = np.floor(SCALE*LOSS[1:]+0.5).astype(np.int64)

# The initial mass at any lag is at most 3^16. Each normalized share can
# overshoot its exact share by at most 1/2. Every transition conserves mass
# modulo the scale factor 256, then multiplies it by at most seven. Both the
# subsequent rounding numerator and the smaller wire numerator fit in int64.
MAX_TOTAL = max(D*3**16, SCALE+3*D//2)
check((SCALE+1)*7*256*MAX_TOTAL < 2**63, "Unsafe filter dimensions")


def _bits(y):
    x = np.asarray(y)
    check(x.ndim == 1 and x.dtype.kind in "biu" and np.all((x == 0) | (x == 1)),
          "Expected raw bits")
    return x.astype(np.int64, copy=False)


def _fragment(y):
    x = _bits(y)
    check(80 <= len(x) <= 1600 and len(x) % 16 == 0, "Expected complete alignment blocks")
    return x


def _rules(rules):
    table = np.asarray(rules)
    check(table.ndim == 2 and table.shape[1] == 16 and len(table) > 0
          and table.dtype.kind in "iu" and np.all((table >= 0) & (table < 20)),
          "Invalid gap table")
    return table.astype(np.int64, copy=False)


def context(y):
    """Choose a lag on twelve old bits, then test its two neighbors on four."""
    x = _fragment(y)
    ticks = np.arange(64, len(x))
    # The exclusive prefix counts below never include the current tick.
    idx = np.arange(48, len(x))[:, None]
    mismatch = x[idx] != x[idx-BAND]
    total = np.zeros((len(x)-48+1, D), dtype=np.int64)
    np.cumsum(mismatch, axis=0, out=total[1:])
    end = ticks-48
    old = total[end-4] - total[end-16]
    newer = total[end] - total[end-4]
    d = old.argmin(axis=1)
    row = np.arange(len(d))
    r = newer[row, d]
    plus = (d+1 < D) & (newer[row, np.minimum(d+1, D-1)] < r)
    minus = (d > 0) & (newer[row, np.maximum(d-1, 0)] < r)
    c = np.zeros(len(x), dtype=np.int64)
    c[64:] = 8*(old[row, d] <= 2) + 4*(r >= 2) + 2*plus + minus
    return c


def actions(y, rules):
    a = _rules(rules)[:, context(y)].T.copy()
    a[:64] = 0
    return a


def _prune(m):
    """Retain the heaviest state. C-order indexing breaks ties by mode and lag."""
    f = m.reshape(*m.shape[:2], 3*D)
    best = f.argmax(axis=-1, keepdims=True)
    out = np.zeros_like(f)
    np.put_along_axis(out, best, np.take_along_axis(f, best, axis=-1), axis=-1)
    return out.reshape(m.shape)


def _initialize(x, starts, lags, single):
    t = starts[:, None] - np.arange(1, 17)
    k = (x[t, None] == x[t[:, :, None]-lags]).sum(axis=1)
    m = np.zeros((len(starts), 1, 3, D), dtype=np.int64)
    m[:, 0, 0] = 3**k
    return _prune(m) if single else m


def _forward(m, a, ref):
    """Advance all incoming edges. 'ref' is [blocks,1,48], 'a' [blocks,paths]."""
    opening = LAW[a, 0, None]
    extension = LAW[a, 1, None]
    match, ins, delete = m[:, :, 0], m[:, :, 1], m[:, :, 2]
    branch = match * opening
    i = branch + ins * extension
    d = branch + delete * extension
    out = np.zeros((*a.shape, 3, D), dtype=np.int64)
    out[:, :, 0] = (match + ins + delete)*256 - i - d
    out[:, :, 1, 1:] = i[:, :, :-1]
    out[:, :, 2, :-1] = d[:, :, 1:]
    out[:, :, 0, -1] += i[:, :, -1]
    out[:, :, 0, 0] += d[:, :, 0]
    copies = out[:, :, 0] + out[:, :, 2]
    numerator = (copies*(1+6*ref)).sum(axis=-1) + 4*out[:, :, 1].sum(axis=-1)
    denom = 8*256*m.sum(axis=(-1,-2))
    q = (65536*numerator + denom//2)//denom
    return q, out


def _posterior(moved, ref, outcome, single):
    # Normalize only after multiplying by the likelihood of the disclosed bit.
    copy = 1 + 6*(ref == outcome)
    weights = moved.copy()
    weights[:, :, 0] *= copy
    weights[:, :, 2] *= copy
    weights[:, :, 1] *= 4
    denom = weights.sum(axis=(-1,-2), keepdims=True)
    weights *= SCALE
    weights += denom//2
    weights //= denom
    return _prune(weights) if single else weights


def initial(history, single=False, shuffle=False):
    """Initialize from the disclosed prefix at a block boundary."""
    x = _bits(history)
    check(len(x) >= 64, "Short initial history")
    return _initialize(x, np.array([len(x)]), SHUFFLE if shuffle else BAND, single)


def _saved(m, limit):
    x = np.asarray(m)
    check(x.dtype == np.int64 and x.shape == (1, 1, 3, D)
          and np.all((x >= 0) & (x <= limit)) and 0 < x.sum() <= limit,
          "Invalid alignment state")
    return x


def _reference(history, shuffle):
    x = _bits(history)
    check(len(x) >= D, "Short alignment history")
    return x[-(SHUFFLE if shuffle else BAND)][None, None, :]


def step(state, history, action, shuffle=False):
    """Issue a prediction from a saved state before receiving a new observation."""
    check(isinstance(action, (int, np.integer)) and 0 <= action < len(LAW), "Unknown action")
    q, moved = _forward(_saved(state, MAX_TOTAL), np.array([[action]]), _reference(history, shuffle))
    return int(q.item()), moved


def observe(transitioned, history, bit, single=False, shuffle=False):
    check(bit in (0,1), "Expected one observation")
    return _posterior(_saved(transitioned, MAX_TOTAL*256), _reference(history, shuffle), bit, single)


def _filters(x, schedule, *, single=False, shuffle=False, teacher=False):
    """Evaluate causal paths batched by reset block. Each column has a full action schedule.

    In teacher mode column zero must be Fixed. Discard every counterfactual
    state immediately after issuance and update only that first column.
    """
    lags = SHUFFLE if shuffle else BAND
    starts = np.arange(64, len(x), 16)
    m = _initialize(x, starts, lags, single)
    codes = np.full(schedule.shape, 32768, dtype=np.int64)
    if teacher:
        check((schedule[:, 0] == 0).all(), "Expected Fixed teacher")
    for offset in range(16):
        t = starts + offset
        ref = x[t[:, None]-lags][:, None, :]
        codes[t], moved = _forward(m, schedule[t], ref)
        m = _posterior(moved[:, :1] if teacher else moved, ref, x[t, None, None], single)
    check(codes.min() >= 8192 and codes.max() <= 57344, "Invalid alignment forecast")
    return codes


def _grid(x, teacher):
    return _filters(x, np.broadcast_to(np.arange(20), (len(x), 20)), teacher=teacher)


def _fee(x, q):
    return UNITS[np.where(x[:, None], q, 65536-q)-1]


def train(y):
    x = _fragment(y)
    q = _grid(x, True)
    totals = np.zeros((16, 20), dtype=np.int64)
    np.add.at(totals, context(x)[64:], _fee(x, q)[64:])
    return totals


def fit(stats):
    totals = np.asarray(stats)
    check(totals.shape[-2:] == (16,20) and totals.dtype.kind in "iu" and (totals >= 0).all(),
          "Invalid historical statistics")
    return totals.argmin(axis=-1)


def predict(y, rules, mode="align"):
    x = _fragment(y)
    a = actions(x, rules)
    check(mode in ("align","shuffle","single","flat","short","teacher"), "Unknown intervention")
    if mode == "teacher":
        return np.take_along_axis(_grid(x, True), a, axis=1)
    if mode == "short":
        a = 4*(a//4)+1
    return _filters(x, a, single=mode=="single", shuffle=mode=="shuffle")


def _replay(x, q):
    """Select on prior Fixed losses in the same context, never on the current loss."""
    c = context(x)
    price = _fee(x, q)
    schedule = np.zeros((len(x), 1), dtype=np.int64)
    for group in range(16):
        ticks = np.flatnonzero(c[64:] == group)+64
        if len(ticks) > 1:
            previous = np.cumsum(price[ticks[:-1]], axis=0)
            schedule[ticks[1:], 0] = previous.argmin(axis=1)
    return _filters(x, schedule)[:, 0]


def _mixture(x, paths):
    """Exact likelihood products. The uniform opening cancels between all members."""
    w = [1]*paths.shape[1]
    q = np.full(len(x), 32768, dtype=np.int64)
    for t in range(64, len(x)):
        row = paths[t].tolist()
        denom = sum(w)
        q[t] = (sum(m*p for m,p in zip(w, row, strict=True)) + denom//2)//denom
        if not x[t]:
            row = [65536-p for p in row]
        w = [m*p for m,p in zip(w, row, strict=True)]
    return q


def controls(y):
    x = _fragment(y)
    replay = _replay(x, _grid(x, True))
    paths = _grid(x, False)
    copy = _filters(x, np.full((len(x),1), RIGID, dtype=np.int64), single=True)[:, 0]
    mix = _mixture(x, paths)
    best = np.zeros(len(x), dtype=np.int64)
    best[1:] = _fee(x, paths).cumsum(axis=0)[:-1].argmin(axis=1)
    leader = paths[np.arange(len(x)), best]
    return np.column_stack((replay, paths[:, RIGID], paths[:, 0], copy, mix, leader))
