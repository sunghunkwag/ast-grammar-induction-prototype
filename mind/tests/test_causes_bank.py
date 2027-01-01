"""Synthetic chronological cross-checks for the noisy OR forecasts."""
from math import prod, sqrt
import unittest

import numpy as np

from judge import causes


def wire(p):
    return max(1,min(65535,int(p*65536+.5)))


def literal(y,s,stage=None,mode="soft"):
    """Score bit by bit, updating the four posterior masses after every bit."""
    prev = [0]*s
    positive = [[.25]*s,[1.5]*s]
    mass = [2.,2.]
    enabled = [.5]
    attempts = [2.]
    states = [(1,0),(1,1)]
    residuals = []
    output = []
    born = False
    proposal = None
    fixed = None
    for g,start in enumerate(range(0,len(y),s)):
        if stage==g:
            if g==0:
                pattern = [.75 if j%2==0 else .0625 for j in range(s)]
            else:
                def cross(i,j):
                    return sum(r[i]*r[j] for r in residuals)
                def affinity(pair):
                    i,j = pair
                    return cross(i,j)/sqrt((cross(i,i)+.25)*(cross(j,j)+.25))
                pairs = [(i,j) for i in range(s) for j in range(i+1,s)]
                i,j = max(pairs,key=affinity)
                z = affinity((i,j))*sqrt(g)
                pattern = [.75 if k in (i,j) or cross(k,i)+cross(k,j)>0 else .0625
                           for k in range(s)]
                proposal = (int(z>=1)+int(z>=2),pattern.copy())
                if mode=="fixed":
                    fixed = np.random.Generator(np.random.PCG64(79000+s)).permutation(pattern).tolist()
                    pattern = fixed
            positive.append([2*p for p in pattern])
            mass.append(2.)
            enabled.append(.5)
            attempts.append(2.)
            states = [(1,0,0),(1,1,0),(1,0,1)]
            if mode in ("soft","fixed"):
                states.append((1,1,1))
            born = True
        prop = [[x/w for x in row] for row,w in zip(positive,mass,strict=True)]
        if fixed is not None:
            prop[2] = fixed
        activation = [x/w for x,w in zip(enabled,attempts,strict=True)]
        posterior = [prod(p if bit else 1-p for p,bit in zip(activation,z[1:],strict=True))
                     for z in states]
        q = [[1-prod(1-row[j] for bit,row in zip(z,prop,strict=True) if bit)
              for j in range(s)] for z in states]
        changes = []
        for j,b in enumerate(y[start:start+s]):
            predicted = sum(w*row[j] for w,row in zip(posterior,q,strict=True))/sum(posterior)
            output.append(wire(1-predicted if prev[j] else predicted))
            d = int(b)^prev[j]
            changes.append(d)
            posterior = [w*(row[j] if d else 1-row[j]) for w,row in zip(posterior,q,strict=True)]
            posterior = [x/sum(posterior) for x in posterior]
        if len(changes)<s:
            break
        if not born:
            residuals.append([d-sum(w*row[j] for w,row in zip(posterior,q,strict=True))
                              for j,d in enumerate(changes)])
        if born and mode=="hard":
            best = posterior.index(max(posterior))
            posterior = [int(k==best) for k in range(len(states))]
        for i in range(len(prop)):
            trial = sum(post for post,z in zip(posterior,states,strict=True) if z[i]) if i else 1.
            for j,d in enumerate(changes):
                if d:
                    positive[i][j] += sum(w*prop[i][j]/likelihood[j] for w,z,likelihood
                                          in zip(posterior,states,q,strict=True) if z[i])
            mass[i] += trial
            if i:
                attempts[i-1] += 1
                enabled[i-1] += trial
        prev = [int(b) for b in y[start:start+s]]
    return output,proposal


class Causes(unittest.TestCase):
    def test_chronological_predictions_all_modes(self):
        for s in (2,7,17):
            y = np.random.default_rng(103+s).integers(2,size=68*s-1)
            codes,bins,stats = causes.width(y,s)
            np.testing.assert_array_equal(codes[:,0],literal(y,s)[0])
            np.testing.assert_array_equal(codes[:,18],literal(y,s,0)[0])
            for i,g in enumerate(causes.STAGES):
                for j,mode in enumerate(("soft","fixed","exclusive","hard")):
                    expected,proposal = literal(y,s,g,mode)
                    np.testing.assert_array_equal(codes[:,4*j+i+1],expected)
                    self.assertEqual(bins[i],proposal[0])
                    self.assertEqual(stats[i,0],proposal[1].count(.75))
                self.assertTrue(0<=stats[i,1]<=stats[i,0]<=s)

    def test_future_observations_and_birth_boundaries(self):
        y = np.random.default_rng(121).integers(2,size=759)
        original,bins,stats = causes.width(y,11)
        for g in causes.STAGES:
            boundary = g*11
            before,b0,s0 = causes.width(y[:boundary],11)
            index = causes.STAGES.index(g)
            np.testing.assert_array_equal(before,original[:boundary])
            np.testing.assert_array_equal(b0[index:],3)
            np.testing.assert_array_equal(s0[index:],0)
            variants = 1+index+4*np.arange(4)
            np.testing.assert_array_equal(before[:,variants],np.repeat(before[:,:1],4,axis=1))
            other = y.copy()
            other[boundary:] ^= 1
            trial,b1,s1 = causes.width(other,11)
            np.testing.assert_array_equal(trial[:boundary+1],original[:boundary+1])
            np.testing.assert_array_equal(b1[:index+1],bins[:index+1])
            np.testing.assert_array_equal(s1[:index+1],stats[:index+1])
            self.assertTrue(np.any(trial[boundary+1:]!=original[boundary+1:]))

    def test_label_permutation_symmetry_and_em(self):
        rng = np.random.default_rng(14)
        p = rng.uniform(.01,.99,(3,9,11))
        activation = rng.uniform(.01,.99,(2,9))
        change = rng.integers(2,size=11)
        prev = rng.integers(2,size=11)
        exclusive = np.arange(9)>4
        hard = np.array([6,7,8])
        z = [0,2,1,3]
        w,q,r = causes._inference(change,prev,p,activation,exclusive)
        a,b,c = causes._inference(change,prev,p[[0,2,1]],activation[::-1],exclusive)
        np.testing.assert_array_equal(w,a)
        np.testing.assert_array_equal(q,b[z])
        np.testing.assert_array_equal(r,c[z])
        np.testing.assert_allclose(r.sum(axis=0),1)
        np.testing.assert_array_equal(r[3,exclusive],0)
        delta,trials = causes._update(change,p,q,r,hard)
        d,t = causes._update(change,p[[0,2,1]],b,c,hard)
        np.testing.assert_array_equal(delta,d[[0,2,1]])
        np.testing.assert_array_equal(trials,t[[0,2,1]])
        self.assertTrue(np.all((delta>=0)&(delta<=trials[:,:,None]+1e-14)))
        np.testing.assert_array_equal(delta[:,:,change==0],0)
        self.assertTrue(np.all(np.isin(trials[:,hard],[0,1])))

    def test_identical_factors_and_ties(self):
        pattern = np.full((3,1,2),.75)
        _,q,posterior = causes._inference([1,0],[0,1],pattern,np.full((2,1),.5),[True])
        np.testing.assert_array_equal(q[1],q[2])
        np.testing.assert_array_equal(posterior[1],posterior[2])
        _,trials = causes._update(np.array([1,0]),pattern,q,np.array([[0.],[.5],[.5],[0.]]),[0])
        np.testing.assert_array_equal(trials[:,0],[1,1,0])
        z,proposal = causes._proposal(np.zeros((16,5)))
        self.assertEqual(z,0)
        np.testing.assert_array_equal(proposal,[.75,.75,.0625,.0625,.0625])

    def test_shared_training_paths_and_no_cause(self):
        y = np.random.default_rng(75).integers(2,size=290)
        a,b,c = causes.bank(y)
        x,t,u = causes.bank(y,True)
        np.testing.assert_array_equal(x,a[:,:,:5])
        np.testing.assert_array_equal(b,t)
        np.testing.assert_array_equal(c,u)
        self.assertEqual(a.shape,(290,32,19))
        self.assertEqual((a.dtype,b.dtype,c.dtype),(np.int32,np.int8,np.int32))
        for i,s in enumerate(causes.WIDTHS):
            ones = [0]*s
            for tick,bit in enumerate(y):
                g,j = divmod(tick,s)
                previous = int(y[tick-s]) if g else 0
                raw = g-ones[j] if previous else ones[j]
                self.assertEqual(a[tick,i,17],wire((raw+.5)/(g+1)))
                ones[j] += int(bit)^previous
            for j,g in enumerate(causes.STAGES):
                self.assertEqual(b[i,j]==3,g*s>=len(y))
                if b[i,j]==3:
                    np.testing.assert_array_equal(a[:,i,1+j],a[:,i,0])

    def test_invalid_inputs_and_full_length(self):
        for y in ([],[1,2],[.4],[np.nan],np.zeros(1601),np.ones((2,3))):
            with self.assertRaises(ValueError):
                causes.bank(y)
        for s in (1,34):
            with self.assertRaises(ValueError):
                causes.width([1,0],s)
        for s in (2,33):
            y = np.zeros(1600,dtype=np.uint8)
            y[-s:] = 1
            with np.errstate(all="raise"):
                paths,_,_ = causes.width(y,s)
            self.assertTrue(np.all((paths>=1)&(paths<=65535)))
            self.assertEqual(paths[0,0],18944)
            self.assertEqual(paths[0,17],32768)
