from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import numpy as np

from merging import matching as m,pairs


class FreeMatch(unittest.TestCase):
    def test_all_edges_against_explicit_repricing(self):
        y = np.random.default_rng(2682).integers(2,size=417)
        row = m.merging.bank(y)
        block = row["_blocks"][0]
        base = row["codes"][256:,0,3]
        gains,codes,minima = m.edges(block,y[256:],base)
        np.testing.assert_array_equal(minima,np.where(y[256:,None],codes,65536-codes).min(axis=1))
        for i in range(8):
            for j in range(i+1,8):
                path = base.copy()
                for t,k in enumerate(block.contexts):
                    if k in (i,j):
                        visits,ones = (block.history[t,i]+block.history[t,j]).tolist()
                        raw = visits-ones if block.tap[t] else ones
                        path[t] = int(65536*(raw+.5)/(visits+1)+.5)
                prices = m.veto.fees(y[256:],np.column_stack((base,path))).tolist()
                self.assertEqual(gains[i,j],prices[0]-prices[1])
        self.assertTrue(np.any(gains>0))

    def test_arithmetic(self):
        y = np.arange(11)%2
        members = np.full((11,32),31000,dtype=np.int32)
        m.posterior_check(y,members,np.full(11,31001))
        with self.assertRaisesRegex(ValueError,"tolerance"):
            m.posterior_check(y,members,np.full(11,31002))

    def test_replay_restart_and_certificate(self):
        generator = np.random.default_rng(721)
        data = generator.bytes(200)
        y = np.unpackbits(np.frombuffer(data,dtype=np.uint8)).astype(np.int64)
        row = m.merging.bank(y)
        previous = pairs.reconstruct(y,row)["totals"]
        expected = dict(totals=previous,**{k:row[k] for k in ("work","stats","gains")})
        with tempfile.TemporaryDirectory() as name,patch.object(m,"ROOT",Path(name)):
            args = (0,"synthetic",data,expected)
            x,doc,reused = m.cell(args)
            self.assertFalse(reused)
            other,d,reused = m.cell(args)
            self.assertTrue(reused)
            self.assertEqual(doc,d)
            for k,v in x.items():
                np.testing.assert_array_equal(v,other[k])
            with self.assertRaisesRegex(ValueError,"Cell drift"):
                m.cell((0,"changed",data,expected))
        expanded = m.home.stack([x]*9)
        old = np.stack([previous]*9)
        m.validate(expanded,old)
        expanded["blocks"][2,19,0,5] += 1
        with self.assertRaisesRegex(ValueError,"block"):
            m.validate(expanded,old)

    def test_ratios(self):
        a = dict(costs=np.full((16,9,2,77,3),1200.))
        x = dict(costs=np.full((9,2),1204*m._UNIT,dtype=np.uint64),
                 totals=np.full((9,32,3),1201*m._UNIT,dtype=np.uint64),
                 rounding=np.ones(9,dtype=np.int64))
        x["costs"][0,0] = 1198*m._UNIT
        x["totals"][0,3,2] = 1192*m._UNIT
        (fixed,mixed,hi),omit = m.ratios(a,x)
        self.assertTrue(mixed==0<fixed<hi)
        self.assertEqual(omit[0][:2],[0,0])
