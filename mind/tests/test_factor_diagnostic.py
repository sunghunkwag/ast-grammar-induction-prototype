"""Synthetic checks on graph lower bounds and exact arithmetic in paired comparisons."""
from fractions import Fraction
import math
import unittest

import numpy as np

from factor import certificate,diagnostic as d,screen
from judge import factor as net
from judge.cycle import LOSS


def bits(n,seed=531):
    return np.random.default_rng(seed).integers(0,2,n,dtype=np.uint8)


class Bounds(unittest.TestCase):
    def test_node_logs_and_chords(self):
        for k in range(1,64):
            p = math.log2(64/k)
            self.assertLessEqual(d.K[k]/4096,p)
            self.assertLess(p,(1+d.K[k])/4096)
        for w in range(2,9):
            c = (65537**w-65536**w)/65536**w
            for u in range(1,6*w+1):
                x = np.linspace(0,u,101)
                gap = -np.log2(2**(-x)+c)+1/4096-x*d.slope(w,u)/(256*u)
                self.assertTrue((gap>0).all())

    def test_all_graph_lower_limit(self):
        for y in (bits(213),np.tile([0,1,1,0],55),np.zeros(223,np.uint8)):
            b = d.bounds(y)
            np.testing.assert_array_equal(b,certificate.bounds(y))
            # One fit minimizes on the query itself. The same bound covers it.
            stats = np.stack([net.train(z) for z in (y,bits(512,41),bits(512,28))])
            maps = np.concatenate([net.fit(stats,mode) for mode in ("factor","reverse","ordered")])
            q = net.members(y,maps)
            actual = LOSS[np.where(y[:,None,None],q,65536-q)].sum(axis=0)
            self.assertTrue((actual>=b[:,3]/4096).all())

    def test_price_index(self):
        t = np.stack([net.train(bits(180,i)) for i in range(8)])
        graphs = np.stack([net.fit(t,m) for m in ("factor","ordered","forest")],axis=1)
        price = d.prices(t,graphs)
        for i,j,r in np.ndindex(8,3,7):
            w = r+2
            s = 0
            for h,m in enumerate(graphs[i,j,r,:w]):
                choices = [a for a in range(1<<w) if a.bit_count()<=2 and not (a>>h)&1]
                s += t[i,r,h,choices.index(m)]
            self.assertEqual(s,price[i,j,r])

    def test_guard(self):
        b = np.full((9,7,4),700*4096,dtype=np.int64)
        self.assertEqual(d.floors(b)[0,3],Fraction(15*700,16)-Fraction(1600,32768)-Fraction(1,10**6))
        a = dict(costs=np.full((16,9,2,351,3),780.),trace=np.full((9,136,3),800.))
        stats = d.ceiling(b,a)
        self.assertTrue(all(stats["below"]))
        b[8] -= 800
        a["costs"][:,8,1,:,2] += 260
        stats = d.ceiling(b,a)
        self.assertFalse(stats["below"][0])
        self.assertTrue(stats["below"][-1])
        b[0,0,3] += 1
        with self.assertRaises(ValueError):
            d.floors(b)

    def test_exact_paired_rates(self):
        q = np.full((9,8,3,7),510,dtype=np.int64)
        q[:,:,1] += 1
        a = dict(costs=np.full((16,9,2,351,3),813.))
        a["costs"][:,:,1,347,2] += 1
        rates = d.measures(dict(prices=q,train=8*q),a)
        self.assertEqual(rates.shape,(9,8,2,3))
        self.assertEqual(rates[0,0,0,2],Fraction(1,1600))
        self.assertTrue((rates[:,:,0]>0).all())
        self.assertTrue((rates[:,:,1]==0).all())

    def test_synthetic_receipt(self):
        t = np.stack([net.train(bits(1024,i)) for i in range(8)])
        a = dict(training=np.broadcast_to(t,(9,*t.shape)),
                 costs=np.full((16,9,2,351,3),1540.),trace=np.full((9,136,3),1700.))
        g,s,e = d.history(a,0)
        cell = dict(train=s,edges=e,**d.measure(bits(1600),g))
        data = {k:np.stack([v]*9) for k,v in cell.items()}
        obs = dict(cells={k:v.tolist() for k,v in data.items()},cpu_s=1.,elapsed_s=1.,
                   analysis=d.analyze(data,a))
        self.assertFalse(obs["analysis"]["joint"])
        self.assertIn("252 integer prices",d.render(obs,a))
        data["edges"][0,0,0,0] += 1
        with self.assertRaises(ValueError):
            d.analyze(data,a)
