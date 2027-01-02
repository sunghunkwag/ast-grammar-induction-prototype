"""Independent audit of event labels, capacity floors, timing and archived prices."""
import unittest
import numpy as np
from fractions import Fraction


from partial import analysis,capacity,diagnostic,events,replay
from test_partial_verify import blank


class Events(unittest.TestCase):
    def test_proposals_and_eviction(self):
        rng = np.random.default_rng(197)
        for w in (2,6,10):
            words = rng.integers(1<<w,size=150).tolist()
            stream = [int(b) for v in words for b in format(v,f"0{w}b")]
            labels = list(events.events(stream,w))
            self.assertEqual(len(labels),len(words))
            for i,y in enumerate(words):
                hit = False
                for j in range(max(1,i-128),i):
                    u,v,x = words[j-1],words[j],words[i-1]
                    hit |= (y^x==u^v or (y-x-v+u)%(1<<w)==0)
                self.assertEqual(labels[i],((i+1)*w,int(y in words[:i]),int(hit)))

    def test_partial_tail_and_windows(self):
        y = np.zeros(1600,dtype=int)
        bank = np.full((1600,13),32768)
        n,p,t = events.attribution(y,17,bank)
        self.assertEqual(n[0].sum(),11)
        self.assertEqual(n[1].sum(),83)
        self.assertEqual(n[0,0,0],1)
        self.assertEqual(n[0,1,0],1)
        self.assertEqual(n[:,1,1].sum(),92)
        np.testing.assert_array_equal(t,np.full(13,2))
        np.testing.assert_array_equal(p[...,0],n*17)
        bank[49,3] = 0
        with self.assertRaises(ValueError):
            events.attribution(y,17,bank)

    def test_frozen_terms(self):
        x = np.ones((9,8,4,13))
        self.assertTrue(all(row[-1] for row in analysis.checks([x]*3)))
        x[1:,:,0,10] = 0
        self.assertFalse(all(row[-1] for row in analysis.checks([x]*3)))
        x[:,:,0,10] = 1
        x[:,:,2,1] = 0
        self.assertTrue(all(row[-1] for row in analysis.checks([x]*3)))


class Capacity(unittest.TestCase):
    def test_wire_derivation(self):
        self.assertLess(Fraction(33,32)**20,2)
        self.assertLess(1600*np.log2(1+1/65536),.037)
        self.assertGreater(32768/800,40)

    def test_cell_action_minima(self):
        rng = np.random.default_rng(307)
        y = rng.integers(2,size=1600)
        laws = rng.integers(17,size=(1,16,36),dtype=np.uint8)
        paths = replay.replay(y,laws)
        grid,free = capacity.measure(y,paths)
        fixed = grid.sum(axis=1).min(axis=-1).sum(axis=-1)
        for i,w in enumerate(range(2,18)):
            codes = []
            for j in range(17):
                q = (paths['S'][:,i]*(16-j)+paths['L'][:,i]*j+8)//16
                paid = np.where(y==paths["anchor"][:,i],65536-q,q)
                codes.append(16-np.log2(paid))
            costs = np.stack(codes,axis=1)
            by_cell = np.stack([costs[paths['cell'][:,i]==j].sum(axis=0) for j in range(36)])
            self.assertAlmostEqual(by_cell.min(axis=1).sum(),fixed[i]/capacity.S,places=7)
            self.assertAlmostEqual(costs.min(axis=1).sum(),free[i]/capacity.S,places=7)
        evidence = dict(grid=np.stack([grid]*9),free=np.stack([free]*9))
        ideal,limits = capacity.limits(evidence,blank())
        self.assertTrue((ideal[:,0]>=ideal[:,1]).all() and (ideal[:,1]>=ideal[:,2]).all())
        for row in limits:
            self.assertTrue(all(low<=high for low,high in row))
        evidence["free"][0,0] = fixed[0]+1
        with self.assertRaises(ValueError):
            capacity.limits(evidence,blank())

    def test_public_reconciliation(self):
        # Uniform word codes, w=2. Every forecast and action has the same price.
        x = dict(support=np.full((9,8,16),1600.),widths=np.full((9,8),2),
                 counts=np.zeros((9,8,2,2,2),dtype=np.int64),prices=np.zeros((9,8,2,2,2,13)),
                 width_price=np.full((9,8,13),1600.),tail=np.zeros((9,8,13)),
                 free=np.full((9,16),1600*capacity.S),grid=np.zeros((9,16,3,36,17),dtype=np.int64),
                 checked=np.full((9,1),14400))
        x["counts"][:,:,:,0,0] = [100,700]
        x["prices"][:,:,:,0,0] = np.array([[200.],[1400.]])
        x["grid"][:,:,:,0] = np.diff(capacity.WINDOWS)[:,None]*capacity.S
        a = blank()
        diagnostic.validate(x,a)
        reports = analysis.reports(dict(cpu_s=10.,elapsed_s=10.),a,x)
        self.assertIn("missed",reports["EVENTS.md"])
        self.assertIn("below 2%",reports["CAPACITY.md"])
        x["prices"][0,2,0,0,0,3] += 1
        with self.assertRaisesRegex(ValueError,"Unbalanced"):
            diagnostic.validate(x,a)
