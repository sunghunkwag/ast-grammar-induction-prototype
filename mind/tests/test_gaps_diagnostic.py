import unittest
import numpy as np

from judge import home,gaps
from gaps import analysis,diagnostic as d


class Diagnostic(unittest.TestCase):
    def test_tolerance(self):
        y = np.array([0,1,0,0,1,1,1,1,1,0])
        q = np.full((10,1,16),32768)
        x = q[:,:,0].copy()
        self.assertEqual(d.posterior(y,q,x),10)
        x[4] += 1
        self.assertEqual(d.posterior(y,q,x),10)
        x[4] += 1
        with self.assertRaises(ValueError):
            d.posterior(y,q,x)

    def test_replay_and_reports(self):
        rng = np.random.default_rng(651)
        laws = rng.integers(128,32769,(9,16,151),dtype=np.uint16)
        laws[...,150] = 2048
        local = laws[-1]
        panels = rng.integers(128,32769,(8,4,16,151),dtype=np.uint16)
        panels[...,150] = 2048
        panels[:,0] = laws[:8]
        y = rng.integers(2,size=1600)
        f = gaps.features(y)
        c = gaps.fixed(f)
        prices,hashes = [],[]
        for i in range(8):
            q = gaps.controls(f,panels[i],local,i+1,cache=c)
            prices.append(home.price(y,q))
            hashes.append(d.hashes(q))
        bank = gaps.members(f,laws)
        tags = np.stack([d.hashes(row) for row in bank.transpose(1,0,2)])
        mixed = np.column_stack([d.mixture(y,np.ascontiguousarray(q)) for q in bank.transpose(1,0,2)])
        ref = dict(tables=laws,local=local,panels=panels,query_tags=tags,support_tags=tags[:8],
                   final=local,final_tag=d.hashes(mixed)[-1],final_price=home.price(y,mixed)[-1],
                   tags=d.hashes(mixed),prices=home.price(y,mixed),
                   hashes=np.stack([hashes]*2,axis=1),costs=np.stack([prices]*2,axis=1))
        row = d.sample(y,y,ref)
        x = home.stack([row]*9)
        paths = np.full((16,9,2,203,3),1_600.)
        paths[:,:,1,195] = np.tile(ref["prices"][:8],(2,1))[:,None,:]
        a = dict(costs=paths,trace=np.stack([ref["prices"]]*9),growing=np.stack([ref["prices"][:4]]*9))
        d.validate(x,a)
        reports = analysis.reports(dict(cpu_s=1,elapsed_s=1),a,x)
        self.assertEqual(len(reports),3)
        self.assertTrue(all(len(v)>500 for v in reports.values()))
        x["exact"][0,4,2,0] += 1
        with self.assertRaisesRegex(ValueError,"census"):
            d.validate(x,a)
        x["exact"][0,4,2,0] -= 1
        x["counts"][0,4,1,3] = 1600
        with self.assertRaisesRegex(ValueError,"coverage"):
            d.validate(x,a)
        x["widths"][2,2] += 1
        with self.assertRaisesRegex(ValueError,"Support"):
            d.validate(x,a)
