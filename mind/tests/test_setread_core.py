"""Synthetic invariants for the bounded causal example encoder and its optimizer."""
import unittest

import numpy as np
from scipy.special import expit,logsumexp

from judge import setread as net


def stream(n):
    return np.random.default_rng(272).integers(2,size=n)


def context(y,t,w):
    return np.array([2*y[t-lag]-1 if known else 0 for lag,known in
                     ((w,t>=w),(2*w,t>=2*w),(1,t%w>=1),(2,t%w>=2))])


class PrivateExamples(unittest.TestCase):
    def test_position_eviction_and_missingness(self):
        y = stream(636)
        for k in (4,32):
            x,past,labels,valid = net._examples(y,k)
            shuffled = net._examples(y,k,True)[2]
            for w in range(2,18):
                ticks = [0,1,w-1,w,w+2,k*w-1,k*w,k*w+1,len(y)-1]
                for t in ticks:
                    idx = 16*t+w-2
                    self.assertEqual(x[idx].tolist(),context(y,t,w).tolist())
                    visits = list(range(t-w,-1,-w))[:k]
                    old = [context(y,r,w).tolist() for r in visits]
                    self.assertEqual(valid[idx].sum(),len(visits))
                    self.assertEqual(past[idx,valid[idx]].tolist(),old)
                    signed = [2*y[u]-1 for u in visits]
                    self.assertEqual(labels[idx,valid[idx]].tolist(),signed)
                    self.assertEqual(shuffled[idx,valid[idx]].tolist(),signed[1:]+signed[:1])

    def test_permutation_invariance_and_mask(self):
        y = stream(157)
        x,rows,outcomes,valid = net._examples(y,32)
        expected = net._histogram(x,rows,outcomes,valid)
        # Masked padding cannot create examples or influence the outcome sum.
        rows[~valid] = -1
        outcomes[~valid] = 1
        perm = np.random.default_rng(91).permutation(32)
        new = net._histogram(x,rows[:,perm],outcomes[:,perm],valid[:,perm])
        for old,value in zip(expected,new,strict=True):
            np.testing.assert_array_equal(old,value)
        a = net.initial()
        np.testing.assert_array_equal(net._forward(expected,a)[0],net._forward(new,a)[0])

    def test_sums_against_unpooled_examples(self):
        y = stream(171)
        theta = net.initial()
        logits = net._forward(net._design(y),theta)[0].reshape(-1,16)
        controls = net.baselines(y)
        for t in (0,1,6,19,82,170):
            for w in range(2,18):
                query = context(y,t,w)
                prev = list(range(t-w,-1,-w))[:32]
                n = len(prev)
                keys = np.array([context(y,i,w) for i in prev]).reshape(n,4)
                signed = 2*y[prev]-1
                code = np.column_stack([np.ones(n),keys*query])
                h = np.tanh(code@theta[:40].reshape(5,8))
                A = h.sum(axis=0)/np.sqrt(max(n,1))
                C = np.tanh(signed@h/np.sqrt(max(n,1)))
                G = np.tanh(A@theta[40:104].reshape(8,8))
                base = np.log((y[prev].sum()+.5)/(n-y[prev].sum()+.5))
                z = base+C@theta[104:112]+(C*G)@theta[112:]
                self.assertAlmostEqual(z,logits[t,w-2],places=13)
                d = (keys!=query).sum(axis=1)
                for i,weights in enumerate((4.**(-d),d==0,np.ones(n))):
                    p = (.5+weights@y[prev])/(1+weights.sum())
                    self.assertEqual(controls[t,i,w-2],np.clip(np.floor(65536*p+.5),512,65024))

    def test_complement_and_self_exclusion(self):
        y = stream(190)
        model = net.quantize(net.initial())[None]
        later = y.copy()
        later[113:] ^= 1
        for mode in net.MODES:
            issued = net.members(y,model,mode)
            self.assertTrue((issued[:2]==32768).all())
            np.testing.assert_array_equal(issued[:114],net.members(later,model,mode)[:114])
            z = net._forward(net._design(y,mode),net.initial(),mode)[0]
            reverse = net._forward(net._design(1-y,mode),net.initial(),mode)[0]
            np.testing.assert_allclose(z,-reverse,atol=1e-14,rtol=0)
        np.testing.assert_array_equal(net.baselines(y)[:114],net.baselines(later)[:114])

    def test_controls_and_bounded_resume(self):
        y = stream(808)
        model = net.quantize(net.initial()*2)[None]
        paths = [net.members(y,model,mode) for mode in net.MODES]
        self.assertEqual(len(set(v.tobytes() for v in paths)),len(paths))
        zero = np.zeros((1,120),dtype=np.int16)
        np.testing.assert_array_equal(net.members(y,zero)[:,0],net.baselines(y)[:,2])
        q = net.members(y,np.concatenate((zero,model)),wake=648)
        self.assertEqual(q.dtype,np.int32)
        np.testing.assert_array_equal(q[:,1:],paths[0])
        # Even a different inaccessible prefix cannot change resumed forecasts.
        other = y.copy()
        other[:648-34*17] ^= 1
        np.testing.assert_array_equal(net.members(other,model)[648:],paths[0][648:])


class SetTraining(unittest.TestCase):
    def test_every_derivative(self):
        y = stream(95)
        a = net.initial()+np.linspace(-.08,.05,120)
        data = net._design(y)
        for additive in (False,True):
            loss,grad = net.objective(y,a,additive)
            def value(theta):
                b = theta.copy()
                if additive:
                    b[112:] = 0.
                z = net._forward(data,b)[0].reshape(len(y),16)
                p = expit(z*(2*y[:,None]-1))
                return (np.log(16)-logsumexp(np.log(p).sum(axis=0)))/len(y)
            self.assertAlmostEqual(value(a),loss,places=13)
            eps = 1e-5
            numerical = [(value(a+h)-value(a-h))/(2*eps) for h in np.eye(120)*eps]
            np.testing.assert_allclose(grad,numerical,atol=4e-10,rtol=0)
            if additive:
                self.assertTrue((grad[40:104]==0).all())
                self.assertTrue((grad[112:]==0).all())

    def test_fitting_and_quantized_means(self):
        y = stream(145)
        full,loss = net.fit(y)
        additive,paired = net.fit(y,additive=True)
        self.assertEqual(full.dtype,np.int16)
        self.assertEqual(loss.shape,(13,))
        self.assertTrue(np.isfinite(paired).all())
        self.assertTrue((additive[112:]==0).all())
        self.assertFalse(np.array_equal(full,additive))
        first = net.initial()
        _,g = net.objective(y,first)
        expected = net.quantize(first-.04*g/(np.abs(g)+1e-8))
        np.testing.assert_array_equal(net.fit(y,steps=1)[0],expected)
        rows = np.tile(np.array([-4,-3,0,1],dtype=np.int16),(60,1)).reshape(120,2).T
        np.testing.assert_array_equal(net.average(rows),rows[1])
        np.testing.assert_array_equal(net.quantize(np.full(120,-1.5/4096)),-1)

    def test_scratch_prefixes_and_optimizer_memory(self):
        y = stream(553)
        q,updates = net.scratch(y)
        self.assertEqual(updates.shape,(2,2,120))
        initial = net.quantize(net.initial())[None]
        np.testing.assert_array_equal(q[:256],np.repeat(net.members(y[:256],initial),2,axis=1))
        np.testing.assert_array_equal(updates[0,0],net.fit(y[:256])[0])
        np.testing.assert_array_equal(updates[1,0],net.fit(y[:256],steps=1)[0])
        np.testing.assert_array_equal(updates[0,1],net.fit(y[:512])[0])
        self.assertFalse(np.array_equal(updates[1,1],net.fit(y[:512],steps=1)[0]))
        np.testing.assert_array_equal(q[512:],net.members(y,updates[:,1])[512:])
        later = y.copy()
        later[512:] ^= 1
        changed,weights = net.scratch(later)
        np.testing.assert_array_equal(updates,weights)
        np.testing.assert_array_equal(q[:513],changed[:513])
        self.assertEqual(net.scratch(y[:128])[1].shape,(2,0,120))

    def test_reject_malformed_values(self):
        m = net.quantize(net.initial())[None]
        y = stream(32)
        for a in (m.astype(float),m[:,:-1],m[:0],m*10):
            with self.assertRaises(ValueError):
                net.members(y,a)
        for theta in (np.full(120,np.nan),np.ones(119),np.full(120,2.1)):
            with self.assertRaises(ValueError):
                net.objective(y,theta)
        for bad in (np.zeros(1601),np.array([2]),np.array([np.nan]),np.empty(0)):
            with self.assertRaises(ValueError):
                net.fit(bad)
        with self.assertRaises(ValueError):
            net.members(y,m,"unknown")
        with self.assertRaises(ValueError):
            net.members(y,m,wake=32)
        with self.assertRaises(ValueError):
            net.fit(y,steps=13)
