"""Synthetic interventions for effective volume and omission sensitivity."""
from fractions import Fraction
import json
import unittest

import numpy as np

from displacement import confidence,screen
from innovation.screen import sha
from judge import displacement,home


def synthetic():
    # Cell loss is 4 + r/4 + 3s/4, counting from zero.
    r,s = np.indices((4,4))
    costs = np.tile((4+r/4+3*s/4)[:,:,None]*[25,100,200],(9,1,1,1))
    tags = np.full((9,4,4),b"0"*64,dtype="S64")
    x = dict(costs=costs,tags=tags)
    a = dict(trace=np.zeros((9,136,3)),tags=np.zeros((9,136),dtype="S64"))
    i = np.arange(4)
    a["trace"][:,screen.ROUND] = costs[:,i,i]
    a["tags"][:,screen.ROUND] = tags[:,i,i]
    return a,x,np.zeros((9,8,7))


class ConfidenceTests(unittest.TestCase):
    def test_integer_volume_and_diagonal(self):
        tables = np.zeros((4,32,5,34),dtype=np.uint16)
        tables[:,0,0,0] = 511*16*np.arange(1,5)
        weights = confidence.weights(tables)
        self.assertEqual(weights.shape,(16,32,5,34))
        self.assertEqual(weights.dtype,np.int64)
        for r in range(1,5):
            for s in range(1,5):
                row = weights[(r-1)*4+s-1]
                self.assertEqual(row[0,0,0],2*s*511*16*r+r)
                self.assertEqual(row[0,0,1],r)
                if r==s:
                    np.testing.assert_array_equal(row,r*(2*tables[r-1].astype(np.int64)+1))
        tables[3,0,0,0] += 1
        with self.assertRaises(ValueError):
            confidence.weights(tables)

    def test_end_to_end_original_diagonals(self):
        rng = np.random.default_rng(345)
        segment = displacement.counts(rng.integers(2,size=1024))
        training = np.tile(segment,(9,8,1,1,1))
        tables = np.stack([screen.fit_subset(training,0,m) for m in (3,15,63,255)])
        policy = np.zeros((9,136),dtype="S64")
        policy[0,screen.ROUND] = [sha(m,"<u2") for m in tables]
        query = rng.bytes(200)
        buf = b"\x00"*screen.OFFSETS[1]+query
        row = confidence.sample(dict(training=training,policy=policy),0,buf)
        y = screen.bits(query)
        q = displacement.paths(displacement.features(y),tables)
        i = np.arange(4)
        np.testing.assert_array_equal(row["costs"][i,i],home.price(y,q))
        np.testing.assert_array_equal(row["tags"][i,i],[sha(v,"<u2").encode() for v in q.T])
        # Duplicating evidence at fixed volume gives identical predictions in this fixture.
        np.testing.assert_array_equal(row["tags"],np.tile(row["tags"][0],(4,1)))

    def test_crossing_and_published_round_trip(self):
        a,x,scores = synthetic()
        d = confidence.analyze(a,x,scores)
        self.assertTrue(d["supported"])
        self.assertEqual(d["overall"],dict(increase=3.,confidence=2.25,evidence=.75,share=75.,passed=True))
        self.assertEqual(d["omitted"],[d["overall"]]*9)
        report = confidence.render(json.loads(json.dumps(dict(summary=d,cpu_s=1,elapsed_s=1,reused=[]))))
        self.assertIn("75.00%",report)
        self.assertIn("36 overlapping",report)

    def test_omission_invalidates_majority(self):
        a,x,scores = synthetic()
        x["costs"][1:,0,3] -= np.array([25,100,200])*1.5
        d = confidence.analyze(a,x,scores)
        self.assertTrue(d["overall"]["passed"])
        self.assertFalse(d["supported"])
        self.assertEqual(d["omitted"][0]["share"],50.)
        self.assertFalse(d["omitted"][0]["passed"])

    def test_exact_threshold_and_zero(self):
        z = np.zeros((4,4),dtype=object)
        z[:] = Fraction(0)
        self.assertIsNone(confidence.attribution(z)["share"])
        z[-1,-1] = Fraction(1)
        self.assertFalse(confidence.attribution(z)["passed"])
        z[0,-1] = Fraction(1,2**100)
        self.assertTrue(confidence.attribution(z)["passed"])
        self.assertEqual(confidence.prefix_rate([25,100,200]),1)

    def test_corrupted_diagonal(self):
        for key in ("costs","tags"):
            a,x,scores = synthetic()
            if key=="costs":
                x[key][0,1,1,2] += 1
            else:
                x[key][1,3,3] = b"1"*64
            with self.assertRaisesRegex(ValueError,"diagonal"):
                confidence.analyze(a,x,scores)

    def test_all_pairs_and_ties(self):
        scores = np.ones((9,8,7))
        scores[:,:,0] = -1
        scores[0:2,:,0] = 8
        scores[:,:,2] = -scores[:,:,0]
        scores[:,:,6] = 0
        scores[4,:,6] = 1
        rows = list(confidence.paired_omissions(scores).values())
        for row in rows[:2]:
            self.assertEqual(row["reversed"],[["Speech","ECG"]])
            self.assertEqual(len(row["values"]),36)
        self.assertEqual(rows[0]["minimum"],-1.)
        self.assertEqual(rows[1]["maximum"],1.)
        self.assertEqual(len(rows[2]["tied"]),8)
        self.assertEqual(len(rows[2]["reversed"]),0)
