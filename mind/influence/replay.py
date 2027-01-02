"""Independent chronological replay of the signed influence screen.

The private baseline uses scalar counts. Only the external tariff is shared
with the batch implementation. The wake check is separate from native wakes.
"""
from copy import deepcopy
from math import log

import numpy as np

from judge.referee import _LOSS


_TARIFF = np.asarray(_LOSS)
_PRIOR = np.log2(1/129)
_WAKE = 81*8


class _State:
    def __init__(self):
        # One global bin plus lag phase bins and 2*lag crossed bins per lag.
        size = 1 + 3*sum(range(1, 65))
        self.count = [0]*size
        self.ones = [0]*size
        self.cost = np.zeros(129)
        self.t = 0
        self.history = [0]*65  # signed, zero means absent
        self.trace = [0]*16

    def read(self):
        bins = [0]
        start = 1
        for lag in range(1, 65):
            phase = self.t % lag
            bins.append(start + phase)
            bins.append(start + lag + 2*phase + int(self.history[-lag] == 1))
            start += 3*lag
        q = np.empty(129, dtype=np.int64)
        for i, b in enumerate(bins):
            # Half-count, then round half up via twice the numerator.
            den = self.count[b] + 1
            q[i] = ((2*self.ones[b]+1)*65536 + den) // (2*den)
        scores = _PRIOR - self.cost
        mass = np.exp2(scores - scores.max())
        base = min(64512, max(1024, int((q*mass).sum()/mass.sum() + 0.5)))
        lags = (1, 2, 3, 4, 8, 16, 32, 64)
        u = [self.history[-i] for i in lags]
        u += [self.history[-i]*self.history[-i-1] for i in lags]
        return bins, q, base, u

    def disclose(self, bins, q, base, u, bit):
        for b in bins:
            self.count[b] += 1
            self.ones[b] += bit
        self.cost += _TARIFF[q if bit else 65536-q]
        error = bit*65536 - base
        self.trace = [max(-262144, min(262144, round(31*x/32) + error*sign))
                      for x, sign in zip(self.trace, u, strict=True)]
        self.history = self.history[1:] + [2*bit-1]
        self.t += 1


def _segment(state, y, packed):
    n = len(y)
    result = dict(base=np.empty(n, dtype=np.int64),
                  components=np.empty((n, 129), dtype=np.int64),
                  trace=np.empty((n, 16), dtype=np.int64),
                  D=np.empty((n, 256)),
                  codes=np.empty((n, len(packed)), dtype=np.int32))
    for i in range(n):
        bins, q, base, u = state.read()
        result["base"][i] = base
        result["components"][i] = q
        result["trace"][i] = state.trace
        # Accumulate the signed bilinear form in integer units. Products
        # sum to at most 256 * 262144 * 32768, safely within int64.
        raw = np.outer(u, state.trace).ravel()
        result["D"][i] = raw / 2**22
        delta = (packed @ raw) / 2**34
        z = log(base/(65536-base)) + delta
        result["codes"][i] = np.clip(np.floor(65536/(1+np.exp(-z)) + 0.5), 1, 65535)
        state.disclose(bins, q, base, u, int(y[i]))
    return result


def replay(y, matrices):
    """Rebuild every prefix and verify an independent continuation at 81 bytes."""
    y = np.asarray(y)
    matrices = np.asarray(matrices)
    if (y.ndim != 1 or not 1 <= y.size <= 1600 or y.dtype.kind not in "biuf"
            or not np.all((y == 0) | (y == 1))):
        raise ValueError("Expected a single fragment of 1 to 1600 raw bits")
    if (matrices.ndim != 3 or matrices.shape[1:] != (16, 16)
            or matrices.dtype != np.int16):
        raise ValueError("Expected k signed int16 matrices, each 16 by 16")
    packed = matrices.astype(np.int64).reshape(len(matrices), 256)
    state = _State()
    first = _segment(state, y[:_WAKE], packed)
    if len(y) <= _WAKE:
        return first
    restored = deepcopy(state)
    rest = _segment(state, y[_WAKE:], packed)
    repeated = _segment(restored, y[_WAKE:], packed)
    for key in rest:
        if not np.array_equal(rest[key], repeated[key]):
            raise ArithmeticError(f"Wake changed {key}")
    for key, value in vars(state).items():
        if not np.array_equal(value, getattr(restored, key)):
            raise ArithmeticError(f"Wake changed final state {key}")
    return {key: np.concatenate((first[key], rest[key])) for key in first}
