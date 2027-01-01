from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import numpy as np

from innovation.score import MENUS,select,summarize
from innovation.screen import STEPS,arrays_digest,read_seed,write_seed
from innovation.verify import _decision


class ScreeningTests(unittest.TestCase):
    def test_exact_boundary(self):
        pool=6400-5504-51200/65536
        costs=np.empty((16,9,2,24,3))
        h=np.full(costs.shape[:-1],b"0"*64)
        f=np.full((16,9,10),b"1"*64)
        for decrease,decision in ((128.,"implement"),(127.999999,"omit")):
            costs[:]=[100.,400.,pool]
            costs[:,:,:,16,2]-=decrease
            result=summarize(costs,h,f)
            self.assertEqual(result["decision"],decision)
            _decision(result,costs)
            result["pooled"]["full_bpb25"]+=1.
            with self.assertRaises(ValueError):
                _decision(result,costs)

    def test_earliest_tie_and_unseen_query(self):
        c=np.ones((1,2,24,3))
        c[0,0,[12,13],2]=0.
        c[0,1,13]=0.
        best,chosen,path=select(c,MENUS["full"])
        self.assertEqual(best[0],0)
        self.assertEqual(path[0],12)
        self.assertTrue(np.all(chosen==1.))
        self.assertEqual(select(c,MENUS["null"])[2][0],0)
        c[0,1,:,:]=np.arange(24)[::-1,None]
        self.assertEqual(select(c,MENUS["full"])[2][0],12)

    def test_seed_reuse_fails_closed(self):
        values=[np.arange(5)]*4
        info=dict(seed=1,version="abc",steps=STEPS,sha256=arrays_digest(values))
        with TemporaryDirectory(dir="build") as root:
            p=Path(root)/"seed.npz"
            write_seed(p,values,info)
            self.assertEqual(read_seed(p,1,"abc")[1],info)
            for seed,v in ((1,"xyz"),(2,"abc")):
                with self.assertRaises(ValueError):
                    read_seed(p,seed,v)
            write_seed(p,values[:3]+[np.arange(4)],info)
            with self.assertRaises(ValueError):
                read_seed(p,1,"abc")
