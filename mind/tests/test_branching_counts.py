"""Streaming checks of all small lag states and asymmetric tree pricing."""
from fractions import Fraction
from math import floor, log2
import unittest

import numpy as np

from branching.trees import layout
from judge.branching import costs, forecast


def _round(ones,seen):
    return floor(Fraction(65536*(2*ones+1),2*(seen+1))+Fraction(1,2))


def _loss(q,y):
    value = (16-log2(q if y else 65536-q))*(1<<49)
    assert value.is_integer()
    return int(value)


def _stop(y,graph):
    result = []
    for subset in graph.subsets:
        states = [[0,0,0] for _ in range(1<<len(subset))]
        past = [0]*16
        for bit in y.tolist():
            key = sum(past[-lag]*(1<<i) for i,lag in enumerate(subset))
            ones,n,loss = states[key]
            q = _round(ones,n)
            states[key] = [ones+bit,n+1,loss+_loss(q,bit)]
            past.append(bit)
        result.extend(s[2] for s in states)
    return result


class BranchCounts(unittest.TestCase):
    def test_stop_all_assignments(self):
        rng = np.random.default_rng(7225)
        for graph in (layout(0,0),layout(5,4),layout(16,2)):
            for y in (np.zeros(17,dtype=int),rng.integers(2,size=87,dtype=np.uint8)):
                table = costs(y,graph)
                self.assertEqual(table.dtype,np.uint64)
                self.assertEqual(table.shape,(graph.size,))
                self.assertEqual(table.tolist(),_stop(y,graph))

    def test_program_prices_and_full_depth(self):
        rng = np.random.default_rng(7425)
        graph = layout()
        for y in (np.ones(1024,dtype=int),rng.integers(2,size=1600)):
            table = costs(y,graph)
            for tree,expected in graph.solve(table).values():
                q,leaf = forecast(y,tree)
                self.assertEqual(q.dtype,np.int64)
                self.assertEqual(leaf.dtype,np.int64)
                self.assertEqual(sum(_loss(a,b) for a,b in zip(q.tolist(),y.tolist())),
                                 expected)
            # A depth-four fixed tree uses both history bytes.
            subset = (2,8,9,16)
            tree = ()
            for lag in reversed(subset):
                tree = (lag,tree,tree)
            q,leaf = forecast(y,tree)
            totals = [0]*16
            for a,b,j in zip(q.tolist(),y.tolist(),leaf.tolist(),strict=True):
                # Traversal asks the lowest lag first. Assignment packs it last.
                totals[int(f"{j:04b}"[::-1],2)] += _loss(a,b)
            k = graph.starts[graph.subsets.index(subset)]
            self.assertEqual(table[k:k+16].tolist(),totals)

    def test_asymmetric_and_empty_leaves(self):
        tree = (1,(16,(),()),(2,(),(16,(),())))
        y = np.array([1,1,0,1,0,0,1,1])
        q,leaf = forecast(y,tree)
        np.testing.assert_array_equal(leaf,[0,2,3,0,2,0,0,2])
        counts = [[0,0] for _ in range(5)]
        for a,b,j in zip(q.tolist(),y.tolist(),leaf.tolist(),strict=True):
            self.assertEqual(a,_round(*counts[j]))
            counts[j][0] += b
            counts[j][1] += 1

    def test_changed_suffix(self):
        y = np.random.default_rng(156).integers(2,size=1600)
        tree = (3,(1,(),(16,(),())),(9,(1,(),()),()))
        q,leaf = forecast(y,tree)
        for cut in (0,1,8,16,17,512,1599):
            changed = y.copy()
            changed[cut:] ^= 1
            other,branches = forecast(changed,tree)
            np.testing.assert_array_equal(q[:cut+1],other[:cut+1])
            np.testing.assert_array_equal(leaf[:cut+1],branches[:cut+1])

    def test_invalid(self):
        for tree in ((1,(),(1,(),())),(0,(),()),(17,(),()),(1,()),(1,None,()),
                     (1,(),(2,(),(3,(),(4,(),(5,(),())))))):
            with self.assertRaises(ValueError):
                forecast([0],tree)
        for y in ([],np.zeros(1601),[np.nan],[1,2],np.zeros((2,1))):
            with self.assertRaises(ValueError):
                forecast(y,())
            with self.assertRaises(ValueError):
                costs(y,layout(1,1))
