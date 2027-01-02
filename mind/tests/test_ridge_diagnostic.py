"""Check posterior arithmetic, word attribution and aggregate evidence on synthetic bits."""
import unittest
import numpy as np

from ridge import analysis,capacity,diagnostic
from test_ridge_verify import blank


class Diagnostic(unittest.TestCase):
    def test_posterior_and_tolerance(self):
        y = np.ones(50,dtype=np.uint8)
        bank = np.full((len(y),16,17),32768)
        uniform = bank[:,:,0].copy()
        uniform[-1,-1] += 1
        self.assertEqual(diagnostic.inner(y,bank,uniform),800)
        uniform[-1,-1] += 1
        with self.assertRaisesRegex(ValueError,"posterior"):
            diagnostic.inner(y,bank,uniform)
        uniform.fill(32768)
        bank[:,:,0] += 10000
        uniform[:] = 32768+round(10000/17)
        with self.assertRaisesRegex(ValueError,"posterior"):
            diagnostic.inner(y,bank,uniform)
        bank[1,0,0] = 511
        with self.assertRaisesRegex(ValueError,"range"):
            diagnostic.inner(y,bank,uniform)

    def test_coverage_and_crossing(self):
        y = np.zeros(1600,dtype=np.uint8)
        y[199] = 1  # The whole word ending at 204 goes in the later window.
        q = np.full((1600,13),32768)
        n,p,t = diagnostic.attribution(y,17,q)
        np.testing.assert_array_equal(n,[[1,10],[1,82]])
        np.testing.assert_array_equal(p[...,0],n*17)
        np.testing.assert_array_equal(t,np.full(13,2))
        q[0,0] = 0
        with self.assertRaises(ValueError):
            diagnostic.attribution(y,17,q)

    def test_omissions_and_ties(self):
        x = np.ones((9,8,3,13))
        x[:,:,:,1:3] = 0
        self.assertTrue(all(r[-1] for r in analysis.checks([x]*3)))
        x[1:,:,0,6] = 0
        self.assertFalse(all(r[-1] for r in analysis.checks([x]*3)))

    def test_public_reconciliation(self):
        a = blank()
        grid,free = capacity.measure(np.zeros(1600),np.full((1600,16,17),32768))
        x = dict(support=np.full((9,8,16),1600.),widths=np.full((9,8),2),
                 counts=np.zeros((9,8,2,2),dtype=np.int64),prices=np.zeros((9,8,2,2,13)),
                 width_price=np.full((9,8,13),1600.),tail=np.zeros((9,8,13)),
                 grid=np.stack([grid]*9),free=np.stack([free]*9),drift=np.zeros((9,2)),
                 checked=np.tile([14400,12800,51200,3200],(9,1)))
        x["counts"][:] = [[1,99],[0,700]]
        x["prices"][:] = x["counts"][...,None]*2.
        diagnostic.validate(x,a)
        docs = analysis.reports(dict(cpu_s=2.,elapsed_s=1.),a,x)
        self.assertIn("missed",docs["EVENTS.md"])
        self.assertIn("below 2%",docs["CAPACITY.md"])
        for name,key,delta in (("prices",(1,2,0,0,1),1.),("checked",(1,3),1),
                               ("grid",(1,0,1,0),capacity.S),("drift",(1,1),1.e-8),
                               ("tail",(1,2,1),1.)):
            x[name][key] += delta
            with self.assertRaises(ValueError):
                diagnostic.validate(x,a)
            x[name][key] -= delta
