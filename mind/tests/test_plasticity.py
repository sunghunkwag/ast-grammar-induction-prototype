from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
import numpy as np

from innovation.screen import arrays_digest
from judge.plasticity import LABELS
from plasticity.score import MENUS,stats,summarize
from plasticity.screen import STEPS,read_seed,write_seed


class Gate(unittest.TestCase):
    def test_controls(self):
        self.assertEqual((len(LABELS),len(set(LABELS))),(175,175))
        self.assertEqual(set(MENUS["base"]),set(MENUS["full"])&set(MENUS["null"]))
        for name,indices in MENUS.items():
            if name.startswith("fresh_"):
                self.assertTrue(all("fresh" in LABELS[i] or "neutral" in LABELS[i] for i in indices))
            if name.startswith("neutral_"):
                self.assertTrue(all("neutral" in LABELS[i] for i in indices))

    def test_ablations_use_original_support_choice(self):
        c=np.tile([100.,400.,850.],(1,2,175,1))
        c[0,0,57:59,-1]=700.
        c[0,1,58,-1]=600.
        c[0,1,129,-1]=900.
        c[0,1,153,-1]=950.
        v=stats(c,np.zeros((1,2,175)))
        self.assertEqual([v[k+"_bpb200"] for k in ("foreign","freeze","reset")],[4.25,4.5,4.75])
        self.assertEqual(v["oracle_bits"],600.)
        self.assertEqual(v["full_foreign_selected"],1)

    def test_unrounded(self):
        c=np.tile([100.,400.,6400.-5504.-51200/65536],(16,9,2,175,1))
        hashes=np.zeros(c.shape[:-1],dtype="S64")
        scales=np.zeros((16,9,3),dtype="S64")
        for delta,decision in ((128.,"implement"),(127.999999,"omit")):
            c[:,:,1,55,2]=c[:,:,1,0,2]-delta
            result=summarize(c,hashes,scales)
            self.assertEqual(result["decision"],decision)
            self.assertEqual(result["pooled"]["full_foreign_selected"],0)
        with self.assertRaises(ValueError):
            summarize(c[:15],hashes,scales)

    def test_no_silent_reuse(self):
        data=[np.arange(5)]*4
        info=dict(seed=5,version="ok",steps=STEPS,sha256=arrays_digest(data))
        with TemporaryDirectory(dir="build") as directory:
            path=Path(directory)/"one.npz"
            write_seed(path,data,info)
            self.assertEqual(read_seed(path,5,"ok")[1],info)
            with self.assertRaises(ValueError):
                read_seed(path,6,"ok")
            with self.assertRaises(ValueError):
                read_seed(path,5,"changed")
            write_seed(path,data[:3]+[np.arange(3)],info)
            with self.assertRaises(ValueError):
                read_seed(path,5,"ok")
