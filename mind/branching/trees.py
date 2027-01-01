"""External search over fixed lag sets and conditional lag questions."""
from functools import lru_cache
from itertools import combinations
from operator import index

import numpy as np


def fixed_program(subset):
    """Ask the given sequence on every path. Empty tuples are leaves."""
    program = ()
    for lag in reversed(tuple(subset)):
        program = (index(lag), program, program)
    return program


class _Layout:
    def __init__(self, lags, depth):
        questions = tuple(range(1, lags+1))
        self.subsets = tuple(s for k in range(depth+1) for s in combinations(questions, k))
        offset = {}
        size = 0
        for s in self.subsets:
            offset[s] = size
            size += 1 << len(s)
        self.size = size
        self.starts = np.array(list(offset.values()), dtype=np.int64)
        self.starts.flags.writeable = False
        self._offsets = tuple(offset.values()) + (size,)

        # Inserting a previously unasked lag inserts one bit into the assignment.
        # The least significant bit always belongs to the smallest lag.
        splits = []
        for s in self.subsets:
            if len(s) == depth:
                break
            choices = [[] for _ in range(1 << len(s))]
            for lag in questions:
                if lag in s:
                    continue
                child = tuple(sorted((*s, lag)))
                bit = 1 << child.index(lag)
                for assignment, candidates in enumerate(choices):
                    low = assignment % bit
                    zero = offset[child] + low + 2*(assignment-low)
                    candidates.append((lag, zero, zero+bit))
            splits.extend(tuple(candidates) for candidates in choices)
        self._splits = tuple(splits)

    def solve(self, costs):
        """Return (nested program, integer cost) for each search strategy.

        Pool in Python integer precision before calling this method. A uint64
        array suffices for a single fragment, but can wrap for large pools.
        """
        if not isinstance(costs, np.ndarray):
            costs = np.asarray(costs, dtype=object)
        if costs.shape != (self.size,) or costs.dtype.kind not in "iuO":
            raise ValueError("Expected a flat vector of integer stop costs")
        try:
            stop = [index(x) for x in costs.tolist()]
        except TypeError as exc:
            raise ValueError("Expected integer stop costs") from exc
        if min(stop) < 0:
            raise ValueError("Negative stop cost")

        # Python integers preserve even one unit of difference for long histories.
        fixed = ()
        minimum = stop[0]
        for i, subset in enumerate(self.subsets):
            cost = sum(stop[self._offsets[i]:self._offsets[i+1]])
            if cost < minimum:
                fixed, minimum = subset, cost

        best = stop.copy()
        exact = [None] * len(self._splits)
        greedy = [None] * len(self._splits)
        for state in reversed(range(len(self._splits))):
            immediate = stop[state]
            for split in self._splits[state]:
                _, left, right = split
                # Ascending lags and strict improvements give stop-first ties.
                value = best[left] + best[right]
                if value < best[state]:
                    best[state], exact[state] = value, split
                value = stop[left] + stop[right]
                if value < immediate:
                    immediate, greedy[state] = value, split

        def recover(decisions, state=0):
            if state >= len(decisions) or decisions[state] is None:
                return (), stop[state]
            lag, left, right = decisions[state]
            zero, a = recover(decisions, left)
            one, b = recover(decisions, right)
            return (lag, zero, one), a+b

        solution = recover(exact)
        if solution[1] != best[0]:
            raise ValueError("Inconsistent optimal tree")
        return {"fixed": (fixed_program(fixed), minimum),
                "greedy": recover(greedy), "exact": solution}


@lru_cache(maxsize=8)
def layout(lags=16, depth=4):
    """Cache the state graph only. Each call to solve starts without decisions."""
    lags, depth = index(lags), index(depth)
    if not 0 <= depth <= min(4, lags) or lags > 16:
        raise ValueError("Expected up to sixteen lags and four questions")
    return _Layout(lags, depth)
