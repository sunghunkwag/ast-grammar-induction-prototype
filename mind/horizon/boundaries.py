"""Independent minimum cost over trajectories with freely positioned switches."""
from operator import index

import numpy as np


def solve(price, spacing):
    """Return the exact price in the supplied integer units.

    Let prefix[e,k] be the cumulative cost of trajectory k before tick e.
    At an interior boundary e the current span can start at zero or at any
    earlier boundary s <= e-spacing. Paying for [s,e) adds the difference
    prefix[e,k] - prefix[s,k] to the best eligible prefix ending at s.
    Keep the minimum of these start terms separately for each trajectory.

    Adjacent spans may carry the same trajectory. Coalescing them preserves
    the price and only increases distances between actual switches.
    """
    a = np.asarray(price)
    if a.ndim != 2 or min(a.shape) < 1 or a.dtype != np.int64 or np.any(a < 0):
        raise ValueError("Expected a nonempty matrix of nonnegative int64 prices")
    ticks, paths = a.shape
    if isinstance(spacing, (bool, np.bool_)):
        raise ValueError("Invalid spacing")
    d = index(spacing)
    if not 1 <= d <= ticks:
        raise ValueError("Spacing must be between one and the trajectory length")
    # A Python integer check bounds every cumulative sum, difference and
    # complete path before using vectorized signed integer arithmetic.
    if sum(map(int, a.max(axis=1))) > np.iinfo(np.int64).max:
        raise OverflowError("Prices exceed the signed accumulation limit")

    prefix = np.zeros((ticks+1, paths), dtype=np.int64)
    np.cumsum(a, axis=0, out=prefix[1:])
    end = np.zeros(ticks, dtype=np.int64)
    # Zero allows any trajectory to start at tick zero, even if the
    # first span is shorter than d. It also keeps start terms nonpositive.
    start = np.zeros(paths, dtype=np.int64)
    for e in range(1, ticks):
        s = e-d
        if s > 0:
            np.minimum(start, end[s]-prefix[s], out=start)
        end[e] = (prefix[e]+start).min()

    # The final span has no lower bound except being nonempty. Include
    # every valid start, including tick zero and the last observed tick.
    last = (end[:, None]-prefix[:-1]).min(axis=0)
    return int((prefix[-1]+last).min())
