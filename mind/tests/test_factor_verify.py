"""Independent gates, hindsight envelopes and fallback controls."""
import unittest
from unittest.mock import patch
import numpy as np

from horizon import score as earlier
from factor import capacity,score,screen,verify


class Verification(unittest.TestCase):
    def test_indices(self):
        self.assertEqual(score.LABELS[:338],earlier.LABELS)
        self.assertEqual(len(set(score.LABELS)),351)
        self.assertEqual(score.LABELS[345],"factor")
        self.assertEqual(screen.work()["historical_graph_searches"],9*163*7)
        self.assertEqual(screen.work()["replay_prefix_refits_before_another_tick"],18*sum(1599//(32*w) for w in range(2,9)))

    def test_exact(self):
        q = np.full((16,9,351),6400-score.CHARGE)
        q[:,:,345] -= 128
        q[:,:,346:] = 1
        self.assertTrue(score.charges(q)["causal_threshold"])
        q[0,0,345] = np.nextafter(q[0,0,345],np.inf)
        self.assertFalse(score.charges(q)["causal_threshold"])
        q[:,:,344] = 2
        self.assertEqual(score.charges(q)["opportunity_pct"],0)
        q[1,4,0] = np.nan
        with self.assertRaises(ValueError):
            score.charges(q)

    def test_menu(self):
        old = np.tile([130.,510.,1000.],(16,9,2,338,1))
        hashes = np.full(old.shape[:-1],b"a"*64,dtype="S64")
        new = old[:,:,:,:20].copy()
        tags = hashes[:,:,:,:20].copy()
        new[:,2,0,14,2] -= 9
        new[:,3,1,14,2] -= 200
        new[:,1,0,15,2] -= 100
        tags[:,3,1,14] = b"b"*64
        with patch.object(score.earlier,"expand",return_value=(old,hashes)),patch("numpy.load") as src:
            src.return_value.__enter__.return_value=dict(costs=old,hashes=hashes)
            doc = score.summarize(new,tags)
            c,h = score.expand(new,tags)
            self.assertEqual(doc["decision"],"omit")
            self.assertEqual(doc["pooled"]["gain_bits"],3200.)
            self.assertEqual(doc["duplicate_query"],350*144-16)
            self.assertEqual(doc["selections"][0][2],[0,345,0,6,345,6])
            self.assertEqual(doc["selections"][0][1],[0,0,346,6,6,346])
            verify.decision(doc,c)
            doc["selections"][0][3][1] = 345
            with self.assertRaises(ValueError):
                verify.decision(doc,c)
            tags[0,0,0,1] = b"x"*64
            with self.assertRaises(ValueError):
                score.expand(new,tags)

    def test_extreme_prices(self):
        y = np.random.default_rng(341).integers(0,2,128,dtype=np.uint8)
        q = np.random.default_rng(162).integers(1,65536,(128,135),dtype=np.int32)
        q[:,0] = np.where(y,1,65535)
        q[:16] = q[:16,:1]
        q[-8:,1] = np.where(y[-8:],65535,1)
        a = capacity.measure(y,q)
        self.assertTrue(a[2]<a[1]<a[0])
        np.testing.assert_array_equal(a,verify.envelopes(y,q))
        q[0,0] = 0
        with self.assertRaises(ValueError):
            capacity.measure(y,q)

    def test_full_criterion_only(self):
        q = np.full((16,9,338),6400-float(capacity.CHARGE))
        b = np.full((9,4),q[0,0,0]-128)
        self.assertFalse(capacity.analyze(b,q)["below"])
        b[0,0] = np.nextafter(b[0,0],np.inf)
        self.assertTrue(capacity.analyze(b,q)["below"])
        self.assertFalse(capacity.analyze(b,q)["all_omissions_below"])
        self.assertIn("16 bits",capacity.render(b,q))

    def test_blend(self):
        rng = np.random.default_rng(59)
        y = rng.integers(0,2,192)
        q = rng.integers(1,65536,(192,5))
        paths = np.column_stack((y,q,screen.blend(y,q)))
        verify.check_blend(y,paths)
        paths[42,-1] += 2
        with self.assertRaises(ValueError):
            verify.check_blend(y,paths)
