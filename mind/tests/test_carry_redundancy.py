"""Reachability witnesses and chronological symmetry checks on synthetic bits."""
import unittest

import numpy as np

from carry import redundancy as audit
from judge.carry import paths


def literal(a,b):
    states = {(0,0)}
    valid = True
    for pos in range(33):
        valid = valid and len({u^v for u,v in states})==1
        if pos:
            yield valid
        states = {((a>>(4*x+2*y+u))&1,(b>>(4*x+2*y+v))&1)
                  for x in (0,1) for y in (0,1) for u,v in states}


class Redundancy(unittest.TestCase):
    def test_reachable_pairs(self):
        labels = audit.classes()
        self.assertEqual(labels.shape,(32,256))
        # At position one only the four even truth-table bits can matter,
        # modulo simultaneous complementation of all four entries.
        self.assertEqual(len(audit.representatives(labels[0])),8)
        rng = np.random.default_rng(87)
        pairs = rng.integers(0,256,size=(200,2)).tolist()
        pairs.extend((j,int(labels[-1,j])) for j in range(256))
        for a,b in pairs:
            np.testing.assert_array_equal(labels[:,a]==labels[:,b],list(literal(a,b)))

    def test_chronological_forecasts(self):
        y = np.random.default_rng(921).integers(2,size=173)
        for w,row in enumerate(audit.classes(),2):
            for displaced in (False,True):
                q = paths(y,w,displaced)
                np.testing.assert_array_equal(q,q[:,row])
                # Directly score truncated histories at a boundary and a
                # partial final word, without relying on later word bits.
                for end in (2*w,2*w+1):
                    np.testing.assert_array_equal(q[:end],paths(y[:end],w,displaced))

    def test_inside_restriction(self):
        for labels in audit.classes():
            permitted = set(audit.screen.CONTROLS)
            expected = {min(k for k in permitted if labels[k]==labels[j]) for j in permitted}
            actual = audit.representatives(labels,reversed(audit.screen.CONTROLS))
            self.assertEqual(actual,tuple(sorted(expected)))
        self.assertEqual(audit.representatives(audit.classes()[0],[255,0]),(0,))
        self.assertEqual(audit.representatives(audit.classes()[0],[255]),(255,))

    def test_synthetic_archive_and_mismatches(self):
        labels = audit.classes()
        rng = np.random.default_rng(333)
        grid = rng.integers(1,100,size=(9,2,256,32),dtype=np.uint64)
        for k,reps in enumerate(labels):
            grid[...,k] = grid[:,:,reps,k]
        program = rng.integers(1,200,size=(9,2,256),dtype=np.uint64)[:,:,labels[-1]]
        training = rng.integers(1,200,size=(9,8,2,256),dtype=np.uint64)[:,:,:,labels[-1]]
        result = audit.render(grid,program,training)
        self.assertIn("18 support and query fragments",result)
        self.assertIn("Displaced training",result)
        for values in (grid[:,:,255,0],program[:,:,255],training[:,:,0,255],training[:,:,1,255]):
            values.flat[0] += np.uint64(1)
            with self.assertRaisesRegex(ValueError,"price mismatch"):
                audit.analyze(grid,program,training)
            values.flat[0] -= np.uint64(1)
        width,profiles = audit.analyze(grid*0,program*0,training*0)
        self.assertEqual(profiles,[(1,1,1)]*3)
        self.assertTrue(all(row[-3:]==(1,1,1) for row in width))
