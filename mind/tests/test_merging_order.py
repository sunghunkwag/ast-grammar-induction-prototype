from itertools import permutations
import unittest

import numpy as np

from merging import order as o


class EvidenceOrder(unittest.TestCase):
    def test_all_and_only_pairs(self):
        groups = o.schedules()
        self.assertEqual(groups[0].tolist(),o.ORIGINAL)
        expected = {tuple((1<<p[i])|(1<<p[i+1]) for i in range(0,8,2))
                    for p in permutations(range(8))}
        self.assertEqual(set(map(tuple,groups)),expected)
        self.assertEqual(len(groups),2520)
        cumulative = np.bitwise_or.accumulate(groups,axis=1)
        for col,count in zip(cumulative.T,(28,70,28,1),strict=True):
            keys,freq = np.unique(col,return_counts=True)
            self.assertEqual(len(keys),count)
            self.assertTrue(np.all(freq==2520//count))

    def test_objectives(self):
        prices = np.array([[1.25,3.5,5.75],[1.25,3.5,np.nextafter(5.75,6)]])
        costs = o.objectives(prices)
        self.assertEqual(o.rate(costs[0,0],600),(8*1.25+2*3.5+5.75)/600)
        self.assertEqual(o.rate(costs[2,0],100),2.25/100)
        self.assertEqual(costs[0,1]-costs[0,0],1<<14)
        self.assertTrue((costs[:,1]>costs[:,0]).all())

    def test_exact_historical_exclusion(self):
        prices = np.full((9,8,256),2**62,dtype=np.uint64)
        prices[:,:,2:4] -= 1
        prices[5,6,3] -= 1
        fitted = o.refit(prices)
        self.assertEqual(fitted[255,5],2)
        self.assertEqual(fitted[255,6],3)
        self.assertEqual(fitted[15,6],2)

    def test_contrasts(self):
        groups = o.schedules()
        m = np.array([(10-i.bit_count())*o.UNIT for i in range(256)],dtype=object)
        r = o.stats(m,groups,1,1)
        self.assertEqual(r["nonshrinking"],2520)
        self.assertTrue(r["robust"])
        self.assertEqual(r["first_wins"],[0,2520,2520,2520])
        self.assertEqual(r["over_last"],[0,2,4,6])
        m[255] += 1
        r = o.stats(m,groups,1,1)
        self.assertEqual(r["positive"],2520)
        self.assertEqual(r["nonshrinking"],0)
        self.assertFalse(r["robust"])

    def test_unchanged_outcome(self):
        table = dict(training=np.ones((9,8,256),dtype=np.uint64),
                     grown_masks=np.zeros((9,4),dtype=np.uint8),
                     trace=np.ones((9,2,256,3)),costs=np.ones((16,9,2,77,3)),
                     tags=np.full((9,2,256),b"x",dtype="S64"))
        out = o.analyze(table)
        self.assertFalse(out["robust"])
        self.assertEqual(out["scores"][0]["as_large"],2520)
        self.assertEqual(out["scores"][0]["positive"],0)
        self.assertEqual(out["aliases"][0]["joint_paths"],1)
        report = o.render(dict(analysis=out,elapsed_s=1,cpu_s=1))
        self.assertIn("2,520",report)
