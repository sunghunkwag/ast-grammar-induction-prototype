"""Independent history replay and isolated one-decision counterfactuals.

Each column of a profile is a bit string of its assigned changes, oldest
first. Leading zeros are retained by the explicit group count. Histories with
different strings can have identical sufficient statistics and must merge.
"""
from operator import index

import numpy as np


def _key(history):
    return tuple((n, tuple(map(int.bit_count, columns))) for n, columns in history)


def _score(history, previous, current):
    """One parent's prefix sums, final slot masses and initial total."""
    rates = [[(hits + .5) / (n + 1) for hits in counts]
             for n, counts in _key(history)]
    rates.append([.5] * len(previous))
    masses = [4.] + [2.] * (len(history) - 1) + [1.]
    initial = 2 * len(history) + 3
    prefixes = []
    for j, bit in enumerate(current):
        weighted = total = 0.
        for p, mass in zip(rates, masses, strict=True):
            weighted += mass * p[j]
            total += mass
        prefixes.append((weighted, total))
        change = previous[j] ^ bit
        for k, p in enumerate(rates):
            masses[k] *= p[j] if change else 1. - p[j]
    return prefixes, masses, initial


def _wire(previous, first, second=None, scale=0.):
    codes = []
    for j, (value, total) in enumerate(first):
        if second is not None:
            value += scale * second[j][0]
            total += scale * second[j][1]
        q = value / total
        if previous[j]:
            q = 1. - q
        codes.append(max(1, min(65535, int(65536 * q + .5))))
    return codes


def _successor(history, k, changes):
    fresh = k == len(history)
    if fresh:
        n, columns = 0, (0,) * len(changes)
    else:
        n, columns = history[k]
    active = n + 1, tuple((bits << 1) | x for bits, x in zip(columns, changes, strict=True))
    rest = tuple(p for i, p in enumerate(history) if i != k and p[0])
    return (active, *rest[:2]), fresh and len(rest) == 3


def _rank(parents, scored, scale, changes):
    """Stable ordering makes the first origin responsible for every tie."""
    weights, origins = {}, {}
    for i, history in enumerate(parents):
        for k, mass in enumerate(scored[i][1]):
            successor, evicted = _successor(history, k, changes)
            key = _key(successor)
            if key not in weights:
                weights[key] = 0.
                origins[key] = successor, i, evicted
            weights[key] += mass * scale if i else mass
    ordered = sorted(weights, key=weights.get, reverse=True)
    lead = ordered[0]
    winner, origin, eviction = origins[lead]
    if len(ordered) == 1:
        return (winner,), 0., 4, origin, eviction, 1
    other = ordered[1]
    ratio = weights[other] / weights[lead]
    close = weights[other] >= .5 * weights[lead]
    mature = winner[0][0] >= 5
    return ((winner, origins[other][0]), ratio, 2 * close + mature,
            origin, eviction, len(ordered))


def replay(y, s):
    """Replay all masks. Probe columns are runner alone, then the paired read.

    A probe uses the previous greedy decision only when the next group is
    complete. All other ticks in both probe columns equal mask zero.
    """
    y = np.asarray(y)
    if (y.ndim != 1 or not 1 <= len(y) <= 1600 or y.dtype.kind not in "biuf"
            or not np.all((y == 0) | (y == 1))):
        raise ValueError("Expected 1 to 1600 raw bits")
    s = index(s)
    if not 2 <= s <= 33:
        raise ValueError("Expected width 2 to 33")
    bits = y.astype(np.int64).tolist()
    codes = np.full((len(bits), 16), 32768, dtype=np.int32)
    probe = np.full((len(bits), 2), 32768, dtype=np.int32)
    cells = np.full((max(0, len(bits) // s - 1), 16), 4, dtype=np.int8)
    stats = np.zeros((16, 12), dtype=np.int64)
    initial = ((0, (0,) * s),)
    paths = [((initial,), 0.)] * 16
    trial = None
    for g, start in enumerate(range(s, len(bits), s)):
        stop = min(start + s, len(bits))
        previous, current = bits[start - s:start], bits[start:stop]
        complete = len(current) == s
        changes = tuple(a ^ b for a, b in zip(previous, current))
        # Identical immutable parents share prefix computations in this
        # replay. The scheduled counter includes discarded padding slots.
        reads, decisions = {}, {}

        def read(history):
            if history not in reads:
                reads[history] = _score(history, previous, current)
            return reads[history]

        for m, (parents, ratio) in enumerate(paths):
            scored = [read(parent) for parent in parents]
            first, masses, initial_total = scored[0]
            scale = ratio * (initial_total / scored[1][2]) if ratio else 0.
            second = scored[1][0] if ratio else None
            codes[start:stop, m] = _wire(previous, first, second, scale)
            if m == 0:
                if complete and trial is not None:
                    runner, relative = trial
                    alternate, _, total = read(runner)
                    probe[start:stop, 0] = _wire(previous, alternate)
                    probe[start:stop, 1] = _wire(previous, first, alternate,
                                                relative * (initial_total / total))
                else:
                    probe[start:stop] = codes[start:stop, :1]
            if not complete:
                continue

            key = parents, ratio
            if key not in decisions:
                decisions[key] = _rank(parents, scored, scale, changes)
            pair, relative, cell, recovered, evicted, distinct = decisions[key]
            cells[g, m] = cell
            if m == 0:
                trial = (pair[1], relative) if cell != 4 else None
            retain = cell != 4 and bool(m & (1 << cell))
            paths[m] = (pair, relative) if retain else (pair[:1], 0.)
            live = sum(len(row[1]) for row in scored)
            padded = live if len(parents) == 2 else 2 * len(masses)
            stats[m] += (1, live, distinct, live - distinct, cell != 4,
                         cell in (2, 3), retain, recovered,
                         bool(recovered and cells[g - 1, m] == 2),
                         evicted, padded, cell == 4)
    return dict(codes=codes, stats=stats, cells=cells, probe=probe)
