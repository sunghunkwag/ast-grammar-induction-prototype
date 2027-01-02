"""Independent scalar word reader and bounded continuation check for displacement."""
from copy import deepcopy

import numpy as np

from judge.referee import _LOSS


_TARIFF = np.asarray(_LOSS)
_WAKE = 81*8
_LAYOUT = tuple((w, low) for w in range(2, 18) for low in (False, True))


def _bits(y):
    y = np.asarray(y)
    if (y.ndim != 1 or not 1 <= y.size <= 1600 or y.dtype.kind not in "biuf"
            or not np.all((y == 0) | (y == 1))):
        raise ValueError("Expected 1 to 1600 bits")
    return y.astype(np.int64).tolist()


def _transition(w, previous, current):
    half = 1 << (w - 1)
    delta = (current - previous + half) % (2*half) - half
    length = abs(delta).bit_length()
    # The most negative displacement has length w and maps to the last band.
    return (length if delta >= 0 else w - 1 + length), (4*length + w - 1)//w


def counts(y):
    """Reconstruct historical counts from complete words only."""
    bits = "".join(map(str, _bits(y)))
    out = np.zeros((32, 5, 34), dtype=np.uint16)
    for r, (w, low) in enumerate(_LAYOUT):
        words = [int(bits[j:j+w][::-1] if low else bits[j:j+w], 2)
                 for j in range(0, len(bits)-w+1, w)]
        context = 0
        for a, b in zip(words, words[1:]):
            band, after = _transition(w, a, b)
            out[r, context, band] += 1
            context = after
    return out


def _bands(w):
    """Half-open signed intervals in table order."""
    pos = [(1 << i, 2 << i) for i in range(w-1)]
    half = 1 << (w-1)
    return [(0, 1), *pos, *((1-b, 1-a) for a, b in pos), (-half, 1-half)]


_INTERVALS = {w:_bands(w) for w in range(2, 18)}


def _prefix(x, period, length):
    """Signed count from 0 to x of integers whose residue is below length."""
    cycles, tail = divmod(x, period)
    return cycles*length + min(tail, length)


def _matches(w, low, used, prefix, previous):
    """Count the two sets of possible successors in each displacement band.

    Work on an unwrapped integer line. Each permitted prefix is a periodic
    interval for high bits first, or a periodic singleton for low bits first.
    Neither case requires deciding where the signed band wraps.
    """
    if low:
        period = 2 << used
        start, step, length = prefix, 1 << used, 1
    else:
        period = 1 << w
        step = length = 1 << (w - used - 1)
        start = 2*prefix*step
    offset = previous - start
    for left, right in _INTERVALS[w]:
        a, b = left + offset, right + offset
        yield (_prefix(b, period, length) - _prefix(a, period, length),
               _prefix(b-step, period, length) - _prefix(a-step, period, length))


def _weights(tables):
    tables = np.asarray(tables)
    if (tables.ndim != 4 or not len(tables) or tables.shape[1:] != (32, 5, 34)
            or tables.dtype != np.uint16):
        raise ValueError("Expected a batch of padded uint16 tables")
    weights = np.zeros((32, len(tables), 5, 34), dtype=np.int64)
    for r, (w, _) in enumerate(_LAYOUT):
        if np.any(tables[:, r, :, 2*w:]):
            raise ValueError("Nonzero padding")
        for band, (lo, hi) in enumerate(_INTERVALS[w]):
            scale = (1 << (w-2)) // (hi-lo)
            weights[r, :, :, band] = (2*tables[:, r, :, band].astype(np.int64) + 1)*scale
    return weights


class _State:
    def __init__(self, k):
        self.t = 0
        self.previous = [-1]*32
        self.partial = [0]*32
        self.context = [0]*32
        self.tally = np.zeros((32, 5, 34), dtype=np.uint16)
        self.cost = np.zeros((k, 32))

    def read(self, weights):
        matches = np.zeros((32, 34, 2), dtype=np.int64)
        for r, (w, low) in enumerate(_LAYOUT):
            if self.previous[r] < 0:
                # Equal contributions from the zero band give exactly one half.
                matches[r, 0] = 1
            else:
                matches[r, :2*w] = list(_matches(w, low, self.t % w, self.partial[r],
                                                 self.previous[r]))
        # Largest scaled numerator <= 65536 * 34 * 131071 * 32768 < 2**54.
        mass = weights[np.arange(32), :, self.context] @ matches
        total = mass[:, :, 0] + mass[:, :, 1]
        q = np.clip((65536*mass[:, :, 1] + total//2)//total, 1, 65535)
        q = np.ascontiguousarray(q.T)
        before = -5.0 - self.cost
        weight = np.exp2(before - before.max(axis=1, keepdims=True))
        p = (q*weight).sum(axis=1) / weight.sum(axis=1)
        return q, np.clip(np.floor(p+0.5), 1, 65535)

    def disclose(self, bit, q):
        self.cost += _TARIFF[q if bit else 65536-q]
        for r, (w, low) in enumerate(_LAYOUT):
            used = self.t % w
            current = self.partial[r]
            current = current + (bit << used) if low else 2*current + bit
            if used == w-1:
                if self.previous[r] >= 0:
                    band, after = _transition(w, self.previous[r], current)
                    self.tally[r, self.context[r], band] += 1
                    self.context[r] = after
                self.previous[r], self.partial[r] = current, 0
            else:
                self.partial[r] = current
        self.t += 1


def _segment(state, bits, weights):
    q = np.empty((len(bits), len(state.cost), 32), dtype=np.int32)
    codes = np.empty(q.shape[:2], dtype=np.int32)
    for i, bit in enumerate(bits):
        q[i], codes[i] = state.read(weights)
        state.disclose(bit, q[i])
    return dict(codes=codes, members=q)


def replay(y, counts):
    """Price all transferred tables and check the forecast and state after a wake."""
    bits, weights = _bits(y), _weights(counts)
    state = _State(weights.shape[1])
    out = _segment(state, bits[:_WAKE], weights)
    if len(bits) > _WAKE:
        restored = deepcopy(state)
        rest = _segment(state, bits[_WAKE:], weights)
        repeated = _segment(restored, bits[_WAKE:], weights)
        for key, result in rest.items():
            if not np.array_equal(result, repeated[key]):
                raise ArithmeticError(f"Wake changed {key}")
            out[key] = np.concatenate((out[key], result))
        for key, value in vars(state).items():
            if not np.array_equal(value, getattr(restored, key)):
                raise ArithmeticError(f"Wake changed final {key}")
    return dict(**out, counts=state.tally)
