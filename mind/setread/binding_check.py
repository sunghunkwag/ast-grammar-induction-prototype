"""Rebuild all four width banks, then verify the crossed predictions exactly."""
from operator import mul

import numpy as np

from setread import direct


def check_cross(y, laws, banks, q):
    """Check one private fragment. Return only the number of verified mixtures.

    At tick t every unnormalized width probability has denominator
    16 * 65536**t. The common denominator cancels in the posterior mean.
    Compare with that rational mean directly, allowing one wire unit.
    """
    y, laws, banks, q = map(np.asarray, (y, laws, banks, q))
    if (y.ndim != 1 or not 1 <= len(y) <= 1600 or y.dtype.kind not in "biuf"
            or not np.all((y == 0) | (y == 1))):
        raise ValueError("Expected a single binary fragment")
    if laws.shape != (8, 120) or laws.dtype != np.int16:
        raise ValueError("Expected eight signed 16-bit historical fits")
    if (banks.shape != (len(y), 8, 4, 16) or banks.dtype != np.int32
            or q.shape != (len(y), 8, 4, 4) or q.dtype != np.int32
            or q.min() < 512 or q.max() > 65024):
        raise ValueError("Invalid crossed forecast layout or wire codes")

    # Adjacent policies in the augmented bank have identical E, W and v.
    models = np.repeat(laws, 2, axis=0)
    models[1::2, 112:] = 0
    for offset, mode in enumerate(("standard", "shuffle")):
        rebuilt = direct.members(y, models, mode).reshape(len(y), 8, 2, 16)
        if not np.array_equal(rebuilt, banks[:, :, offset::2]):
            raise ValueError("Independent width forecasts disagree")

    bits = y.tolist()
    for panel in range(8):
        rows = banks[:, panel].tolist()
        codes = q[:, panel].tolist()
        for j in range(4):
            mass = [1]*16
            for bit, forecasts, issued in zip(bits, rows, codes, strict=True):
                denominator = sum(mass)
                # Reuse the diagonal numerator terms for this history's update.
                right = list(map(mul, mass, forecasts[j]))
                for i in range(4):
                    numerator = sum(right) if i == j else sum(map(mul, mass, forecasts[i]))
                    if abs(numerator - issued[i][j]*denominator) > denominator:
                        raise ArithmeticError("Crossed prediction outside one exact posterior unit")
                mass = right if bit else [(m << 16) - r for m, r in zip(mass, right, strict=True)]
    return q.size
