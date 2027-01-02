"""Cross-check the sparse dictionaries against sequential column bit sets."""
import unittest
import numpy as np

from judge import partial
from partial import replay,screen,verify


class Independent(unittest.TestCase):
    def test_unaligned_and_restart(self):
        rng = np.random.default_rng(7197)
        for y in (rng.integers(2,size=1600),np.tile([1,0,0,1,0],139)):
            counts = partial.counts(y)
            np.testing.assert_array_equal(replay.counts(y),counts)
            laws = rng.integers(17,size=(5,16,36),dtype=np.uint8)
            for k in (None,"depth","count","disagreement"):
                np.testing.assert_array_equal(partial.normalize(counts,omit=k),verify.estimate(counts,1,k))
            f = partial.features(y)
            x = replay.replay(y,laws)
            np.testing.assert_array_equal(x["members"],partial.members(f,laws))
            self.assertEqual(replay.posterior(y,x["members"],x["codes"]),len(y)*5)
            np.testing.assert_array_equal(partial.control_members(f,laws[:4],laws[4],1),
                                          replay.controls(y,laws[:4],laws[4]))
            for i,row in enumerate(f["rows"]):
                np.testing.assert_array_equal(row["normal"],
                    np.column_stack([x[k][:,i] for k in ("anchor","S","L","cell")]))
            y2 = y.copy()
            y2[648:] ^= 1
            a = partial.controls(f,laws[:4],laws[4],1)
            b = partial.controls(partial.features(y2),laws[:4],laws[4],1)
            np.testing.assert_array_equal(a[:649],b[:649])
            np.testing.assert_array_equal(a[:,4],x["codes"][:,0])
