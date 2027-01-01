"""Independent analyst replay with the writer held fixed across a read intervention."""
from math import floor

import numpy as np


def _rate(rows, width):
    if not rows:
        return [0.5] * width
    return [(sum(column) + .5) / (len(rows) + 1) for column in zip(*rows, strict=True)]


def _wire(previous, change):
    raw = 1 - change if previous else change
    return max(1, min(65535, floor(raw * 65536 + .5)))


def _predict(previous, rates, mass, options):
    # Each possible read set sums in identity rank order. Avoid reassociation
    # of the floating-point terms across Python versions.
    answers = []
    for enabled in options:
        total = weighted = 0.
        for k in enabled:
            total += mass[k]
            weighted += mass[k] * rates[k]
        answers.append(_wire(previous, weighted / total))
    return answers


def _width(bits, s, codes, erased, cells, extra, stats):
    # Identity is the group where a profile was born. Rebuild estimates from
    # the assigned groups instead of trusting the primary bank's accumulators.
    retained = {0: []}
    shadow = {0: []}
    fit = {0: False}
    last = {0: 0}
    streak = [0] * s
    length = 0

    def check_active(slot):
        active = shadow[slot]
        if len(active) != length or (active and [sum(x) for x in zip(*active, strict=True)] != streak):
            raise ValueError("Erased profile differs from consecutive groups since the last switch")

    for group in range(1, (len(bits) + s - 1) // s):
        start = s * group
        end = min(start + s, len(bits))
        slots = sorted(last, key=last.get, reverse=True)
        check_active(slots[0])
        for j, slot in enumerate(slots[1:]):
            cells[start:end, j] = (int(fit[slot]) << 2 |
                                   int(last[slot] <= group - 4) << 1 |
                                   int(len(retained[slot]) >= 4))
        fresh = len(slots)
        options = [[0] + [k for k in range(1, fresh) if permit & (1 << (k - 1))] + [fresh]
                   for permit in range(4)]
        priors = [4.] + [2.] * (fresh - 1) + [1.]
        mass = [priors.copy(), priors.copy()]
        rates = [[_rate(rows[k], s) for k in slots] + [[.5] * s] for rows in (retained, shadow)]
        changes = []
        for j, t in enumerate(range(start, end)):
            previous = bits[t - s]
            estimates = [[profile[j] for profile in bank] for bank in rates]
            codes[t] = _predict(previous, estimates[0], mass[0], options)
            erased[t] = _predict(previous, estimates[1], mass[1], options)
            extra[t] = _wire(previous, (streak[j] + .5) / (length + 1))

            event = int(bits[t] != previous)
            changes.append(event)
            for weights, predictions in zip(mass, estimates, strict=True):
                for k, p in enumerate(predictions):
                    weights[k] *= p if event else 1. - p

        if end - start < s:
            continue

        # Only the original full posterior decides who receives this group.
        winner = max(range(fresh + 1), key=mass[0].__getitem__)
        stats[0] += 1
        stats[4 if winner == fresh else winner + 1] += 1
        stats[6] += fresh >= 2
        stats[7] += fresh == 3
        for k, slot in enumerate(slots):
            fit[slot] = mass[0][k] / priors[k] > 2. ** -s
        if winner == fresh:
            slot = group
            if fresh == 3:
                for store in (last, fit, retained, shadow):
                    del store[slots[-1]]
                stats[5] += 1
            retained[slot] = []
            shadow[slot] = []
            fit[slot] = False
        else:
            slot = slots[winner]
            if winner != 0:
                shadow[slot].clear()

        if slot != slots[0]:
            length = 0
            streak = [0] * s
        length += 1
        for j, event in enumerate(changes):
            streak[j] += event
        last[slot] = group
        retained[slot].append(tuple(changes))
        shadow[slot].append(tuple(changes))
        check_active(slot)


def replay(y):
    """Price retained and erased banks using the same assignments and access cells."""
    data = np.asarray(y)
    if (data.ndim != 1 or not 1 <= data.size <= 1600 or data.dtype.kind not in 'biuf'
            or not np.isin(data, (0, 1)).all()):
        raise ValueError("Expected a fragment of 1 to 1600 raw bits")
    bits = data.astype(int).tolist()
    codes = np.full((len(bits), 32, 4), 32768, dtype=np.int32)
    erased = codes.copy()
    cells = np.full((len(bits), 32, 2), 8, dtype=np.int8)
    extra = np.full((len(bits), 32), 32768, dtype=np.int32)
    stats = np.zeros((32, 8), dtype=np.int64)
    for k, width in enumerate(range(2, 34)):
        _width(bits, width, codes[:, k], erased[:, k], cells[:, k], extra[:, k], stats[k])
    return dict(codes=codes, erased=erased, cells=cells, extra=extra, stats=stats)
