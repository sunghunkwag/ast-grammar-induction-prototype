"""Synthetic controls, aliases and exact opportunity thresholds."""
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import numpy as np

from edits import score,verify,screen
from setread.score import LABELS as PREVIOUS


class Verification(unittest.TestCase):
    def test_members(self):
        self.assertEqual(score.LABELS[:299],PREVIOUS)
        self.assertEqual(len(set(score.LABELS)),312)
        self.assertEqual(score.LABELS[306],"edit")
        self.assertEqual(score.MODES,screen.engine.MODES)
        self.assertEqual(screen.work()["historical_training_targets"],72*7*584*16)
        self.assertEqual(screen.work()["recipient_refit_pairs"],55*584*16*18)

    def test_exact(self):
        q = np.full((16,9,312),6400-score.CHARGE)
        q[:,:,306] -= 128
        q[:,:,307:] = 1
        self.assertTrue(score.charges(q)["causal_threshold"])
        q[0,0,306] = np.nextafter(q[0,0,306],np.inf)
        self.assertFalse(score.charges(q)["causal_threshold"])
        q[:,:,302] = 2
        self.assertEqual(score.charges(q)["opportunity_pct"],0)
        q[1,4,0] = np.nan
        with self.assertRaises(ValueError):
            score.charges(q)

    def test_replay(self):
        old = np.tile([130.,510.,1000.],(16,9,2,299,1))
        hashes = np.full(old.shape[:-1],b"a"*64,dtype="S64")
        new = old[:,:,:,:20].copy()
        tags = hashes[:,:,:,:20].copy()
        new[:,2,0,14,2] -= 9
        new[:,3,1,14,2] -= 200
        new[:,1,0,15,2] -= 100
        tags[:,3,1,14] = b"b"*64
        with TemporaryDirectory() as tmp,patch.object(score,"ORIGINAL",Path(tmp)/"a.npz"):
            np.savez(score.ORIGINAL,costs=old,hashes=hashes)
            doc = score.summarize(new,tags)
            c,h = score.expand(new,tags)
            self.assertEqual(doc["decision"],"omit")
            self.assertEqual(doc["pooled"]["gain_bits"],3200.)
            self.assertEqual(doc["duplicate_query"],311*144-16)
            self.assertEqual(doc["selections"][0][2],[0,306,0,6,306,6])
            self.assertEqual(doc["selections"][0][1],[0,0,307,6,6,307])
            verify.decision(doc,c)
            doc["selections"][0][3][1] = 306
            with self.assertRaises(ValueError):
                verify.decision(doc,c)
            tags[0,0,0,1] = b"x"*64
            with self.assertRaises(ValueError):
                score.expand(new,tags)
