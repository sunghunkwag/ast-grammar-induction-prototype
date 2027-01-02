import unittest

import numpy as np

from judge import home,links
from links import diagnostic as d, analysis


class Diagnostic(unittest.TestCase):
    def test_components_and_omissions(self):
        y = np.array([0,1,0,0,1,1,1,1,1,0])
        q = np.full((10,6),32768)
        count,cost = d.pieces(y,q,np.array([0,1,2,-1]),3)
        np.testing.assert_array_equal(count,[1,1,1])
        np.testing.assert_array_equal(cost,[[3]*6]*3)
        q = np.broadcast_to(q[:,:1,None],(10,1,16))
        x = q[:,:,0].copy()
        self.assertEqual(d.posterior(y,q,x),10)
        x[4] += 1
        self.assertEqual(d.posterior(y,q,x),10)
        x[4] += 1
        with self.assertRaises(ValueError):
            d.posterior(y,q,x)

    def test_full_replay(self):
        rng = np.random.default_rng(9381)
        laws = links.normalize(rng.integers(0,200,(9,16,16,5),dtype=np.int64))
        local = laws[-1]
        y = rng.integers(2,size=1600)
        f = links.features(y)
        c = links.fixed(f)
        prices,hashes = [],[]
        for i in range(8):
            q = links.controls(f,laws[i],local,i+1,cache=c)
            prices.append(home.price(y,q))
            hashes.append(d.hashes(q))
        bank = links.members(f,laws)
        tags = np.stack([d.hashes(row) for row in bank.transpose(1,0,2)])
        mixed = np.column_stack([d.mixture(y,np.ascontiguousarray(q)) for q in bank.transpose(1,0,2)])
        ref = dict(tables=laws,local=local,query_tags=tags,support_tags=tags[:8],
                   tags=d.hashes(mixed),prices=home.price(y,mixed),
                   hashes=np.stack([hashes]*2,axis=1),costs=np.stack([prices]*2,axis=1))
        row = d.sample(y,y,ref)
        x = home.stack([row]*9)
        paths = np.full((16,9,2,179,3),1_600.)
        paths[:,:,1,171] = np.tile(ref["prices"][:8],(2,1))[:,None,:]
        a = dict(costs=paths)
        d.validate(x,a)
        reports = analysis.reports(dict(cpu_s=1,elapsed_s=1),a,x)
        self.assertEqual(len(reports),3)
        self.assertTrue(all(len(v)>500 for v in reports.values()))
        x["widths"][2,2] += 1
        with self.assertRaisesRegex(ValueError,"Support"):
            d.validate(x,a)
