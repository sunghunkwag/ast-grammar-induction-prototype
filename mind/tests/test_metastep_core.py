"""Causal synthetic checks for the learned recurrent private optimizer."""
import unittest

import numpy as np
from scipy.special import expit,logsumexp

from judge import featurefit,metastep as net


A = np.array([.2,-.13,-.8,.73,.21,.56,-.11,.72])


def stream(n):
    return np.random.default_rng(234).integers(0,2,n)


def frozen_update_loss(y,a,perturbed):
    """Rescore each next visit perturbing only its single preceding update."""
    ids,f = net._design(y)
    z,m,b = np.zeros((152,13)),np.zeros((152,13)),np.zeros((152,1))
    shadow = z.copy()
    terms = np.zeros(16)
    for i,x,bit in zip(ids,f,y,strict=True):
        terms += np.logaddexp(0.,(1-2*bit)*(shadow[i]*x).sum(axis=1))
        e = bit-expit((z[i]*x).sum(axis=1,keepdims=True))
        g,d = x*e,4*e**2-1
        h = m[i]
        basis = np.stack(np.broadcast_arrays(1.,d,b[i],g**2,g*h,h**2),axis=-1)

        def update(theta):
            step = np.exp(1.5*np.tanh(basis@theta[:6]))
            return z[i]+(step*g+np.tanh(theta[6])*h)/8

        shadow[i] = update(perturbed)
        z[i] = update(a)
        m[i] = expit(a[7])*h+expit(-a[7])*g
        b[i] = (3*b[i]+d)/4
    return (np.log(16.)-logsumexp(-terms))/len(y)


class PrivateUpdate(unittest.TestCase):
    def test_gradient_including_gate(self):
        y = stream(99)
        eps = 2e-6
        for k in range(4):
            _,g = net.objective(y,A,k)
            slope = [(net.objective(y,A+u,k)[0]-net.objective(y,A-u,k)[0])/(2*eps)
                     for u in np.eye(8)*eps]
            np.testing.assert_allclose(g,slope,atol=1e-9,rtol=0)
            if k<2:
                self.assertGreater(abs(g[7]),1.e-5)
            else:
                self.assertFalse(g[[2,4,5,6,7]].any())

    def test_exact_truncation_depth(self):
        y = stream(49)
        loss,g = net.objective(y,A,4)
        full,h = net.objective(y,A,0)
        self.assertEqual(loss,full)
        self.assertAlmostEqual(loss,frozen_update_loss(y,A,A),places=14)
        eps = 2.e-6
        slope = [(frozen_update_loss(y,A,A+u)-frozen_update_loss(y,A,A-u))/(2*eps)
                 for u in np.eye(8)*eps]
        np.testing.assert_allclose(g,slope,atol=1.e-9,rtol=0)
        self.assertEqual(g[7],0.)
        self.assertGreater(abs(h[7]),1.e-6)
        # No position can influence a later prediction in the first two ticks.
        for k in range(5):
            self.assertFalse(net.objective(y[:2],A,k)[1].any())

    def test_ideal_causal_mixture(self):
        y = stream(127)
        loc,features = net._design(y)
        # Explicit forward mixture updates probabilities after pricing a bit.
        m = np.ones(16)/16
        total = 0.
        z = np.zeros((152,13))
        for i,x,bit in zip(loc,features,y,strict=True):
            p = expit((z[i]*x).sum(axis=1))
            realized = p if bit else 1-p
            total -= np.log(m@realized)
            m *= realized
            m /= m.sum()
            z[i] += (bit-p)[:,None]*x/8
        self.assertAlmostEqual(total/len(y),net.objective(y,np.zeros(8))[0],places=14)

    def test_replay_boundary_and_suffix(self):
        y = stream(231)
        maps = np.rint(4096*np.stack((A,-A))).astype(np.int16)
        later = y.copy()
        later[131:] ^= 1
        seen = set()
        for mode in net._MODES:
            q = net.members(y,maps,mode)
            seen.add(q.tobytes())
            self.assertEqual(q.dtype,np.int32)
            self.assertEqual(q.shape,(len(y),2,16))
            np.testing.assert_array_equal(q,net.members(y,maps,mode,wake=131))
            np.testing.assert_array_equal(q[:132],net.members(later,maps,mode)[:132])
            np.testing.assert_array_equal(q[:,1],net.members(y,maps[1:],mode)[:,0])
        self.assertEqual(len(seen),5)

    def test_slot_isolation(self):
        y = stream(62)
        loc,f = net._design(y)
        def altered(change):
            state = tuple(np.zeros((152,1,d)) for d in (13,13,1))
            state[0][0,0,:] = change
            state[1][0,0,:] = change
            state[2][0,0,:] = change
            return net._advance(y,loc,f,A[:,None,None],"standard",state)[:,0]
        changed = altered(0)!=altered(1)
        self.assertTrue(changed.any())
        self.assertFalse(changed[loc!=0].any())

    def test_zero_optimizer_matches_original(self):
        y = stream(1600)
        initial = (4096*featurefit.initial()).astype(np.int16)[None]
        reference = featurefit.members(y,initial)
        fixed = net.members(y,np.zeros((1,8),dtype=np.int16),wake=648)
        np.testing.assert_array_equal(reference,fixed)

    def test_training_and_quantization(self):
        y = stream(79)
        rows = []
        for k in range(5):
            a,loss = net.fit(y,k)
            self.assertEqual(loss.shape,(5,))
            self.assertEqual(a.dtype,np.int16)
            np.testing.assert_array_equal(net.fit(y,k,steps=1)[1],loss[:2])
            if k in (2,3):
                self.assertFalse(a[[2,4,5,6,7]].any())
            rows.append(a.tobytes())
        self.assertEqual(len(set(rows)),5)
        ties = np.tile(np.array([-3,-2,-1,0],dtype=np.int16),2)
        np.testing.assert_array_equal(net.average(np.stack((ties,ties+1))),ties+1)

    def test_input_rejections(self):
        maps = np.zeros((1,8),dtype=np.int16)
        for bad in ([],[1,-1],[np.nan],np.zeros(1601),np.zeros((8,1))):
            with self.assertRaises(ValueError):
                net.members(bad,maps)
        for bad in (maps[0],maps[:,:7],maps[:0],maps.astype(float),maps-8193):
            with self.assertRaises(ValueError):
                net.members([1],bad)
        for kwargs in (dict(steps=5),dict(kind=-1),dict(steps=1.2)):
            with self.assertRaises(ValueError):
                net.fit([1],**kwargs)
        for kwargs in (dict(wake=1),dict(wake=-2),dict(mode="invalid")):
            with self.assertRaises(ValueError):
                net.members([1],maps,**kwargs)
        with self.assertRaises(ValueError):
            net.objective([1],np.full(8,np.inf))
