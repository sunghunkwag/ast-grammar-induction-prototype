"""Judge-only likelihood limits for static coordinate distributions.

Frequencies, fitted weights and complete-block observations remain private.
Only costs and certificate gaps leave the diagnostic.
"""
from collections import Counter
from fractions import Fraction
from math import fsum, log, log1p, prod

import numpy as np

from hiring.controls import check
from judge import lift
from lift import direct


NAMES = ("Value", "Change", "Per-coordinate choice", "Soft certificate",
         "Soft feasible", "Joint")
ITERATIONS = 32
GRID = 1 << 24
DUAL = 1 << 40


def _integer_price(p):
    """floor(-log2(p)) for a positive rational at most one, including ties."""
    check(0 < p <= 1, "Invalid block likelihood")
    a, b = p.numerator, p.denominator
    j = b.bit_length() - a.bit_length()
    return j - int((a << j) > b)


def _price(p):
    # Compute only the small remainder through floating point, including
    # when p is close to one or its denominator spans thousands of bits.
    whole = _integer_price(p)
    scale = p.numerator << whole
    return whole + log1p((p.denominator - scale) / scale) / log(2.0)


def _events(rows, k):
    """One value-by-change histogram for each program and coordinate."""
    n, count = rows.shape
    change = rows.copy()
    change[1:] = (rows[1:] - rows[:-1]) % k
    bins = (np.arange(count)*k + rows)*k + change
    return np.bincount(bins.ravel(), minlength=count*k*k).reshape(count, k, k)


def _fit(events):
    """EM in binary64, with deterministic sums in ascending bin order."""
    n = events.sum(axis=(1, 2))[:, None]
    k = events.shape[-1]
    check((n > 0).all(), "Empty coordinate model")
    value = np.full((len(events), k), 1.0/(2*k), dtype=np.float64)
    change = value.copy()
    for _ in range(ITERATIONS):
        scale = value[:, :, None] + change[:, None, :]
        # Empty bins may have carried zero mass since the first iteration.
        check(((scale > 0) | (events == 0)).all(), "Lost an occupied bin")
        scale[scale == 0] = 1
        val = (events * (value[:, :, None] / scale)).sum(axis=2)
        diff = (events * (change[:, None, :] / scale)).sum(axis=1)
        value, change = val/n, diff/n
    check((np.abs(value.sum(axis=1) + change.sum(axis=1) - 1) < 1e-12).all(),
          "Unnormalized EM vector")
    return np.floor(np.stack((value, change), axis=1)*GRID).astype(np.int64) + 1


def _mass(counts):
    """Maximized histogram likelihood of one ordered sequence."""
    return Fraction(prod(c**c for c in counts if c), sum(counts)**sum(counts))


def _coordinate(hist, weights, stream):
    """Return exact pure, soft upper and soft feasible likelihoods."""
    n = len(stream)
    v = hist.sum(axis=1).tolist()
    d = hist.sum(axis=0).tolist()
    pure_v, pure_d = _mass(v), _mass(d)
    s = weights[0, :, None] + weights[1, None, :]
    b = (DUAL+s-1)//s
    # At most 200 observations, each multiplier <= 2**40. The weighted
    # sums are safe in int64. Every product below uses Python integers.
    contributions = hist*b
    cap = int(max(contributions.sum(axis=1).max(), contributions.sum(axis=0).max()))
    i, j = np.nonzero(hist)
    multiplicity = hist[i, j].tolist()
    def product(values):
        return prod(x**m for x, m in zip(values[i, j].tolist(), multiplicity, strict=True))
    numer, dual_product = product(s), product(b)
    feasible = Fraction(numer, int(weights.sum())**n)
    certificate = min(Fraction(1), Fraction(cap**n, n**n * dual_product))

    # Independent chronological calculation. Start from the other
    # coordinate implementation and recompute changes using scalar integers.
    left, right = weights.tolist()
    k = len(left)
    previous = 0
    counts = Counter()
    bins = [0]*(2*k)
    primal = dual = 1
    for z in stream:
        delta = (z - previous) % k
        previous = z
        counts[z, delta] += 1
        total = left[z] + right[delta]
        charge = -(-DUAL // total)
        bins[z] += charge
        bins[k+delta] += charge
        primal *= total
        dual *= charge
    check(sum(multiplicity) == n and len(multiplicity) == len(counts) and
          all(hist[key] == count for key, count in counts.items()), "Event grouping drift")
    check(feasible == Fraction(primal, (sum(left)+sum(right))**n)
          and certificate == min(1, Fraction(max(bins), n)**n / dual)
          and cap == max(bins) and dual_product == dual,
          "Likelihood or price certificate mismatch")
    check(max(pure_v, pure_d, feasible) <= certificate <= 1, "Invalid upper likelihood")
    return pure_v, pure_d, max(pure_v, pure_d), certificate, feasible


def _programs(y, w):
    """Exact likelihoods for all 36 programs under one block width."""
    k = 1 << w
    n = len(y)//(4*w)
    check(1 <= n <= 200, "Unexpected complete block count")
    raw = y[:n*4*w].reshape(n, 4*w) @ (1 << np.arange(4*w-1, -1, -1))
    histogram = sorted(Counter(raw.tolist()).values())
    joint = _mass(histogram)
    primary = lift.coordinates(y, w)
    reference = direct.coordinates(y, w)
    check(primary.shape == (n, 36, 4) and np.array_equal(primary, reference),
          "Private coordinate mismatch")
    events = _events(primary.reshape(n, -1), k)
    weights = _fit(events)
    costs = []
    for program in range(36):
        cols = reference[:, program].T.tolist()
        freq = Counter(zip(*cols, strict=True))
        check(sorted(freq.values()) == histogram, "Bijection changed joint counts")
        factors = [_coordinate(events[j], weights[j], col)
                   for j, col in enumerate(cols, start=4*program)]
        combined = tuple(prod(line) for line in zip(*factors, strict=True))
        check(combined[0] <= joint, "Product of marginals beat joint maximum")
        costs.append((*combined, joint))
    return costs


def measure(y):
    """Return width-wise best prices and per-program soft gaps, in bits."""
    y = np.asarray(y)
    check(y.shape == (1600,) and y.dtype.kind in "biu" and ((y == 0) | (y == 1)).all(),
          "Expected a complete 1,600-bit query")
    y = y.astype(np.int64, copy=False)
    floors, prices, gaps = [], [], []
    for width in (2, 3, 4):
        programs = _programs(y, width)
        best = [max(line) for line in zip(*programs, strict=True)]
        floors.append([_integer_price(p) for p in best])
        prices.append([_price(p) for p in best])
        brackets = [_price(item[4]/item[3]) for item in programs]
        gaps.append([fsum(brackets)/len(brackets), max(brackets)])
    return dict(floors=np.array(floors, np.int64), prices=np.array(prices, np.float64),
                gap=np.array(gaps, np.float64))
