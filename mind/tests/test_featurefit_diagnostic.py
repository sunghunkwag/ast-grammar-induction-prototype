"""Independent scratch replay, retention prices and reporting on synthetic inputs."""
from unittest.mock import patch
import unittest

import numpy as np

from featurefit import analysis,diagnostic as diag,direct,screen
from judge.cycle import LOSS


class Diagnostic(unittest.TestCase):
    def test_replay(self):
        y = np.random.default_rng(41).integers(0,2,513,dtype=np.int8)
        start = np.rint(direct.initial()*4096).astype(np.int16)[None]
        initial = direct.members(y,start)
        p,t = diag.replay(y,direct,initial,1)
        q,u = screen.replay(y,initial,1)
        np.testing.assert_array_equal(p,q)
        np.testing.assert_array_equal(t,u)
        self.assertEqual(t.shape,(2,))

    def test_cost(self):
        y = np.array([1,0,0,1,1,1,0],dtype=np.int8)
        for paid in (512,32768,65024):
            q = np.where(y,paid,65536-paid)[:,None]
            with patch.object(diag,"mix",return_value=q):
                cost = diag.history(y,np.zeros((1,12,12),np.int16),direct)
            self.assertEqual(cost[0],len(y)*int(LOSS[paid]*2**20+.5))
        with self.assertRaises(ValueError):
            diag.remember([[],[],[]],None,direct)

    @patch.object(diag.envelope,"validate")
    @patch.object(diag.consensus,"validate")
    def test_coverage(self,*args):
        a = {"policy":np.full((9,136),b"a"*64)}
        v = np.ones((9,7,3,16),dtype=np.int64)
        v[:,:,1:,2:] = 0
        x = dict(retention=v,checked=np.tile([12800,14400],(9,1)),
                 retention_tags=a["policy"][:,diag.KEEP].copy(),envelope=None)
        diag.validate(x,a)
        for k,i,h in [("retention",(4,1,1,2),1),("retention",(5,4,0,15),0),
                      ("retention_tags",(0,3),b"f"*64),("checked",(8,1),4)]:
            old = x[k][i]
            x[k][i] = h
            with self.assertRaises(ValueError):
                diag.validate(x,a)
            x[k][i] = old

    def test_report(self):
        hist = np.ones((9,8,2,9))
        hist[:,:,0,-1] = .75
        c = np.ones((16,9,2,255,3))*[200,800,1600]
        c[:,:,1,246,-1] -= 25
        text = analysis.learning(dict(elapsed_s=1.,cpu_s=1.),dict(learning=hist,costs=c),
                                 dict(checked=np.tile([12800,14400],(9,1))))
        for item in ("72/72","0/72","244,800","Detached | 101–200 | +0.2500000",
                     "Replay | 1–200 | +0.1250000","Online | 26–100 | +0.0000000"):
            self.assertIn(item,text)
        with self.assertRaises(ValueError):
            analysis.interval(np.zeros(8))
