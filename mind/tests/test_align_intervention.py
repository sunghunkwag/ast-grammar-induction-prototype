"""Paired shifted repetitions on synthetic historical inputs."""
import unittest

import numpy as np

from align import intervention as task


class ShiftTest(unittest.TestCase):
    def test_copy(self):
        x = np.random.default_rng(991).integers(0,2,(5,64),dtype=np.uint8)
        keep = x.copy()
        y = task.stimuli(x)
        np.testing.assert_array_equal(x,keep)
        for i,pieces in enumerate(y):
            for j,shift in enumerate((0,1,3,-1,-3)):
                self.assertTrue((pieces[j,48:68]==x[i,12:32]).all())
                start = 68+max(0,shift)
                np.testing.assert_array_equal(pieces[j,start:],x[i,start-36-shift:44-shift])
                if shift>0:
                    np.testing.assert_array_equal(pieces[j,68:start],x[i,:shift])

    def test_batch(self):
        rng = np.random.default_rng(51)
        x = task.stimuli(rng.integers(0,2,(5,64),dtype=np.uint8))
        laws = rng.integers(0,20,(4,16))
        a = task.evaluate(x,laws)
        self.assertEqual(a["price"].shape,(5,3,10))
        self.assertTrue((a["counts"][:,:,3,1]==5).all())
        rows = x.reshape(-1,80)
        p = task.batch(task.engine,rows[:20],laws)
        q = task.batch(task.direct,rows[19:],laws)
        np.testing.assert_array_equal(p[-1],q[0])
        with self.assertRaises(ValueError):
            task.batch(task.engine,rows,laws)

    def fixtures(self):
        p = np.full((9,5,3,10),1000)
        p[...,0] += 3
        p[...,1] += 2
        p[...,2] += 1
        p[...,4:]+=10
        p[:,0,:,4] -= 20
        p[:,:,2] = p[:,:,0]+p[:,:,1]
        counts = np.zeros((*p.shape,3),int)
        counts[...,0] = 128*(p>p[:,:,:,3,None])
        counts[...,1] = 128*(p==p[:,:,:,3,None])
        counts[...,2] = 128-counts[...,1]
        return p,counts

    def test_both(self):
        p,c = self.fixtures()
        r = task.analyze(p,c)
        self.assertTrue(r["shift_specific"] and r["learning"])
        page = task.render(dict(price=p,counts=c,analysis=r,cpu_s=1,elapsed_s=1))
        self.assertIn("Skip 3",page)
        self.assertIn("Excess over unchanged",page)

    def test_one_omission(self):
        p,c = self.fixtures()
        p[:8,3:,:,4]=p[:8,3:,:,3]
        c[:8,3:,:,4]=[0,128,0]
        r = task.analyze(p,c)
        self.assertFalse(r["shift_specific"])
        self.assertTrue(r["totals"][0][3]>0)
        self.assertTrue(r["growing"])
        self.assertFalse(r["learning"])

    def test_endpoint(self):
        p,c = self.fixtures()
        p[:,:,:,0] += [3,3,6]
        r = task.analyze(p,c)
        self.assertTrue(r["shift_specific"])
        self.assertFalse(r["growing"] or r["learning"])
        p[:,:,:,0] += 1
        with self.assertRaises(ValueError):
            task.analyze(p,c)

    def test_counts(self):
        p,c = self.fixtures()
        c[0,1,0,3,1]=0
        with self.assertRaises(ValueError):
            task.analyze(p,c)
