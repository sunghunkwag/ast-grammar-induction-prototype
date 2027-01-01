import unittest

from cycle.score import FULL, NAMES, OFF, RANDOM, REF, stats


class Selection(unittest.TestCase):
    def test_effect_and_temporal_masks(self):
        self.assertEqual((len(REF),len(FULL),len(RANDOM),len(OFF)),(132,386,386,354))
        self.assertEqual(NAMES[131],"past128")
        self.assertEqual(NAMES[385],"cross128")
        self.assertIn(NAMES.index("cross127"),OFF)
        self.assertNotIn(NAMES.index("phase8"),OFF)
        self.assertFalse((set(FULL)-set(REF)) & set(RANDOM))

    def test_complete_path_forward_sign_and_ties(self):
        s=[1000.]*640
        q=s.copy()
        s[NAMES.index("phase8")]=900.
        q[NAMES.index("phase8")]=1100.
        q[NAMES.index("cross7")]=800.
        d=stats([(s,q)])
        self.assertEqual(d["oracle_full_bits"],800.)
        self.assertEqual(d["forward_full_bits"],1100.)
        self.assertEqual(d["oracle_random_bits"],1000.)
        self.assertEqual(d["forward_off_bits"],1000.)
        self.assertEqual(d["forward_multiple8"],1)
        self.assertEqual(d["oracle_multiple8"],0)
        self.assertAlmostEqual(d["oracle_incremental_pct"],20000/(6504+51200/65536))
        self.assertLess(d["forward_incremental_pct"],0)
