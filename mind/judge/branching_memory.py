"""External two-history screen with a fixed pair of scored parents per group."""
from operator import index

import numpy as np

WIDTHS = range(2, 34)
_TOTAL = (0., 5., 7., 9.)
# At most 799 complete updates. Ten bits per count prevent interfield carries.
# A profile's low field counts groups, followed by the s position counts.
_BITS = 10
_FIELD = (1 << _BITS) - 1


class _Rates(dict):
    """Cache immutable probability vectors within a single fragment and width."""

    def __init__(self, s):
        super().__init__()
        self.shifts = range(_BITS, (s + 1) * _BITS, _BITS)
        self[0] = (.5,) * s

    def __missing__(self, profile):
        n = profile & _FIELD
        row = tuple((2 * ((profile >> shift) & _FIELD) + 1) / (2 * n + 2)
                    for shift in self.shifts)
        self[profile] = row
        return row


def _proposals(parent, update, a, b, c, f):
    """Parent order is active, recent, older. Fresh always proposes last."""
    x = parent[0]
    if len(parent) == 1:
        # On the first assignment, moving the empty profile to dormant
        # removes it and makes the first two proposals identical.
        return (((x + update,), a), ((update, x) if x else (update,), f))
    y = parent[1]
    if len(parent) == 2:
        return (((x + update, y), a), ((y + update, x), b), ((update, x, y), f))
    z = parent[2]
    return (((x + update, y, z), a), ((y + update, x, z), b),
            ((z + update, x, y), c), ((update, x, y), f))


def _path(bits, s, mask, rates, trace=None):
    first, second = (0,), None
    ratio = 0.
    previous = 4
    live = distinct = close = paired = recovered = small = evicted = scheduled = solo = 0
    cells = []
    codes = [32768] * min(s, len(bits))
    for start in range(s, len(bits), s):
        end = min(start + s, len(bits))
        other = second if second is not None else first
        scale = ratio * (_TOTAL[len(first)] / _TOTAL[len(other)])
        p = rates[first[0]]
        q = rates[first[1] if len(first) > 1 else 0]
        r = rates[first[2] if len(first) > 2 else 0]
        u = rates[other[0]]
        v = rates[other[1] if len(other) > 1 else 0]
        w = rates[other[2] if len(other) > 2 else 0]
        a = d = 4.
        b = 2. if len(first) > 1 else 0.
        c = 2. if len(first) > 2 else 0.
        e = 2. if len(other) > 1 else 0.
        h = 2. if len(other) > 2 else 0.
        f = k = 1.
        update = 1
        for j, t in enumerate(range(start, end)):
            last = bits[t - s]
            ap, bq, cr, middle = a * p[j], b * q[j], c * r[j], f * .5
            du, ev, hw, half = d * u[j], e * v[j], h * w[j], k * .5
            left = ap + bq + cr + middle
            right = du + ev + hw + half
            total = a + b + c + f
            other_total = d + e + h + k
            # The padding parent is scored, but its relative mass is zero.
            probability = (left + scale * right) / (total + scale * other_total)
            raw = 1. - probability if last else probability
            code = int(raw * 65536 + .5)
            codes.append(1 if code < 1 else 65535 if code > 65535 else code)
            if bits[t] != last:
                update |= 1 << (_BITS * (j + 1))
                a, b, c = ap, bq, cr
                d, e, h = du, ev, hw
            else:
                a *= 1. - p[j]
                b *= 1. - q[j]
                c *= 1. - r[j]
                d *= 1. - u[j]
                e *= 1. - v[j]
                h *= 1. - w[j]
            f, k = middle, half
        if end - start < s:
            break

        left = _proposals(first, update, a, b, c, f)
        right = _proposals(other, update, d, e, h, k)
        scheduled += len(left) + len(right)
        proposals = left
        if second is not None:
            proposals += tuple((state, mass * scale) for state, mass in right)
        live += len(proposals)
        # Dict insertion order retains the first origin for score ties.
        mass = {}
        for state, score in proposals:
            mass[state] = mass.get(state, 0.) + score
        distinct += len(mass)
        ranking = sorted(mass, key=mass.get, reverse=True)
        winner = ranking[0]
        origin = 0
        while proposals[origin][0] != winner:
            origin += 1
        recovery = origin >= len(left)
        recovered += recovery
        small += recovery and previous == 2
        source = other if recovery else first
        slot = origin - len(left) if recovery else origin
        evicted += slot == 3
        if trace is not None:
            trace.append((winner, recovery, slot, source))

        first = winner
        second, ratio = None, 0.
        if len(ranking) == 1:
            cell = 4
            solo += 1
        else:
            runner = ranking[1]
            near = mass[runner] >= .5 * mass[winner]
            close += near
            cell = 2 * near + ((winner[0] & _FIELD) >= 5)
            if (mask >> cell) & 1:
                second = runner
                ratio = mass[runner] / mass[winner]
                paired += 1
        cells.append(cell)
        previous = cell
    stats = [len(cells), live, distinct, live - distinct, len(cells) - solo,
             close, paired, recovered, small, evicted, scheduled, solo]
    return codes, cells, stats


def _inputs(y):
    y = np.asarray(y)
    if (y.ndim != 1 or not 1 <= len(y) <= 1600 or y.dtype.kind not in "biuf"
            or not np.all((y == 0) | (y == 1))):
        raise ValueError("Expected a fragment of 1 to 1600 raw bits")
    return y.astype(np.int32).tolist()


def _width(bits, s):
    rates = _Rates(s)
    records = [_path(bits, s, mask, rates) for mask in range(16)]
    codes, cells, stats = zip(*records, strict=True)
    return dict(codes=np.array(codes, np.int32).T.copy(),
                cells=np.array(cells, np.int8).T.copy(), stats=np.array(stats, np.int64))


def width(y, s):
    """One trajectory per retention mask. Cells label complete updates only."""
    s = index(s)
    if s not in WIDTHS:
        raise ValueError("Expected a width from 2 through 33")
    return _width(_inputs(y), s)


def bank(y):
    """Ascending width and mask order. Cell 4 denotes a unique successor."""
    bits = _inputs(y)
    codes = np.empty((len(bits), 32, 16), np.int32)
    stats = np.empty((32, 16, 12), np.int64)
    cells = np.empty((32, 16, 5), np.int64)
    for i, s in enumerate(WIDTHS):
        row = _width(bits, s)
        codes[:, i] = row["codes"]
        stats[i] = row["stats"]
        for mask in range(16):
            cells[i, mask] = np.bincount(row["cells"][:, mask], minlength=5)
    return dict(codes=codes, stats=stats, cells=cells)
