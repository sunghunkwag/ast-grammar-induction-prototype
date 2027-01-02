"""Synthetic checks of all update clocks, precision groups and controls."""
import unittest

import numpy as np

from interleave.mix import mixture
from judge import ridge


def reference(y,w,k,ablation=None):
    # Rebuild features by indexing completed words and looking back within
    # each current prefix. One action is held fixed at all positions.
    p = [8]*4 if k==0 else [1 if (k-1)&(2**g) else 64 for g in range(4)]
    diag = np.array([8,p[0],p[1],p[1],p[2],p[2],p[2],p[3],p[3],p[3]],dtype=float)
    A = np.tile(np.diag(diag),(w,1,1))
    b = np.zeros((w,10))
    paths = []
    bits = []
    for bit in y:
        r,j = divmod(len(bits),w)
        u = (j+1)%w if ablation==5 else j
        prev = 0 if r==0 or ablation==8 else bits[(r-1)*w+u]
        two = 0 if r<2 or ablation in (8,11) else bits[(r-2)*w+u]
        left = 0 if j==0 or ablation==7 else bits[-1]
        further = 0 if j<2 or ablation==7 else bits[-2]
        x = np.array([1,prev,two,prev*two,left,further,left*further,
                      prev*left,two*left,prev*further],dtype=float)
        if ablation==9:
            x[[3,6,7,8,9]] = 0
        # Full models use a direct solve. For Diagonal maintain precisions
        # rather than inverse matrices as in the batched implementation.
        if ablation==6:
            v = x/A[j].diagonal()
            z = b[j].copy()
        else:
            z,v = np.linalg.solve(A[j],np.stack((b[j],x),axis=1)).T
        denom = 1+x@v
        pred = (x@z)/(1 if ablation==12 else denom)
        paths.append(pred)
        target = 2*int(bit)-1
        bits.append(target)
        if ablation==6:
            b[j] = z+v*((target-z@x)/denom)
            precision = A[j].diagonal()
            A[j] = np.diag(precision*denom/(denom-x*v))
        else:
            A[j] += np.outer(x,x)
            b[j] += target*x
    return np.array(paths)


def codes(pred):
    return np.clip(np.floor(32768.*(1.+pred)+.5+.00001),512,65024).astype(np.int32)


class Bank(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        rng = np.random.default_rng(8331)
        cls.y = rng.integers(2,size=371)
        cls.f = ridge.features(cls.y)
        cls.fixed = ridge.fixed(cls.f)
        cls.laws = rng.integers(17,size=(3,152),dtype=np.uint8)
        cls.members = ridge.control_members(cls.f,cls.laws[:2],cls.laws[2],1,cache=cls.fixed)

    def test_direct_solves_all_actions(self):
        q,m = ridge.normal(self.y)
        self.assertEqual(q.shape,(371,16,17))
        self.assertEqual(q.dtype,np.int32)
        self.assertEqual(m.dtype,np.float64)
        np.testing.assert_array_equal(q,self.f["q"])
        for w in (2,9,17):
            for k in range(17):
                pred = reference(self.y,w,k)
                np.testing.assert_allclose(m[:,w-2,k],pred,atol=1e-8,rtol=0.)
                np.testing.assert_array_equal(q[:,w-2,k],codes(pred))

    def test_controls_and_position_indexing(self):
        for w in (3,16):
            offset = sum(range(2,w))
            for col in (0,2,4,5,6,7,8,9,10,11,12):
                law = self.laws[{2:2,10:1}.get(col,0)]
                actions = np.zeros(w,dtype=int) if col==0 else law[offset:offset+w]
                expected = np.zeros(len(self.y),dtype=np.int32)
                for k in set(actions):
                    path = codes(reference(self.y,w,int(k),col))
                    for j in np.flatnonzero(actions==k):
                        expected[j::w] = path[j::w]
                np.testing.assert_array_equal(self.members[:,col,w-2],expected)
        q = ridge.controls(self.f,self.laws[:2],self.laws[2],1)
        self.assertEqual(q.dtype,np.int32)
        np.testing.assert_array_equal(q,np.column_stack(
            [mixture(self.y,np.ascontiguousarray(p)) for p in self.members.transpose(1,0,2)]))

    def test_each_disclosure_and_historical_prices(self):
        charges = ridge.counts(self.y)
        self.assertEqual(charges.dtype,np.int64)
        index = 0
        for w in range(2,18):
            for j in range(w):
                path = self.f["q"][j::w,w-2].astype(np.int64)
                bits = self.y[j::w]
                paid = np.where(bits[:,None],path,65536-path)
                losses = np.floor((16.-np.log2(paid))*(1<<20)+.5).astype(np.int64)
                np.testing.assert_array_equal(charges[index],
                    losses[np.arange(j,len(self.y),w)>=256].sum(axis=0))
                running = np.zeros(17,dtype=np.int64)
                running[1:] = 1<<20
                for i,v in enumerate(losses):
                    self.assertEqual(self.members[j+w*i,1,w-2],path[i,running.argmin()])
                    running += v
                np.testing.assert_array_equal(self.members[j::w,3,w-2],mixture(bits,path.copy()))
                index += 1
        self.assertEqual(index,152)
        self.assertFalse(ridge.counts(self.y[:256]).any())

    def test_penalty_tie_and_shared_position(self):
        price = np.full((152,17),3*(1<<20),dtype=np.int64)
        price[0,1:3] -= 2*(1<<20)
        price[2:5,9] -= 2*(1<<20)
        price[2,11] = 0
        table = ridge.normalize(price)
        self.assertEqual(table.dtype,np.uint8)
        self.assertEqual(table[:5].tolist(),[1,0,11,9,9])
        self.assertEqual(ridge.normalize(price,volume=2)[:5].tolist(),[0,0,11,0,0])
        self.assertEqual(ridge.normalize(price,omit="position")[:5].tolist(),[0,0,9,9,9])
        self.assertFalse(ridge.normalize(price,volume=3).any())

    def test_causal_suffix_and_copy(self):
        y = np.tile(self.y,2)
        q,m = ridge.normal(y,wake=648)
        q2,m2 = ridge.normal(y)
        np.testing.assert_array_equal(q,q2)
        np.testing.assert_array_equal(m,m2)
        b = self.y.copy()
        b[165:] ^= 1
        f = ridge.features(b)
        other = ridge.control_members(f,self.laws[:2],self.laws[2],9)
        np.testing.assert_array_equal(self.members[:166],other[:166])
        self.assertTrue(np.any(self.members[166:]!=other[166:]))
        one = ridge.features([1])
        self.assertTrue(np.all(ridge.members(one,self.laws)==32768))

    def test_isolation_and_bank(self):
        q = ridge.members(self.f,self.laws)
        np.testing.assert_array_equal(q,self.members[:,[4,10,2]])
        revised = self.laws.copy()
        revised[0,:] = 0
        other = ridge.control_members(self.f,revised[:2],revised[2],1)
        np.testing.assert_array_equal(other[:,4],other[:,0])
        np.testing.assert_array_equal(other[:,:4],self.members[:,:4])
        np.testing.assert_array_equal(other[:,10],self.members[:,10])
        self.assertTrue((q>=512).all() and (q<=65024).all())

    def test_validation_and_invariants(self):
        for y in ([],[1,2],[[0]],np.zeros(1601)):
            with self.assertRaises(ValueError):
                ridge.normal(y)
        for volume,omit in ((0,None),(9,None),(1,"other")):
            with self.assertRaises(ValueError):
                ridge.normalize(np.zeros((152,17),dtype=int),volume=volume,omit=omit)
        for bank in (self.laws.astype(float),self.laws[:,:151],np.full_like(self.laws,17)):
            with self.assertRaises(ValueError):
                ridge.members(self.f,bank)
        for issue in ("leverage","asymmetry","nan"):
            state = ridge._initial(False)
            if issue=="leverage":
                state[1][0,0,0,0] = -5.
            elif issue=="asymmetry":
                state[1][0,0,2,5] = .1
            else:
                state[0][1,0,0] = np.nan
            with self.assertRaises(ArithmeticError):
                ridge._advance(state,ridge._locations(1),ridge._design(np.array([0]),""),[-1],False)
