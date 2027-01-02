"""Independent chronological replay of the one-group credit intervention."""
from math import prod
from operator import index

import numpy as np


def _rates(rows, width):
    if not rows:
        return [.5] * width
    return [(sum(col) + .5) / (len(rows) + 1) for col in zip(*rows, strict=True)]


def _odds(rows, observed):
    """Exact product likelihood of a complete validation vector."""
    n = len(rows)
    hits = [sum(row[j] == bit for row in rows) for j, bit in enumerate(observed)]
    return prod(2 * count + 1 for count in hits), (2 * n + 2) ** len(observed)


def _credit(rows, observed):
    included, den_in = _odds(rows, observed)
    excluded, den_out = _odds(rows[:-1], observed)
    return included * den_out > excluded * den_in


def _forecast(estimates, mass, j, previous):
    value = total = 0.
    for rates, weight in zip(estimates, mass, strict=True):
        value += rates[j] * weight
        total += weight
    raw = value / total
    if previous:
        raw = 1. - raw
    return min(65535, max(1, int(raw * 65536 + .5)))


def replay(y, s, masks):
    """Probe the group immediately following each eligible verdict.

    The writer stores literal assigned groups. Only its posterior assigns
    observations, even if the counterfactual favors another identity.
    """
    y = np.asarray(y)
    if (y.ndim != 1 or not 1 <= len(y) <= 1600 or y.dtype.kind not in "biuf"
            or not np.all((y == 0) | (y == 1))):
        raise ValueError("Expected 1 to 1600 raw bits")
    s = index(s)
    masks = tuple(index(m) for m in masks)
    if not 2 <= s <= 33 or not all(0 <= m < 256 for m in masks):
        raise ValueError("Invalid width or mask")
    bits = y.astype(np.int32).tolist()
    out = np.full((len(bits), 2 + len(masks)), 32768, np.int32)
    history = {0: []}
    last = {0: 0}
    committed = [{0: []} for _ in masks]
    cells = []
    fair = [.5] * s
    for g, start in enumerate(range(s, len(bits), s), 1):
        ids = sorted(history, key=last.get, reverse=True)
        active = ids[0]
        stop = min(start + s, len(bits))
        writer = [_rates(history[k], s) for k in ids] + [fair]
        probe = writer.copy()
        if stop - start == s and cells and cells[-1] != 8:
            # The old pending vector is now second-last in the winner's
            # history. Keep the newest group that validated it.
            rows = history[active]
            probe[0] = _rates(rows[:-2] + rows[-1:], s)
        estimates = [writer, probe]
        for ledger in committed:
            recent = _rates(ledger[active] + history[active][-1:], s)
            estimates.append([recent] + [_rates(ledger[k], s) for k in ids[1:]] + [fair])
        weights = [[4.] + [2.] * (len(ids) - 1) + [1.] for _ in estimates]
        events = []
        for j, t in enumerate(range(start, stop)):
            previous = bits[t - s]
            for k, (values, mass) in enumerate(zip(estimates, weights, strict=True)):
                out[t, k] = _forecast(values, mass, j, previous)
            change = bits[t] ^ previous
            events.append(change)
            for values, mass in zip(estimates, weights, strict=True):
                for i, rates in enumerate(values):
                    mass[i] *= rates[j] if change else 1. - rates[j]
        if len(events) != s:
            break

        slot_index = weights[0].index(max(weights[0]))
        if slot_index == len(ids):
            slot = g
            if len(ids) == 3:
                for store in [history, last, *committed]:
                    del store[ids[-1]]
            for store in [history, *committed]:
                store[slot] = []
        else:
            slot = ids[slot_index]
        rows = history[slot]
        cell = 8
        if rows:
            cell = 4 * _credit(rows, events) + 2 * (slot != active) + (len(rows) >= 4)
            for m, ledger in zip(masks, committed, strict=True):
                if m & (1 << cell):
                    ledger[slot].append(rows[-1])
        rows.append(tuple(events))
        last[slot] = g
        cells.append(cell)
    return dict(immediate=out[:, 0], removed=out[:, 1], codes=out[:, 2:],
                cells=np.array(cells, dtype=np.int8))
