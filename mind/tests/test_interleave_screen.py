import unittest

import numpy as np

from interleave import screen


class InterleavedStudy(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        rng = np.random.default_rng(72)
        cls.loss = rng.uniform(400,800,(9,8,2,25))
        cls.weights = screen.fit((cls.loss,None),3,1)
        cls.y = rng.integers(2,size=307)
        cls.delayed = rng.integers(1,65536,size=len(cls.y))
        cls.record = screen.record(cls.y)

    def test_columns(self):
        q = screen.forecasts(self.record,self.weights,self.delayed)
        self.assertEqual(q.shape,(307,80))
        self.assertEqual(len(screen.LABELS),87)
        np.testing.assert_array_equal(q[:,1::2],(q[:,::2]+self.delayed[:,None]+1)//2)
        np.testing.assert_array_equal(q[:,28:78:2],self.record[5])
        np.testing.assert_array_equal(q[:,8:10],q[:,28:30])
        np.testing.assert_array_equal(q[:,22],self.record[5][:,self.weights[0].argmax()])
        for j in range(2):
            p = np.column_stack((q[:,4+j],q[:,6+j]))
            target = np.where(self.y,p.max(axis=1),p.min(axis=1))
            np.testing.assert_array_equal(q[:,78+j],target)

    def test_disclosure(self):
        y = self.y.copy()
        y[183:] ^= 1
        r = screen.record(y)
        for a,b in zip(self.record[1:],r[1:]):
            np.testing.assert_array_equal(a[:184],b[:184])
        a,b = [screen.forecasts(row,self.weights,self.delayed) for row in (r,self.record)]
        np.testing.assert_array_equal(a[:184,:78],b[:184,:78])
        self.assertTrue(np.any(a[184:,:78]!=b[184:,:78]))

    def test_exclusions(self):
        raw = screen.bank(self.y)
        for b in range(2):
            for r in range(8):
                cols = [j for j in range(96) if (2+j//3)%8!=r]
                self.assertEqual(len(cols),84)
                np.testing.assert_array_equal(self.record[-1][:,b*8+r],
                                              screen.mix.mixture(self.y,raw[b][:,cols]))

    def test_growth_scale_and_exclusion(self):
        x = self.loss.copy()
        original = screen.growth(x,2)
        x[2] *= 2
        np.testing.assert_array_equal(screen.growth(x,2),original)
        x[:,6:] *= .75
        np.testing.assert_array_equal(screen.growth(x,2)[:3],original[:3])
        x[:] = x[:,:1]
        for row in screen.growth(x,2):
            np.testing.assert_allclose(row,screen.growth(x,2)[0],rtol=1e-11,atol=1e-13)

    def test_work(self):
        work = screen.work()
        self.assertEqual(work["channel_forecasts"],2*224*(72*1024+18*1600))
        self.assertEqual(work["external_prices"],288*80*1600)
