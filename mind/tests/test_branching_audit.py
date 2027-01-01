"""Evidence checks using only the compact public archives and synthetic bits."""
import json
import unittest

import numpy as np

from branching import chronology, sources, verify
from branching.screen import DEST
from judge.branching import forecast
from renewal import verify as reset
from renewal.screen import DEST as RESET


class Evidence(unittest.TestCase):
    def test_tick_replay(self):
        fragment = bytes(range(200))
        heap = bytearray(15)
        heap[0],heap[1],heap[2],heap[6] = 1,16,2,3
        changed = fragment[:70]+bytes(b^255 for b in fragment[70:])
        q = chronology.trace(fragment,heap)[3]
        other = chronology.trace(changed,heap)[3]
        self.assertEqual(q[:1122],other[:1122])
        y = np.unpackbits(np.frombuffer(fragment,dtype=np.uint8))
        expected,_ = forecast(y,verify.decode(heap))
        self.assertEqual(q,expected.astype("<u2").tobytes())

    @unittest.skipUnless((DEST/"sources.json").exists(),"Regrouping receipt unavailable")
    def test_slice_and_direction(self):
        with np.load(DEST/"paths.npz",allow_pickle=False) as f:
            a = dict(f)
        doc = json.loads((DEST/"sources.json").read_text())
        for w in range(9):
            trees = sources.programs(a,w)
            for i,src in enumerate(k for k in range(9) if k!=w):
                np.testing.assert_equal(trees[i+8],a["programs"][0,src,0,12])
        old = sources.summarize(doc["rows"],a)
        self.assertEqual(old,doc["summary"])
        # Permute the query records for single donors only. This can move the
        # diagnostic oracle but cannot affect the choice from previous support.
        for row in doc["rows"]:
            for field in ("costs","hashes"):
                row[field][1][8:16] = row[field][1][8:16][::-1]
        changed = sources.summarize(doc["rows"],a)
        for before,after in zip(old["choices"],changed["choices"],strict=True):
            self.assertEqual(before[0],after[0])
            self.assertNotEqual(before[1][1],after[1][1])

    @unittest.skipUnless((DEST/"paths.npz").exists(),"Tree evidence unavailable")
    def test_invalid_program(self):
        with np.load(DEST/"paths.npz",allow_pickle=False) as f:
            a = dict(f)
        verify._layout(a)
        verify._programs(a)
        a["programs"][2,1,1,10,0] = 17
        with self.assertRaises(ValueError):
            verify._programs(a)

    @unittest.skipUnless((RESET/"paths.npz").exists(),"Timing evidence unavailable")
    def test_changed_boundary(self):
        with np.load(RESET/"paths.npz",allow_pickle=False) as f:
            a = dict(f)
        reset._schedules(a)
        a["resets"][1,1,1,4] += 1
        with self.assertRaises(ValueError):
            reset._schedules(a)
