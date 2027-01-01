import unittest

import numpy as np

from judge import regimes
from regimes import carryover as c


class Effects(unittest.TestCase):
    def test_factorial(self):
        q = np.zeros((9,16,4,2,3))
        q[...] = np.array([[6,5],[5,3],[4,4],[7,5]])[...,None]*[25,100,200]
        results = c.effects(q)
        for contrast,saved in zip(c.CONTRASTS,(2,1,3,1,1,2,1,2,1,-1,2,2,0,2),strict=True):
            np.testing.assert_array_equal(results[contrast],np.full((16,9,4),float(saved)))

    def test_criteria(self):
        q = np.full((16,9),.011)
        self.assertTrue(c.describe(q)["robust"])
        q[:,0] = 1.
        q[:,1:] = -.02
        self.assertFalse(c.describe(q)["robust"])
        self.assertFalse(c.describe(np.full_like(q,.00999))["robust"])
        q[:] = .04
        q[[0,8]] = -.16
        r = c.describe(q)
        self.assertGreater(r["seed"]["mean"],.01)
        self.assertLess(r["panel"]["lower"],0)
        self.assertFalse(r["robust"])

    def test_original_and_corruption(self):
        data = np.random.default_rng(7013).bytes(200)
        y = np.unpackbits(np.frombuffer(data,dtype=np.uint8)).astype(np.int64)
        b = regimes.bank(y)
        table = np.column_stack([c.mixture(y,c.screen.member(b,m)) for m in (0,161,255,44)])
        prices = c.home.price(y,table)
        tags = np.array([c.sha(q,"<u2") for q in table.T],dtype="S64")
        restart = c.sha(c.mixture(y,np.ascontiguousarray(b["extra"][:,:,0])),"<u2").encode()
        e = dict(masks=np.tile([161,44],(16,1)),prices=np.tile(prices,(16,1,1)),tags=np.tile(tags,(16,1)),
                 restart=restart,stats=b["stats"],access=c.screen.access(b))
        row = c.replay(data,e)
        self.assertEqual(row["unique"],4)
        self.assertGreater(row["resets"],0)
        self.assertTrue(np.any(row["tags"][:,:,0]!=row["tags"][:,:,1]))
        from unittest.mock import patch
        with patch.object(c,"expected",return_value=e):
            x = c.home.stack([row]*9)
            c.validate(x,None)
            x["prices"][4,6,0,0,0] += 1.
            with self.assertRaisesRegex(ValueError,"path"):
                c.validate(x,None)
