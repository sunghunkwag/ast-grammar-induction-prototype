"""No private observations are needed to test the cap and omission arithmetic."""
import unittest
import numpy as np

from ridge import capacity,switches
from test_ridge_verify import blank


class SwitchEvidence(unittest.TestCase):
    def test_uniform_and_corruption(self):
        grid,free = capacity.measure(np.zeros(1600),np.full((1600,16,17),32768))
        x = dict(grid=np.stack([grid]*9),free=np.stack([free]*9))
        a = blank()
        curves = np.full((9,sum(switches.LENGTHS)),1600*capacity.S,dtype=np.int64)
        bound,coded,rows = switches.evaluate(curves,a,x)
        self.assertTrue(np.all(bound==1600*capacity.S))
        self.assertTrue(np.all(coded>bound[:,-1]))
        self.assertTrue(all(r["k"] is None and r["coded"]==0 for r in rows))
        self.assertIn("unrestricted",switches.render(dict(cpu_s=1.,elapsed_s=1.),(bound,coded,rows)))
        curves[0,100] -= 10
        with self.assertRaisesRegex(ValueError,"price drift"):
            switches.envelopes(curves,x)

    def test_cap_and_omission(self):
        a = blank()
        cap = np.full((9,1599),1600*capacity.S,dtype=np.int64)
        cap[0,41:] = 20*capacity.S
        cap[1:,86:] = 1300*capacity.S
        rows = switches.prices(a,cap,cap[:,0])
        self.assertEqual(rows[0]["k"],41)
        self.assertEqual(rows[1]["k"],86)
        self.assertEqual(rows[-1]["k"],41)
        for r in rows:
            self.assertLess(r["below"],2)
            self.assertGreaterEqual(r["above"],2)
            self.assertEqual(r["coded"],r["curve"][0])
        rows = switches.prices(a,cap[:,[1598]*1599],cap[:,-1])
        self.assertTrue(all(r["k"]==0 and r["below"] is None for r in rows))
