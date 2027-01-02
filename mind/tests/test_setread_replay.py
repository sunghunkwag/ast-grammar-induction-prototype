"""Synthetic replay of raw fragment prices and historical decisions."""
import unittest
from unittest.mock import patch

import numpy as np

from setread import direct, envelope, replay, screen


class Replay(unittest.TestCase):
    def setUp(self):
        self.rng = np.random.default_rng(1952836)
        self.y = self.rng.integers(0,2,1600,dtype=np.uint8)
        self.training = self.rng.integers(-1024,1025,(9,8,2,120),dtype=np.int16)
        self.training[:,:,1,-8:] = 0

    def test_historical(self):
        y = self.y[:90]
        row = screen.train(y)
        a = {name:value[None,None] for name,value in row.items()}
        with patch.object(replay,"_ARCHIVE",a,create=True):
            np.testing.assert_array_equal(replay._historical((0,0,y))[0],row["training"])
            a["historical_correct"][0,0,0] += 1
            with self.assertRaisesRegex(ValueError,"historical accuracy"):
                replay._historical((0,0,y))

    def test_policies(self):
        t = self.training
        for w in range(9):
            laws = replay._policies(t,w)
            np.testing.assert_array_equal(laws,screen.all_fits(t,w))
            only = t.copy()
            only[w] = 0
            updated = replay._policies(only,w)
            np.testing.assert_array_equal(np.delete(updated,135,0),np.delete(laws,135,0))
            np.testing.assert_array_equal(updated[135],0)
        np.testing.assert_array_equal(replay._KEEP,screen.KEEP)

    def test_no_suffix_in_prefix_updates(self):
        y = self.y[:302]
        actual,tag = direct.scratch(y)
        expected,commitment = screen.net.scratch(y)
        np.testing.assert_array_equal(actual,expected)
        np.testing.assert_array_equal(tag,commitment)
        changed = y.copy()
        changed[256:] ^= 1
        revised,_ = direct.scratch(changed)
        np.testing.assert_array_equal(revised[:257],actual[:257])

    def test_envelope(self):
        q = self.rng.integers(512,65025,(1600,135),dtype=np.int32)
        q[:2] = 32768
        for seq in (q,np.repeat(q[:,[0]],135,axis=1)):
            a = replay._envelope(self.y,seq)
            b = envelope.measure(self.y,seq)
            np.testing.assert_allclose(a,b,atol=1e-9,rtol=0)

    def test_visits(self):
        laws = screen.all_fits(self.training,0)
        y = self.y
        s,r = [screen.fragment(y,laws,k) for k in (False,True)]
        np.testing.assert_array_equal(s["extra"],r["extra"])
        self.assertEqual(r["extra"].shape,(8,1600,15))
        q = np.tile(r.pop("extra"),(2,1,1))
        cost = np.zeros((16,1,2,299,3))
        hashes = np.zeros((16,1,2,299),dtype="S64")
        for i,paths in enumerate(q):
            cost[i,0,:,284:] = screen.home.price(y,paths)
            hashes[i,0,:,284:] = screen.tags(paths)
        correct = ((q>=32768)==y[None,:,None]).cumsum(axis=1)[:,[199,799,1599]].transpose(0,2,1)
        changed = np.count_nonzero(q!=q[:,:,[7]],axis=1)
        r["support_member_tags"] = s["member_tags"]
        r["online_tag"] = np.stack((s["online_tag"],r["online_tag"]))
        a = dict(costs=cost,hashes=hashes,**{k:v[None] for k,v in r.items()},
                 correct=np.repeat(correct[:,None,None],2,axis=2),
                 changed=np.repeat(changed[:,None,None],2,axis=2))
        with patch.object(replay,"_ARCHIVE",a,create=True):
            for j in (0,1):
                self.assertEqual(replay._recipient((0,j,y,laws)),(8+j)*len(y))
            hashes[15,0,0,-1] = b"changed"
            with self.assertRaisesRegex(ValueError,"hashes"):
                replay._paired(y,q[-1],7,0,0)

    def test_retention(self):
        laws = screen.all_fits(self.training,1)[screen.KEEP]
        y = self.y[:31]
        q = screen.mixed(y,screen.net.members(y,laws))
        expected = screen.TARIFF[np.where(y[:,None],q,65536-q)-1].sum(axis=0)
        a = {"retention":expected[None,:,None,None]}
        with patch.object(replay,"_ARCHIVE",a,create=True):
            self.assertEqual(replay._retention((0,0,0,y,laws)),7)
            expected[2] += 1
            with self.assertRaisesRegex(ValueError,"retention"):
                replay._retention((0,0,0,y,laws))
