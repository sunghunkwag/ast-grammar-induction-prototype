from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import numpy as np

from displacement import screen
from judge import displacement


class ScreenTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        rng = np.random.default_rng(835)
        cls.data = rng.bytes(1024)
        cls.train = np.stack([displacement.counts(rng.integers(2,size=1024)) for _ in range(72)])
        cls.train = cls.train.reshape(9,8,32,5,34)

    def test_subsets(self):
        self.assertEqual(len(set(screen.SUBSETS)),136)
        self.assertEqual([screen.SUBSETS[i] for i in screen.ROUND],[3,15,63,255])
        for m in (0,1,128,33,255):
            ids = [(d,i) for d in range(9) for i in range(8)
                   if (d==3 and m==0) or (d!=3 and m&(1<<i))]
            model = screen.fit_subset(self.train,3,m)
            self.assertEqual(model.dtype,np.uint16)
            np.testing.assert_array_equal(model,sum(self.train[pos].astype(np.int64) for pos in ids))
        train = self.train.copy()
        train[3] = 0
        train[:,:3] = 0
        train[:,4:] = 0
        np.testing.assert_array_equal(screen.fit_subset(self.train,3,8),screen.fit_subset(train,3,8))
        with self.assertRaises(ValueError):
            screen.fit_subset(train,3,0)

    def test_checkpoint_scope_and_corruption(self):
        with tempfile.TemporaryDirectory() as tmp,patch.object(screen,"ROOT",Path(tmp)):
            train = screen.training(0,"test",self.data)
            copy = screen.training(0,"test")
            np.testing.assert_array_equal(train["counts"],copy["counts"])
            for i,row in enumerate(copy["counts"]):
                expected = displacement.counts(screen.bits(self.data[128*i:128*(i+1)]))
                np.testing.assert_array_equal(row,expected)
            with self.assertRaises(ValueError):
                screen.training(0,"other")
            path = Path(tmp)/"train-00.npz"
            with np.load(path,allow_pickle=False) as f:
                info = f["info"]
            train["counts"][0,0,0,0] += 1
            np.savez(path,**train,info=info)
            with self.assertRaises(ValueError):
                screen.training(0,"test")

    def test_recipient_pairing_and_history(self):
        y = screen.bits(self.data[:21])
        f = displacement.features(y)
        models = np.stack([screen.fit_subset(self.train,5,m) for m in screen.SUBSETS])
        a = screen.trajectories(f,models)
        with patch.object(screen.controls,"record",return_value=None), \
             patch.object(screen.controls,"forecasts",return_value=np.ones((len(y),130),dtype=np.int32)):
            row = screen.record(y,f,models)
            p = None,[[row]],None
            for seed in range(1,17):
                q,info = screen.probe(p,(seed,None),0,0,seed,y,None)
                q = q[:,130:]
                np.testing.assert_array_equal(info["changed"],(q!=q[:,4,None]).sum(axis=0))
                self.assertEqual(screen.sha(q[:,4],"<u2").encode(),a["tags"][(seed-1)%8])
                self.assertEqual(screen.sha(q[:,2],"<u2").encode(),a["tags"][-1])
            with self.assertRaises(ValueError):
                screen.probe(p,(3,None),0,0,1,y,None)
        self.assertEqual(a["member_tags"].shape,(9,32))
        marginal = displacement.marginal(models[-2])
        path = displacement.paths(f,marginal[None])
        np.testing.assert_array_equal(screen.home.price(y,path)[0],a["unconditional"])
        self.assertEqual(screen.sha(path,"<u2").encode(),a["unconditional_tags"])
