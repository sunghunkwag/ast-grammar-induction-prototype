"""Synthetic checks for the independent historical-search diagnostic."""
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import numpy as np

from causes import generalization as g,policies
from judge import causes


class JointSearch(unittest.TestCase):
    def test_grouping(self):
        b = np.random.default_rng(3409).integers(4,size=(32,4),dtype=np.int8)
        vectors,index = g.vectors(b)
        self.assertEqual(len(index),4096)
        self.assertEqual(len(vectors),len(set(index)))
        for mask in [0,1,2,64,256,2752,4095]:
            actual = policies.picks(b,(mask>>np.arange(12))&1)
            np.testing.assert_array_equal(vectors[index[mask]],actual)

    def test_overflow_and_ties(self):
        b = np.zeros((9,8,32,4),dtype=np.int8)
        b[:,:,:,1:] = 3
        units = [np.array([2**63-2,2**63-3],dtype=np.uint64) for _ in range(72)]
        prices = np.full((9,8,32,5),2**63-1,dtype=np.uint64)
        prices[:,:,:,1] = 2**63-2
        prices[4,:,:,:] = 10
        prices[4,:,:,1] = 40
        for j in range(32,40):
            units[j] = np.array([1,1],dtype=np.uint64)
        data = dict(train_bins=b,training=prices,rules=np.zeros((8,9,2,3,12),dtype=np.uint8))
        actual,history = g.fit(data,units)
        np.testing.assert_array_equal(actual[4],np.tile([0,1,1,0],(8,1)))
        self.assertEqual(actual[0,0,1],0)
        self.assertEqual(actual[0,0,2],1)
        self.assertEqual(history.shape,(9,8,3,2))
        # Exact aggregate must exceed uint64. One unit can still change the winner.
        row = g.objectives(b[0,0],prices[0,0],units[0])
        self.assertEqual(row[1,0],(2**63-2)*32)
        self.assertEqual(row[1,1]+1,row[0,1])

    def test_restart_and_signature(self):
        data = bytes(range(12))
        y = np.unpackbits(np.frombuffer(data,dtype=np.uint8))
        q,b,_ = causes.bank(y,training=True)
        prices = policies.prices(y,q)
        args = (0,data,b,prices,None,None,"a")
        with tempfile.TemporaryDirectory() as d, patch.object(g,"ROOT",Path(d)):
            a,first,reused = g.cell(args)
            self.assertFalse(reused)
            x,second,reused = g.cell(args)
            self.assertTrue(reused)
            self.assertEqual(first,second)
            np.testing.assert_array_equal(a["units"],x["units"])
            with self.assertRaisesRegex((ValueError,RuntimeError,AssertionError),"Changed replay"):
                g.cell((*args[:-1],"b"))
