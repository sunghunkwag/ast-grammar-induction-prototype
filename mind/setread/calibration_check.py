"""Certify a proposed monotone Bernoulli calibration without refitting.

At every distinct input code, plot cumulative ones against cumulative count.
Each proposed block must be a chord between two of these points (including
the origin), with every intervening point on or above the chord. Strictly
increasing chord slopes then give the greatest convex minorant. Any convex
minorant is bounded by these chords between their endpoints.

For an interior slope p, the derivative of total log loss in nats over a
prefix of the block with k observations and s ones is (k*p-s)/(p*(1-p)).
Thus prefix sums of gradients are nonpositive and the block sum is zero.
By summation by parts, the gradient dotted with any monotone competitor
minus the block prediction is nonnegative. Each prefix gradient multiplies
the current competitor value minus the next. Convexity proves optimality.
Slopes zero and one fit pure blocks perfectly. Checking only after tied
observations ensures a single prediction for each distinct code. Merging
collinear segments makes the certificate canonical.
"""
from itertools import groupby
from numbers import Integral

import numpy as np


def certify(y, q, blocks):
    """Verify (largest code, count, ones) triples using exact integer prefixes."""
    y, q = np.asarray(y), np.asarray(q)
    if (y.ndim != 1 or not 1 <= len(y) <= 1600 or y.dtype.kind not in "biuf"
            or not np.all((y == 0) | (y == 1))):
        raise ValueError("Expected a binary calibration fragment")
    if (q.shape != y.shape or q.dtype.kind not in "iu"
            or q.min() < 512 or q.max() > 65024):
        raise ValueError("Expected one valid integer forecast per bit")
    if (not isinstance(blocks, (list, tuple, np.ndarray))
            or (isinstance(blocks, np.ndarray) and blocks.ndim != 2)
            or not 1 <= len(blocks) <= len(y)):
        raise ValueError("Invalid calibration partition")

    # Retain all and only feasible knot locations, independently of the proposal.
    rows = sorted(zip(q.tolist(), y.astype(int).tolist(), strict=True))
    points = []
    count = ones = 0
    for code, tied in groupby(rows, key=lambda row: row[0]):
        for _, bit in tied:
            count += 1
            ones += bit
        points.append((code, count, ones))

    index = start = before = 0
    prev_n, prev_s = 1, -1
    for block in blocks:
        if (not isinstance(block, (list, tuple, np.ndarray))
                or (isinstance(block, np.ndarray) and block.ndim != 1) or len(block) != 3
                or any(not isinstance(v, Integral) or isinstance(v, bool) for v in block)):
            raise ValueError("Expected an integer triple for every block")
        end, n, s = map(int, block)
        if not 0 <= s <= n or n <= 0 or prev_s*n >= s*prev_n:
            raise ValueError("Block fractions must be valid and strictly increasing")
        if index == len(points) or end < points[index][0]:
            raise ValueError("Empty or out-of-order block")
        while index < len(points) and points[index][0] <= end:
            code, count, ones = points[index]
            if (ones-before)*n < (count-start)*s:
                raise ValueError("A cumulative point lies below its proposed chord")
            index += 1
        if (code, count-start, ones-before) != (end, n, s):
            raise ValueError("Block endpoint or counts disagree with observations")
        start, before = count, ones
        prev_n, prev_s = n, s
    if index != len(points):
        raise ValueError("Calibration partition omits forecasts")
    return True
