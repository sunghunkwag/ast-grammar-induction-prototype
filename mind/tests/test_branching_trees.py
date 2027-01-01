"""Exhaustive synthetic checks of state indexing, optimization and integer ties."""
from itertools import combinations, product
import unittest

import numpy as np

from branching.trees import fixed_program, layout


def exhaustive(lags, depth, values):
    # Independent state representation. Bit zero is the first (smallest) lag.
    stop = {}
    i = 0
    fixed = []
    questions = tuple(range(1,lags+1))
    for k in range(depth+1):
        for s in combinations(questions, k):
            total = 0
            for rev in product((0,1), repeat=k):
                key = frozenset(zip(s, reversed(rev)))
                stop[key] = int(values[i])
                total += int(values[i])
                i += 1
            fixed.append((fixed_program(s), total))

    def split(key, lag):
        return key | {(lag,0)}, key | {(lag,1)}

    def choices(key):
        used = {lag for lag, _ in key}
        return [lag for lag in questions if lag not in used and len(key)<depth]

    def enumerate_all(key):
        yield (), stop[key]
        for lag in choices(key):
            left,right = split(key,lag)
            for a,x in enumerate_all(left):
                for b,y in enumerate_all(right):
                    yield (lag,a,b), x+y

    def greedy(key):
        options = [(None, stop[key])]
        for lag in choices(key):
            left,right = split(key,lag)
            options.append((lag, stop[left]+stop[right]))
        lag,value = min(options,key=lambda v:v[1])
        if lag is None:
            return (), value
        a,b = map(greedy, split(key,lag))
        return (lag,a[0],b[0]), a[1]+b[1]

    return dict(fixed=min(fixed,key=lambda v:v[1]),greedy=greedy(frozenset()),
                exact=min(enumerate_all(frozenset()),key=lambda v:v[1]))


class Trees(unittest.TestCase):
    def test_default_graph(self):
        graph = layout()
        self.assertIs(layout(), graph)
        self.assertEqual((len(graph.subsets),graph.size),(2517,34113))
        self.assertEqual(len(graph._splits),4993)
        self.assertEqual(sum(map(len,graph._splits)),65456)
        s = graph.subsets.index((1,3,4))
        insertion = graph.subsets.index((1,2,3,4))
        self.assertIn((2,graph.starts[insertion]+9,graph.starts[insertion]+11),
                      graph._splits[graph.starts[s]+5])
        self.assertEqual(fixed_program((2,4)), (2,(4,(),()),(4,(),())))

    def test_every_small_tree(self):
        rng = np.random.default_rng(317)
        for lags,depth in ((1,0),(2,1),(3,2),(3,3),(4,3)):
            graph = layout(lags,depth)
            for _ in range(4):
                x = rng.integers(0,10,size=graph.size,dtype=np.uint64)
                self.assertEqual(graph.solve(x),exhaustive(lags,depth,x))

    def test_lookahead_and_asymmetric_questions(self):
        graph = layout(3,2)
        values = np.full(graph.size,60,dtype=np.uint64)
        values[0] = 100
        for s,positions in (((1,2),(0,2)),((1,3),(1,3))):
            values[graph.starts[graph.subsets.index(s)] + np.array(positions)] = 1
        answer = graph.solve(values)
        self.assertEqual(answer["greedy"], ((),100))
        self.assertEqual(answer["fixed"], ((),100))
        self.assertEqual(answer["exact"], ((1,(2,(),()),(3,(),())),4))

    def test_stop_and_smallest_split_ties(self):
        graph = layout(2,2)
        values = np.array([4]+[2]*4+[1]*4,dtype=np.uint64)
        for item in graph.solve(values).values():
            self.assertEqual(item,((),4))
        values[0] += 1
        for item in graph.solve(values).values():
            self.assertEqual(item, ((1,(),()),4))

    def test_no_wrapping_beyond_64_bits(self):
        graph = layout(2,1)
        big = (1<<64)-1
        # The sum of the first two children exceeds uint64.
        v = np.array([big, big, 3, big-3, 2], dtype=np.uint64)
        for arr in (v,v.astype(object)*64):
            for _,(program,cost) in graph.solve(arr).items():
                self.assertEqual(program,(2,(),()))
                self.assertEqual(cost,int(arr[3])+int(arr[4]))
                self.assertIs(type(cost),int)
        # Preserve a single unit of advantage even in aggregate histories.
        v = [64*big,64*big,3,64*big-3,2]
        self.assertEqual(graph.solve(v)["exact"],((2,(),()),64*big-1))

    def test_invalid_records(self):
        for costs in ([1.2,1,2],[0,0,-1], [3,4], np.ones((1,3),dtype=np.uint64)):
            with self.assertRaises(ValueError):
                layout(1,1).solve(costs)
