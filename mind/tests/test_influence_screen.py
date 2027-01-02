from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import numpy as np

from influence import screen
from judge import influence


class ScreenTests(unittest.TestCase):
    def test_fits_use_disjoint_data_and_locked_sums(self):
        rng = np.random.default_rng(976)
        g = rng.normal(size=(9,8,256))
        h = np.broadcast_to(np.eye(256),(9,8,256,256))
        train = dict(g=g,H=h)
        self.assertEqual(len(set(screen.SUBSETS)),136)
        self.assertEqual([screen.SUBSETS[i] for i in screen.ROUND],[3,15,63,255])
        for m in (0,1,128,33,255):
            ids = [(d,i) for d in range(9) for i in range(8)
                   if (d==3 and m==0) or (d!=3 and m&(1<<i))]
            target = sum((g[pos] for pos in ids),np.zeros(256))
            with patch.object(influence,"fit") as fit:
                screen.fit_subset(train,3,m)
            x,H,n = fit.call_args.args
            np.testing.assert_array_equal(x,target)
            np.testing.assert_array_equal(H,len(ids)*np.eye(256))
            self.assertEqual(n,1024*len(ids))
        original = screen.fit_subset(train,3,8)
        g[3] *= -9
        g[:,:3] += 7
        g[:,4:] *= -1
        np.testing.assert_array_equal(screen.fit_subset(train,3,8),original)

    def test_seed_pairing_and_historical_local(self):
        a = np.arange(9*136).reshape(9,136)
        prepared = (dict(matrices=a),None,None)
        with patch.object(screen.controls,"fit",return_value="prior"):
            for s in range(1,17):
                self.assertEqual(screen.fit(prepared,4,s),(a[4,(s-1)%8],a[4,-1],s,"prior"))

    def test_history_and_corrupted_checkpoint(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(screen,"ROOT",Path(tmp)):
            data = np.random.default_rng(723).bytes(1024)
            train = screen.training(0,"test",data)
            copy = screen.training(0,"test")
            for name in train:
                np.testing.assert_array_equal(train[name],copy[name])
            self.assertEqual(screen.training_tags(screen.home.stack([train])).shape,(1,8))
            with self.assertRaises(ValueError):
                screen.training(0,"changed")
            path = Path(tmp)/"train-00.npz"
            with np.load(path,allow_pickle=False) as f:
                info = f["info"]
            train["g"][0,0] += 1
            np.savez(path,**train,info=info)
            with self.assertRaises(ValueError):
                screen.training(0,"test")

    def test_probe_is_prefix_invariant(self):
        rng = np.random.default_rng(77583)
        y = rng.integers(2,size=120)
        matrices = rng.integers(-200,201,size=(2,16,16),dtype=np.int16)
        rules = (*matrices,7,None)
        def prices(y):
            with patch.object(screen.controls,"record",return_value=None), \
                 patch.object(screen.controls,"forecasts",return_value=np.ones((len(y),118),dtype=np.int32)):
                p = (None,[[screen.record(y)]],None)
                return screen.probe(p,rules,0,0,7,y,None)
        q,info = prices(y)
        y[92:] ^= 1
        changed,_ = prices(y)
        np.testing.assert_array_equal(q[:93],changed[:93])
        np.testing.assert_array_equal(q[:,118],q[:,128])
        np.testing.assert_array_equal(info["changed"],(q[:,118:]!=q[:,122,None]).sum(axis=0))
