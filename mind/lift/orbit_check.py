"""Independent integer orbit sizes via stabilizers on occupied prefix levels."""
from collections import Counter, defaultdict
from math import factorial, prod
from operator import index

import numpy as np


def counts(z, k):
    """Count the five symmetry classes in the order fixed in SYMMETRY.md.

    Empty subtrees contribute identical internal factors to the group and
    stabilizer. Retain only permutations at occupied parents, including the
    stabilizer factors for their empty child slots.
    """
    k = index(k)
    z = np.asarray(z)
    if (k < 1 or z.ndim != 2 or not 1 <= z.shape[1] <= 4 or z.dtype.kind not in 'iu'
            or (z < 0).any() or (z >= k).any()):
        raise ValueError("Invalid alphabet or coordinate matrix")
    n, d = z.shape
    # Encode a prefix as a base-k number. Removing the final coordinate
    # is integer division, including for prefixes with leading zeroes.
    rows = z.tolist()
    level = Counter(sum(v * k**j for j, v in enumerate(reversed(row))) for row in rows)
    capacities = Counter(level.values())
    order = factorial(n) // prod(factorial(size)**m for size, m in capacities.items())
    raw = prod(range(k**d-len(level)+1, k**d+1))
    raw_both = raw * order // prod(map(factorial, capacities.values()))

    # Start with one color per leaf count. At each step assign a new color
    # to each multiset of child colors. This gives the automorphism classes
    # needed when order is hidden. With order visible, distinct occupied
    # children carry disjoint nonempty index sets and cannot be exchanged.
    parents = 0
    empty_factors = Counter()
    equal_factors = Counter()
    for _ in range(d):
        siblings = defaultdict(list)
        for key, color in level.items():
            siblings[key // k].append(color)
        parents += len(siblings)
        palette = {}
        level = {}
        for key, colors in siblings.items():
            empty_factors[k-len(colors)] += 1
            multiplicities = Counter(colors)
            equal_factors.update(multiplicities.values())
            label = tuple(sorted(multiplicities.items()))
            level[key] = palette.setdefault(label, len(palette))

    group = factorial(k)**parents
    fixed = prod(factorial(size)**m for size, m in empty_factors.items())
    exchangeable = prod(factorial(size)**m for size, m in equal_factors.items())
    tree = group // fixed
    tree_both = tree * order // exchangeable
    return raw, order, raw_both, tree, tree_both
