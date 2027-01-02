"""Exact external bounds on sharing and validation for the same private bank."""
from math import prod

import numpy as np

from edits import capacity
from judge.cycle import LOSS

_BLOCK = 128
_NODES = 585
_PRICE = np.zeros(65536, dtype=np.int64)
_PRICE[1:] = np.floor((1 << 20)*LOSS[1:]+.5)


def _forward(rows, fees):
    """Best prefix product ending at each node, with and without validation."""
    valid = free = [rows[0][0]]+[0]*(_NODES-1)
    any_node = max(rows[0])
    for t in range(1, len(rows)):
        row = rows[t]
        cost = fees[t-1]
        v = [row[0]*valid[0]]
        f = [row[0]*free[0]]
        for node in range(1, _NODES):
            parent = (node-1)//8
            # To enter block t with a new child, that child had to have
            # been proposed by the end of block t-2, then win block t-1.
            prior = valid[node]
            if t >= 2 and cost[node] < cost[parent]:
                prior = max(prior, valid[parent])
            v.append(row[node]*prior)
            f.append(row[node]*max(free[node], free[parent]))
        valid, free = v, f
        any_node *= max(row)
    return max(valid), max(free), any_node


def _backward(rows, fees):
    """Solve the two extension problems by independent suffix recursion."""
    result = []
    for require_win in (True, False):
        suffix = rows[-1]
        for t in range(len(rows)-2, -1, -1):
            # Before block t there have been at most t changes, one fewer
            # under delayed validation. Ignore nodes deeper than that.
            depth = min(3, max(0, t-int(require_win)))
            limit = (1, 9, 73, 585)[depth]
            new = []
            for p in range(limit):
                best = suffix[p]
                if p < 73 and (t > 0 or not require_win):
                    for child in range(8*p+1, 8*p+9):
                        if not require_win or fees[t][p]-fees[t][child] > 0:
                            best = max(best, suffix[child])
                new.append(rows[t][p]*best)
            suffix = new
        result.append(suffix[0])
    # Arbitrary programs may be chosen even in the opening block.
    result.append(prod(max(row) for row in reversed(rows)))
    return tuple(result)


def _solve(rows, fees):
    optimum = _forward(rows, fees)
    if optimum != _backward(rows, fees):
        raise ArithmeticError("Position recursions disagree")
    if not 0 < optimum[0] <= optimum[1] <= optimum[2]:
        raise ArithmeticError("Inconsistent extension relaxation")
    return optimum


def _width(bits, codes, width):
    """Maximize each position separately and compare with a shared schedule."""
    q = codes.astype(np.int32)
    observed = np.where(bits[:, None], q, 65536-q)
    starts = range(0, len(bits), _BLOCK)
    products = [[] for _ in starts]
    prices = np.zeros((len(starts), _NODES), dtype=np.int64)
    independent = [1, 1, 1]
    for j in range(width):
        rows, fees = [], []
        for b, start in enumerate(starts):
            # Use positions on the absolute fragment clock. Never rephase
            # at a boundary even when width does not divide the block size.
            first = start + (j-start) % width
            group = observed[first:start+_BLOCK:width]
            terms = [prod(codes_.tolist()) for codes_ in group.T]
            cost = _PRICE[group].sum(axis=0)
            rows.append(terms)
            fees.append(cost.tolist())
            products[b].append(terms)
            prices[b] += cost
        for k, value in enumerate(_solve(rows, fees)):
            independent[k] *= value
    # Combining by multiplication and addition first forces all positions
    # to follow the same program before maximizing the likelihood.
    joint = [[prod(values) for values in zip(*block, strict=True)] for block in products]
    shared = _solve(joint, prices.tolist())
    if shared[1] > independent[1] or shared[2] > independent[2]:
        raise ArithmeticError("An independent position cannot lose free choices")
    # A positive shared validation gain may include a negative local one.
    return (*shared, *independent)


def measure(y, q):
    """Cost floors in bits, shared then private, validated/free/free block each."""
    y, q = np.asarray(y), np.asarray(q)
    if (y.shape != (1600,) or y.dtype.kind not in "biuf"
            or not ((y == 0) | (y == 1)).all()):
        raise ValueError("Expected a binary query of 1600 bits")
    if (q.shape != (1600, 16, _NODES) or q.dtype != np.uint16
            or q.min() < 512 or q.max() > 65024):
        raise ValueError("Expected bounded 16-bit width banks")
    paths = [_width(y, q[:, i], i+2) for i in range(16)]
    return np.array([capacity._floor(sum(v)) for v in zip(*paths, strict=True)], dtype=np.float64)
