"""Home-only judge for transferring the degree of shrinkage in change histories."""
import numpy as np

from interleave.mix import mixture
from judge.cycle import LOSS
from judge.novelty import _WIDTHS, _bits

_ACTIONS = np.arange(17, dtype=np.int32)
_PENALTY = 16384 * (_ACTIONS.astype(np.int64) - 8)**2
_UNITS = np.zeros(65536, dtype=np.int64)
_UNITS[1:] = np.floor(LOSS[1:] * (1 << 20) + .5).astype(np.int64)
_AXES = {"depth": 1, "count": 2, "disagreement": 3}


def normalize(counts, volume=1, omit=None):
    """Find the lowest minimizing action after optional cell projection."""
    a = np.asarray(counts)
    cap = 64 * 1600 * 16 * (1 << 20)
    if (a.shape != (16, 36, 17) or a.dtype.kind not in 'iu'
            or (a < 0).any() or (a > cap).any()
            or not isinstance(volume, (int, np.integer)) or not 1 <= volume <= 8
            or omit not in (None, *_AXES)):
        raise ValueError("Invalid change prices, volume or projection")
    a = a.astype(np.int64, copy=False)
    if (a.sum(axis=1) > cap).any():
        raise ValueError("Historical price budget exceeded")
    if omit:
        cells = a.reshape(16, 4, 3, 3, 17)
        pooled = cells.sum(axis=_AXES[omit], keepdims=True)
        a = np.broadcast_to(pooled, cells.shape).reshape(a.shape)
    return (a + int(volume) * _PENALTY).argmin(axis=2).astype(np.uint8)


def _kt(n, h):
    return ((2*h + 1)*32768 + (n + 1)//2) // (n + 1)


def _entry(anchor, short, depth, pair):
    n, h = pair
    long = _kt(n, h)
    diff = abs(long - short)
    d = (depth >= 2) + (depth >= 4) + (depth >= 8)
    c = (n >= 2) + (n >= 8)
    b = (diff >= 4096) + (diff >= 16384)
    return anchor, short, long, 9*d + 3*c + b


def _contexts(bits, w, mode="normal", alternatives=False):
    """Build each context from the current prefix and completed changes.

    Each position has its own suffix map. A leading one distinguishes lengths,
    even when the prefix has leading zeros. A full change writes exactly
    w*(w+1)/2 pairs and no position reads the pending changes.
    """
    state = [{} for _ in range(w)]
    result = np.empty((3 if alternatives else 1, len(bits), 4), dtype=np.int32)
    result[:, :w] = (0, 32768, 32768, 0)
    for start in range(w, len(bits), w):
        prefix = 0
        pending = []
        for j in range(min(w, len(bits) - start)):
            t = start + j
            anchor = 0 if mode == "raw" else bits[start-w+(j+(mode == "displaced"))%w]
            table = state[j]
            base = table.get(1, (0, 0))
            short = _kt(*base)
            depth, pair = 0, base
            # A missing suffix implies all longer matches are missing too.
            for length in range(1, j+1):
                key = (1 << length) | (prefix & ((1 << length)-1))
                if key not in table:
                    break
                depth, pair = length, table[key]
            result[0, t] = _entry(anchor, short, depth, pair)
            if alternatives:
                small = min(depth, 2)
                key = (1 << small) | (prefix & ((1 << small)-1))
                result[1, t] = _entry(anchor, short, small, table.get(key, base))
                result[2, t] = _entry(anchor, short, depth, pair) if depth == j else (
                    _entry(anchor, short, 0, base))
            changed = bits[t] ^ anchor
            pending.append((prefix, changed))
            prefix = 2*prefix + changed
        if len(pending) == w:
            for j, (p, bit) in enumerate(pending):
                table = state[j]
                for length in range(j+1):
                    key = (1 << length) | (p & ((1 << length)-1))
                    n, h = table.get(key, (0, 0))
                    table[key] = n+1, h+bit
    return result


def _wire(context, actions):
    anchor, short, long, _ = context.T[:, :, None]
    q = short + ((long-short) * actions + 8) // 16
    return np.where(anchor, 65536-q, q).astype(np.int32, copy=False)


def _prices(y, w, normal):
    """Only the changes wholly contained in the fragment supply fitting data."""
    stop = max(w, len(y)//w*w)
    q = _wire(normal[w:stop], _ACTIONS)
    return _UNITS[np.where(y[w:stop, None], q, 65536-q)]


def counts(y):
    y = _bits(y)
    bits = y.tolist()
    result = np.zeros((16, 36, 17), dtype=np.int64)
    for i, w in enumerate(_WIDTHS):
        normal = _contexts(bits, w)[0]
        price = _prices(y, w, normal)
        np.add.at(result[i], normal[w:w+len(price), 3], price)
    return result


def _online(y, w, normal):
    # Charge word g to row g+1, so the prefix sum starts with completed words.
    price = _prices(y, w, normal)
    ledger = np.zeros((len(y)//w + 1, 36, 17), dtype=np.int64)
    positions = np.arange(w, w+len(price))
    np.add.at(ledger, (positions//w+1, normal[positions, 3]), price)
    np.cumsum(ledger, axis=0, out=ledger)
    past = ledger[np.arange(len(y))//w, normal[:, 3]]
    return (past + _PENALTY).argmin(axis=1).astype(np.int32)


def features(y):
    y = _bits(y).copy()
    bits = y.tolist()
    rows = []
    for w in _WIDTHS:
        normal, short, exact = _contexts(bits, w, alternatives=True)
        displaced = _contexts(bits, w, "displaced")[0]
        raw = _contexts(bits, w, "raw")[0]
        actions = np.broadcast_to(np.array([0, 0, 8, 16], dtype=np.int32), (len(y), 4)).copy()
        actions[:, 1] = _online(y, w, normal)
        rows.append(dict(normal=normal, fixed=_wire(normal, actions),
                         other=(displaced, short, exact, raw)))
    return dict(y=y, rows=rows)


def _laws(laws):
    a = np.asarray(laws)
    if (a.ndim != 3 or a.shape[1:] != (16, 36) or a.dtype != np.uint8
            or not 1 <= len(a) <= 140 or (a > 16).any()):
        raise ValueError("Expected a bank of unsigned byte actions")
    return a


def _predict(ctx, laws):
    return _wire(ctx, laws[:, ctx[:, 3]].T)


def members(f, laws):
    laws = _laws(laws)
    out = np.empty((len(f['y']), len(laws), 16), dtype=np.int32)
    for i, row in enumerate(f['rows']):
        out[:, :, i] = _predict(row['normal'], laws[:, i])
    return out


def fixed(f):
    """Columns Position, Online, Half and Long across the 16 widths."""
    return np.stack([row['fixed'] for row in f['rows']], axis=-1)


def control_members(f, panel, local, seed, cache=None):
    if np.shape(panel) != (4, 16, 36) or np.shape(local) != (16, 36):
        raise ValueError("Unexpected change control inventory")
    laws = _laws(np.concatenate((np.asarray(local)[None], panel)))
    out = np.empty((len(f['y']), 13, 16), dtype=np.int32)
    out[:, [0, 1, 3, 12]] = fixed(f) if cache is None else cache
    for i, row in enumerate(f['rows']):
        out[:, [2, 4, 6, 7, 8], i] = _predict(row['normal'], laws[:, i])
        for j, other in zip((5, 9, 10, 11), row['other'], strict=True):
            out[:, j, i] = _predict(other, laws[1:2, i])[:, 0]
    return out


def controls(f, panel, local, seed, cache=None):
    paths = control_members(f, panel, local, seed, cache)
    return np.column_stack([mixture(f['y'], np.ascontiguousarray(path))
                            for path in paths.transpose(1, 0, 2)]).astype(np.int32)
