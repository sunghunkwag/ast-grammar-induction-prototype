"""Analyst-only, whole-query bound for the radius-six influence family.

The numerical search only supplies a witness and a vector of dual probabilities.
The latter gives a certificate even if the search fails to converge. Neither
quantity can enter the causal paths, the eligibility numerator or training.
"""
from decimal import Context, Decimal, ROUND_CEILING, ROUND_FLOOR, localcontext
from math import sqrt

import numpy as np


DESIGN = 1 << 22
DUAL = 1 << 28
WIRE = 1 << 16
RADIUS = 6
SCALE = 4096
ITERATIONS = 256
MICRO = 1_000_000
TARIFF = 1_000  # 0.001 bit per query in microbits


def _inputs(y, base, D):
    y, base, D = map(np.asarray, (y, base, D))
    if (y.ndim != 1 or not 1 <= y.size <= 1600 or y.dtype.kind not in "biuf"
            or not np.all((y == 0) | (y == 1))):
        raise ValueError("Expected one fragment of 1 to 1600 bits")
    if (base.shape != y.shape or base.dtype.kind not in "iu"
            or not np.all((base >= 1024) & (base <= 64512))):
        raise ValueError("Expected one clipped baseline code per bit")
    if (D.shape != (y.size, 256) or D.dtype.kind not in "iuf" or D.itemsize > 8
            or not np.all((D >= -1) & (D <= 1))):
        raise ValueError("Invalid influence features")
    scaled = D.astype(np.float64, copy=False) * DESIGN
    units = scaled.astype(np.int64)
    # Even before checking the norm, the squared row sum is at most 2^52.
    squares = np.sum(units * units, axis=1)
    if not np.array_equal(units, scaled) or np.any(squares > DESIGN**2):
        raise ValueError("Expected exact Q22 rows of norm at most one")
    return y.astype(np.int64), base.astype(np.int64), units, squares


def _certificate(y, base, units, squares, duals):
    """Use exact integer dot products and outward-rounded Decimal bounds.

    Write z=logit(p)+Dw. The loss at any w in nats is at least
    sum[H(q)+(q-y)logit(p)] - 6 ||D.T(q-y)||_2 by the Bernoulli
    variational inequality and Cauchy-Schwarz. Here q=duals/2^28.
    Decimal.ln, exp and sqrt round to nearest. Step one representable
    number outward for each of these, directing all arithmetic separately.
    """
    q = np.asarray(duals)
    if (q.shape != y.shape or q.dtype.kind not in "iu"
            or not np.all((q >= 0) & (q <= DUAL))):
        raise ValueError("Invalid Q28 dual probabilities")
    residual = q.astype(np.int64) - y * DUAL
    # Each partial dot sum is bounded by 1600 * 2^50 < 2^61.
    gradient = units.T @ residual
    squared = sum(int(v)**2 for v in gradient)
    assigned = np.where(y, base, WIRE - base).tolist()
    with localcontext(Context(prec=50, rounding=ROUND_CEILING)) as ctx:
        penalty = (RADIUS * Decimal(squared).sqrt().next_plus() / (DESIGN * DUAL)
                   if squared else Decimal(0))
        # If a is the ideal probability of the observed bit, rounding can
        # save at most ln(1+1/(65536 a)). Bound its reciprocal using the
        # exact baseline odds and the row-specific maximum logit displacement.
        allowance = Decimal(0)
        for code, row in zip(assigned, squares.tolist(), strict=True):
            shift = RADIUS * Decimal(row).sqrt().next_plus() / DESIGN if row else Decimal(0)
            reciprocal = 1 + Decimal(WIRE - code) / code * shift.exp().next_plus()
            allowance += (1 + reciprocal / WIRE).ln().next_plus()
        rounding = int((MICRO * allowance / Decimal(2).ln().next_minus()).to_integral_value())

        ctx.rounding = ROUND_FLOOR
        lower = Decimal(0)
        for code, diff in zip(assigned, residual.tolist(), strict=True):
            # r is the dual mass on the opposite outcome. Both r and 1-r
            # are exact decimals since the denominator is 2^28.
            r = Decimal(abs(diff)) / DUAL
            if 0 < r < 1:
                lower += r * r.ln().next_plus().copy_negate()
                lower += (1-r) * (1-r).ln().next_plus().copy_negate()
            if r and code != WIRE // 2:
                lower += r * (Decimal(WIRE - code) / code).ln().next_minus()
        ideal = int((MICRO * max(0, lower - penalty) /
                     Decimal(2).ln().next_plus()).to_integral_value())
    return ideal, rounding, max(0, ideal - rounding - TARIFF)


def certify(y, base, D, duals):
    """Return (ideal lower bound, wire allowance, priced lower bound) in microbits."""
    return _certificate(*_inputs(y, base, D), duals)


def solve(y, base, D):
    """Find a hindsight Q12 witness and certify a bound over *real* matrices.

    Use accelerated projected gradient on summed logistic loss with smoothness
    estimate lambda_max(D.T @ D) / 4. The optimizer is outside the proof.
    """
    y, base, units, squares = _inputs(y, base, D)
    D = units / DESIGN
    offset = np.log(base / (WIRE - base))
    smoothness = np.linalg.eigvalsh(D.T @ D)[-1] / 4
    step = 1 / smoothness if smoothness > 0 else 0.
    w = z = np.zeros(256)
    t = 1.
    for _ in range(ITERATIONS):
        p = 1 / (1 + np.exp(-(offset + D @ z)))
        candidate = z - step * (D.T @ (p - y))
        norm = np.linalg.norm(candidate)
        if norm > RADIUS:
            candidate *= RADIUS / norm
        t_next = (1 + sqrt(1 + 4*t*t)) / 2
        z = candidate + ((t-1) / t_next) * (candidate - w)
        w, t = candidate, t_next

    packed = np.trunc(w * SCALE).astype(np.int64)
    if not np.isfinite(w).all() or int(packed @ packed) > (SCALE * RADIUS)**2:
        raise ArithmeticError("Infeasible hindsight matrix")
    p = 1 / (1 + np.exp(-(offset + D @ w)))
    duals = np.rint(p * DUAL).astype(np.uint32)
    ideal, rounding, lower = _certificate(y, base, units, squares, duals)
    return dict(ideal=ideal, rounding=rounding, lower=lower, iterations=ITERATIONS,
                matrix=packed.astype(np.int16).reshape(16, 16), duals=duals)
