"""Prospective synthetic checks on policies, budgets and resets."""
import unittest
import numpy as np

from setread import screen,verify,direct


class Study(unittest.TestCase):
    def setUp(self):
        self.y = np.random.default_rng(182).integers(2,size=1024)
        self.t = np.random.default_rng(41).integers(-2048,2049,(9,8,2,120),dtype=np.int16)
        self.t[:,:,1,-8:] = 0

    def test_all_subsets_and_leave_one_out(self):
        fitted = screen.all_fits(self.t,3)
        self.assertEqual(fitted.shape,(145,120))
        np.testing.assert_array_equal(fitted,verify.refits({"training":self.t},3))
        self.t[3] = 0
        other = screen.all_fits(self.t,3)
        np.testing.assert_array_equal(np.delete(fitted,135,0),np.delete(other,135,0))
        np.testing.assert_array_equal(other[135],0)
        self.assertFalse(np.array_equal(fitted[135],other[135]))

    def test_historical_costs(self):
        row = screen.train(self.y)
        self.assertEqual(row["learning"].shape,(2,13))
        for k in (0,1):
            p,l = direct.fit(self.y,additive=bool(k))
            np.testing.assert_array_equal(p,row["training"][k])
            np.testing.assert_allclose(l,row["learning"][k],atol=1e-9,rtol=0)
        self.assertTrue((row["historical_correct"]<=1024).all())
        self.assertTrue((row["historical_correct"]>0).all())

    def test_work(self):
        d = screen.work()
        self.assertEqual(d["historical_reverse_width_ticks"],144*12*1024*16)
        self.assertEqual(d["external_prices"],134553600)
        self.assertEqual(d["retention_width_ticks"],20643840)
        self.assertEqual(d["transfer_bytes_per_fit"],240)
        self.assertEqual(d["private_records"],4864)
        self.assertEqual(d["scratch_reverse_width_ticks"],18*13*sum(range(256,1600,256))*16)
        self.assertEqual(len(set(screen.LABELS)),299)
        self.assertEqual(screen.OFFSETS,(18025,18225))
        self.assertEqual(tuple(m for m in screen.MODES if m!="additive"),screen.net.MODES[1:])
