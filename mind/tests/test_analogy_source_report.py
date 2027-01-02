"""Synthetic validation of source choices, charges and weighted effects."""
import unittest

import numpy as np

from analogy import source_report as report


def panel():
    price = np.tile([80.,300.,600.],(9,255,2,1))
    baseline = np.tile([80.,300.,540.],(16,9,2,216,1))
    return price,baseline


class SourceReport(unittest.TestCase):
    def test_whole_fragment_selection_and_ties(self):
        price,base = panel()
        price[:,[3,7],0,2] = 520  # Single donor ties at masks 4 and 8.
        price[:,2,0,2] = 500
        price[:,2,1] = [99.,333.,500.]
        price[:,[1,3],1,2] = 510
        price[:,5,1] = [120.,420.,495.]
        result = report.analyze(price,base)
        np.testing.assert_array_equal(result["masks"],[[4,3,2,6]]*9)
        np.testing.assert_allclose(result["rates"][1,2,1],[99/25,333/100,500/200])
        np.testing.assert_allclose(result["rates"][2,6,1],[120/25,420/100,495/200])
        np.testing.assert_allclose(result["rates"][:,0],result["sizes"][:,0])
        np.testing.assert_allclose(result["rates"][:,3],result["sizes"][:,7])
        np.testing.assert_allclose(result["effects"],[[.5,.2,.3,-.225]]*10)
        self.assertTrue(result["sufficient"])

    def test_exact_threshold_and_all_omissions(self):
        price,base = panel()
        price[:,2,0,2] = 490
        price[:,2,1,2] = 520
        self.assertTrue(report.analyze(price,base)["sufficient"])
        price[0,2,1,2] = np.nextafter(520.,521.)
        self.assertFalse(report.analyze(price,base)["sufficient"])
        price[0,2,1,2] = 525
        price[1,2,1,2] = 500
        result = report.analyze(price,base)
        self.assertGreater(result["effects"][0,1],.10)
        self.assertLess(result["effects"][2,1],.10)
        self.assertFalse(result["sufficient"])
        price[:,2,1,2] = 500
        price[:,-1,1,2] = 519
        self.assertFalse(report.analyze(price,base)["sufficient"])

    def test_paired_free_fallback(self):
        price,base = panel()
        price[0,17,1,2] = 480
        # A cheaper path outside Base must not suppress the gain.
        base[:,:,1,207,2] = 399
        base[:8,0,1,206,2] = 424
        base[8:,0,1,206,2] = 500
        result = report.analyze(price,base)
        paid = 144*(540+5504+51200/65536)
        ref = 128*540+8*424+8*500
        np.testing.assert_allclose(result["fallback"][0],[paid,ref,160,100*160/paid,8])
        np.testing.assert_allclose(result["fallback"][1],[128*paid/144,128*540,0,0,0])
        np.testing.assert_allclose(result["fallback"][2:,2],160)

    def test_source_index_and_balanced_sizes(self):
        price,base = panel()
        for m in range(1,256):
            # The first available donor helps only in sets of eight.
            # The second always increases cost by one bit per byte.
            price[:,m-1,1,2] += 200*bool(m&2)-70*(m==255)
        result = report.analyze(price,base)
        for w in range(9):
            donors = [i for i in range(9) if i!=w]
            row = result["additions"][w]
            self.assertEqual(row[w],0.)
            self.assertAlmostEqual(row[donors[0]],.05)
            self.assertAlmostEqual(row[donors[1]],-.95)
            np.testing.assert_allclose(result["by_size"][w,donors[0]],[0]*6+[.35])
            self.assertAlmostEqual(result["sizes"][w,0,1,2],3+1/8)
            self.assertAlmostEqual(result["sizes"][w,-1,1,2],3.65)

    def test_invalid_inputs_and_rendering(self):
        price,base = panel()
        with self.assertRaisesRegex(ValueError,"shape"):
            report.analyze(price[:,:254],base)
        base[10,3,1,205,1] = 333
        with self.assertRaisesRegex(ValueError,"Local"):
            report.analyze(price,base)
        price,base = panel()
        price[7,10,1,1] = np.nan
        with self.assertRaisesRegex(ValueError,"Invalid prefix"):
            report.analyze(price,base)
        price,base = panel()
        policy = np.full((9,255),b"0"*64,dtype="S64")
        tags = np.full((9,255,2),b"1"*64,dtype="S64")
        text = report.render(dict(cpu_s=5.,elapsed_s=2.),price,policy,tags,base)
        for phrase in ("missed the registered criterion","2,295 fits","Support single",
                       "9,144 paired additions","Weather","sources.npz","sources.json"):
            self.assertIn(phrase,text)
        self.assertTrue(text.endswith("\n"))
