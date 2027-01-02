from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import numpy as np

from spectrum import screen
from judge import spectrum


class ScreenTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        rng = np.random.default_rng(835)
        cls.data = rng.bytes(1024)
        cls.train = np.stack([spectrum.counts(rng.integers(2,size=1024)) for _ in range(4)]*18)
        cls.train = cls.train.reshape(9,8,16,162,2)

    def test_subsets(self):
        self.assertEqual(len(set(screen.SUBSETS)),136)
        self.assertEqual([screen.SUBSETS[i] for i in screen.ROUND],[3,15,63,255])
        for m in (0,1,128,33,255):
            ids = [(d,i) for d in range(9) for i in range(8)
                   if (d==3 and m==0) or (d!=3 and m&(1<<i))]
            model = screen.fit_subset(self.train,3,m)
            self.assertEqual(model.dtype,np.uint16)
            total = sum(self.train[pos].astype(np.uint64) for pos in ids)
            np.testing.assert_array_equal(model,spectrum.normalize(total,volume=len(ids)//8))
            np.testing.assert_array_equal(screen.fit_subset(self.train,3,m,True),spectrum.normalize(total))
            self.assertGreater(model.min(),0)
            self.assertTrue(((model>=128)&(model<=32768)).all())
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
                expected = spectrum.counts(screen.bits(self.data[128*i:128*(i+1)]))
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
        f = spectrum.features(y)
        models = screen.all_fits(self.train,5)
        a = screen.trajectories(f,models)
        for i in range(8):
            for j,k in enumerate((None,"movement","population","long")):
                wanted = screen.fit_subset(self.train,5,1<<i,omit=k)
                np.testing.assert_array_equal(screen.panel(models,i)[j],wanted)
        np.testing.assert_array_equal(models[-1],screen.fit_subset(self.train,5,255,omit="movement"))
        with patch.object(screen.controls,"record",return_value=None), \
             patch.object(screen.controls,"forecasts",return_value=np.ones((len(y),172),dtype=np.int32)):
            row = screen.record(y,f,models,None)
            p = None,[[row]],None
            for seed in range(1,17):
                q,info = screen.probe(p,(seed,None),0,0,seed,y,None)
                q = q[:,172:]
                np.testing.assert_array_equal(info["changed"],(q!=q[:,4,None]).sum(axis=0))
                self.assertEqual(screen.sha(q[:,4],"<u2").encode(),a["tags"][(seed-1)%8])
                self.assertEqual(screen.sha(q[:,2],"<u2").encode(),a["tags"][-1])
            with self.assertRaises(ValueError):
                screen.probe(p,(3,None),0,0,1,y,None)
        self.assertEqual(a["member_tags"].shape,(9,16))
        bank = spectrum.members(f,models[136:140])
        growing = np.column_stack([screen.mixture(y,row) for row in bank.transpose(1,0,2)])
        np.testing.assert_array_equal(screen.home.price(y,growing),a["growing"])
        np.testing.assert_array_equal([screen.sha(col,"<u2").encode() for col in growing.T],a["growing_tags"])
