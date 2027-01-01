"""External delayed-credit replay. Each width has a common causal routing archive."""
from operator import index

import numpy as np

from judge.regimes import WIDTHS, _Profile, _wire

# Rows are credit cells. Each column selects the cells admitted by one rule.
_RULES = ((np.arange(256) >> np.arange(8)[:, None]) & 1).astype(np.float64)


def _credit(n, totals, pending, current):
    """Compare the two predictive likelihoods exactly, excluding ties."""
    given = without = 1
    for e, old, bit in zip(totals, pending, current, strict=True):
        matches = e if bit else n - e
        given *= 2 * matches + 1
        without *= 2 * (matches - int(old == bit)) + 1
    return given * n ** len(current) > without * (n + 1) ** len(current)


def _inputs(y):
    y = np.asarray(y)
    if (y.ndim != 1 or not 1 <= len(y) <= 1600 or y.dtype.kind not in "biuf"
            or not np.all((y == 0) | (y == 1))):
        raise ValueError("Expected a fragment of 1 to 1600 raw bits")
    return y.astype(np.int32).tolist()


def _route(bits, s):
    """Save a new count snapshot only after scoring each complete group.

    Snapshot g is the identity that won group g, as of its assignment.
    It is active at the start of group g+1. Dormant profiles refer back
    to the snapshot of their last win. Eviction drops the reference.
    """
    n = len(bits)
    rows = (n - 1) // s
    complete = max(0, n // s - 1)
    slots = np.zeros((rows, 2), np.int32)
    cells = np.full(complete, 8, np.int8)
    winners = np.empty(complete, np.int8)
    stats = np.zeros(8, np.int64)
    immediate = np.full(n, 32768, np.int32)
    # First column of each record counts observations. Remaining columns
    # count changed bits by position. Pending is disjoint from committed.
    committed = np.zeros((rows + 1, s + 1, 8), np.int16)
    pending = np.zeros((rows + 1, s + 1), np.int16)
    profiles = [_Profile(s)]
    for g, start in enumerate(range(s, n, s), 1):
        stop = min(n, start + s)
        active = profiles[0].rates
        recent = profiles[1].rates if len(profiles) > 1 else None
        older = profiles[2].rates if len(profiles) > 2 else None
        for j, p in enumerate(profiles[1:]):
            slots[g - 1, j] = p.last
        a, b, c, f = 4., 2. if recent else 0., 2. if older else 0., 1.
        changes = []
        for j, t in enumerate(range(start, stop)):
            last = bits[t - s]
            p = active[j]
            q = recent[j] if recent else .5
            r = older[j] if older else .5
            ap, bq, cr, half = a * p, b * q, c * r, f * .5
            immediate[t] = _wire(last, (ap + bq + cr + half) / (a + b + c + f))
            change = last ^ bits[t]
            changes.append(change)
            if change:
                a, b, c = ap, bq, cr
            else:
                a *= 1 - p
                b *= 1 - q
                c *= 1 - r
            f = half
        if stop - start < s:
            break
        mass = a, b, c, f
        win = mass.index(max(mass))
        winners[g - 1] = win
        stats[0] += 1
        stats[1 + win] += 1
        stats[6] += len(profiles) > 1
        stats[7] += len(profiles) > 2
        if win == 3:
            if len(profiles) == 3:
                profiles.pop()
                stats[5] += 1
            profiles.insert(0, _Profile(s))
        elif win:
            profiles.insert(0, profiles.pop(win))
        profile = profiles[0]
        if profile.n:
            old = profile.last
            good = _credit(profile.n, profile.changes, pending[old, 1:], changes)
            cell = 4 * good + 2 * (win != 0) + (profile.n >= 4)
            cells[g - 1] = cell
            committed[g] = committed[old]
            committed[g, :, cell] += pending[old]
        pending[g, 0] = 1
        pending[g, 1:] = changes
        profile.assign(g, changes)
    return dict(immediate=immediate, stats=stats, winners=winners, cells=cells), slots, committed, pending


def _predict(bits, s, slots, committed, pending):
    n = len(bits)
    rows = len(slots)
    out = np.full((n, 256), 32768, np.int32)
    if not rows:
        return out
    # Only complete earlier groups can contribute. All entries are small
    # integers, so summing the permitted columns is exact in binary64.
    counts = committed[:rows].astype(np.float64) @ _RULES
    active = counts + pending[:rows, :, None]
    p = (active[:, 1:] + .5) / (active[:, :1] + 1.)
    dormant = (counts[:, 1:] + .5) / (counts[:, :1] + 1.)
    # Padding can follow the final real bit but never precede one.
    previous = np.zeros((rows * s,), bool)
    previous[:n - s] = bits[:-s]
    event = np.zeros_like(previous)
    event[:n - s] = previous[:n - s] ^ bits[s:]
    event = event.reshape(rows, s, 1)
    mass = np.empty_like(p)

    def prefixes(rates, initial):
        mass[:, 0] = initial
        # Shift the likelihood by one bit. Multiplication starts with
        # the prior mass and follows position order within each group.
        mass[:, 1:] = np.where(event[:, :-1], rates[:, :-1], 1. - rates[:, :-1])
        np.cumprod(mass, axis=1, out=mass)

    prefixes(p, 4.)
    denominator = mass.copy()
    numerator = mass * p
    for ids in slots.T:
        q = dormant[ids]
        prefixes(q, 2. * (ids[:, None] != 0))
        denominator += mass
        numerator += mass * q
    fresh = np.exp2(-np.arange(s, dtype=float))[None, :, None]
    numerator += fresh * .5
    denominator += fresh
    raw = (numerator / denominator).reshape(-1, 256)
    raw[previous] = 1. - raw[previous]
    out[s:] = np.clip(raw[:n - s] * 65536 + .5, 1, 65535)
    return out


def _width(bits, s):
    result, slots, committed, pending = _route(bits, s)
    result["codes"] = _predict(bits, s, slots, committed, pending)
    return result


def width(y, s):
    """One width. Cells and winners cover complete post-initial groups only."""
    s = index(s)
    if s not in WIDTHS:
        raise ValueError("Expected a width from 2 through 33")
    return _width(_inputs(y), s)


def bank(y):
    """Width axis in ascending order, rule axis in integer mask order."""
    bits = _inputs(y)
    codes = np.empty((len(bits), 32, 256), np.int32)
    immediate = np.empty((len(bits), 32), np.int32)
    stats = np.empty((32, 8), np.int64)
    credits = np.empty((32, 9), np.int64)
    for i, s in enumerate(WIDTHS):
        row = _width(bits, s)
        codes[:, i] = row["codes"]
        immediate[:, i] = row["immediate"]
        stats[i] = row["stats"]
        credits[i] = np.bincount(row["cells"], minlength=9)
    return dict(codes=codes, immediate=immediate, stats=stats, credits=credits)
