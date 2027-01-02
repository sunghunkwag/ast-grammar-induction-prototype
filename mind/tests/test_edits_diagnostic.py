"""Secondary analysis tests on synthetic tallies and timing interventions."""
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
import numpy as np
from edits import diagnostic,score,survival


class Diagnostic(unittest.TestCase):
    def test_opening(self):
        q = np.full((8,1600,13),32768,dtype=np.int32)
        y = np.ones(1600,dtype=np.int8)
        q[:,128:,6] = 16384
        q[:,256:,7] = 16384
        x = diagnostic.opening(y,q)
        np.testing.assert_array_equal(x[:,7],np.tile([200,256,400,688,1600],(8,1)))
        self.assertTrue(np.all(x[:,6,0]>x[:,7,0]))
        q[7,255,12] = 16384
        with self.assertRaisesRegex(ValueError,"opening"):
            diagnostic.opening(y,q)

    def test_floor_and_decision(self):
        a = dict(trace=np.full((9,136,3),1600.),bounds=np.tile([1600,1600,1500,1400,1000.],(9,1)),
                 costs=np.tile([200.,800.,1600.],(16,9,2,20,1)))
        b = np.tile([1421.,1400.,1000.,1431.,1300.,700.],(9,1))
        x = np.tile([200.,256.,200.,344.,800.],(9,8,13,1))
        with TemporaryDirectory() as tmp,patch.object(score,"ORIGINAL",Path(tmp)/"a.npz"):
            np.savez(score.ORIGINAL,costs=np.full((16,9,2,299,3),1400.))
            d = diagnostic.analyze(b,x,a)
            self.assertTrue(d["below"])
            self.assertEqual(d["validation_cost"],[21.,131.])
            b[:,4] = 1000.
            self.assertFalse(diagnostic.analyze(b,x,a)["below"])
            b[0,1] = 1300
            with self.assertRaisesRegex(ValueError,"Nested"):
                diagnostic.analyze(b,x,a)

    def test_promotion_counts(self):
        a = dict(trials=np.zeros((9,2,8,13,3,2,9),dtype=np.int64),
                 rounds=np.zeros((9,4,3,2,9),dtype=np.int64))
        row = [6,6,3,3,1,1,50,-3,320]
        a["trials"][:,1,:,7,0,0] = row
        a["trials"][:,1,:,1,0,0] = row
        methods,_,homes = survival.totals(a)
        np.testing.assert_array_equal(methods[1][0,0],9*np.array(row))
        np.testing.assert_array_equal(methods[7][0,0],72*np.array(row))
        np.testing.assert_array_equal(homes.sum(axis=0),methods[7])
        self.assertIn("33.33%",survival.render(a))
        a["trials"][:,1,:,9,1,0] = row
        with self.assertRaisesRegex(ValueError,"Forbidden"):
            survival.totals(a)
