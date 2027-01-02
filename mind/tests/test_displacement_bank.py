import unittest

import numpy as np

from interleave.mix import mixture
from judge import displacement as model


def changes(a, b, w):
    d = (b - a) % (1 << w)
    if d >= 1 << (w-1):
        d -= 1 << w
    length = abs(d).bit_length()
    band = length if d >= 0 else w-1+length
    size = 1 if length in (0,w) else 1 << (length-1)
    return band, size, (length*4+w-1)//w


def branches(w, low, a, prefix, depth):
    mass = [[0]*(2*w) for _ in range(2)]
    for b in range(1 << w):
        if low:
            if b % (1 << depth) != prefix:
                continue
            bit = (b >> depth) & 1
        else:
            if (b >> (w-depth)) << (w-depth) != prefix:
                continue
            bit = (b >> (w-depth-1)) & 1
        band, size, _ = changes(a,b,w)
        mass[bit][band] += (1 << (w-2))//size
    return mass


def literal(y,w,low,trained=None):
    """Scalar disclosure loop. Enumerate every possible completion."""
    hits = np.zeros((5,2*w),dtype=np.uint16)
    q = []
    previous, prefix, context = None, 0, 0
    for t,bit in enumerate(y.tolist()):
        depth = t % w
        if previous is None:
            q.append(32768)
        else:
            counts = hits if trained is None else trained
            weights = [2*int(x)+1 for x in counts[context,:2*w]]
            masses = branches(w,low,previous,prefix,depth)
            zero,one = (sum(x*y for x,y in zip(side,weights,strict=True)) for side in masses)
            wire = (2*65536*one + one+zero)//(2*(one+zero))
            q.append(min(65535,max(1,wire)))
        prefix |= bit << (depth if low else w-1-depth)
        if depth == w-1:
            if previous is not None:
                band,_,next_context = changes(previous,prefix,w)
                hits[context,band] += 1
                context = next_context
            previous,prefix = prefix,0
    return q,hits


class DisplacementTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        rng = np.random.default_rng(649605)
        cls.y = rng.integers(2,size=271)
        cls.f = model.features(cls.y)
        cls.foreign = model.counts(rng.integers(2,size=1024))
        cls.local = model.counts(rng.integers(2,size=1024))
        cls.q = model.controls(cls.f,cls.foreign,cls.local,13)

    def test_exhaustive_all_prefixes(self):
        for w in range(2,7):
            for low in (False,True):
                for depth in range(w):
                    count = 1 << depth
                    a = np.repeat(np.arange(1<<w),count)
                    prefix = np.tile(np.arange(count),1<<w)
                    if not low:
                        prefix <<= w-depth
                    expected = [branches(w,low,x,p,depth)
                                for x,p in zip(a.tolist(),prefix.tolist(),strict=True)]
                    actual = model._masses(w,low,a,prefix,np.full(len(a),depth+1))
                    np.testing.assert_array_equal(actual,np.array(expected).transpose(1,0,2))

    def test_first_group_and_exact_history(self):
        hits = model.counts(self.y)
        self.assertEqual(hits.dtype,np.uint16)
        self.assertEqual(hits.shape,(32,5,34))
        q = model.members(self.f,self.foreign[None])
        self.assertEqual(q.shape,(len(self.y),1,32))
        self.assertEqual(q.dtype,np.int32)
        for w in range(2,18):
            for low in (False,True):
                m = 2*(w-2)+low
                self.assertEqual(int(hits[m].sum()),len(self.y)//w-1)
                self.assertFalse(hits[m,:,2*w:].any())
                self.assertTrue((q[:w,0,m]==32768).all())
                if w<=8:
                    expected,count = literal(self.y,w,low,self.foreign[m])
                    np.testing.assert_array_equal(hits[m,:,:2*w],count)
                    np.testing.assert_array_equal(q[:,0,m],expected)

    def test_flat_and_online_disclosures(self):
        from unittest.mock import patch
        with patch.object(model,"_mix",side_effect=lambda y,q:q) as mix:
            model.fixed(self.f)
            flat,online = [call.args[1] for call in mix.call_args_list]
        q = model.members(self.f,np.zeros_like(self.foreign)[None])
        np.testing.assert_array_equal(q[:,0],flat)
        for w in range(2,8):
            for low in (False,True):
                actual = online[:,2*(w-2)+low]
                expected,_ = literal(self.y,w,low)
                np.testing.assert_array_equal(actual,expected)

    def test_forecasts_do_not_depend_on_suffix(self):
        for t in (0,16,122,267):
            other = self.y.copy()
            other[t:] ^= 1
            q = model.controls(model.features(other),self.foreign,self.local,13)
            np.testing.assert_array_equal(q[:t+1],self.q[:t+1])
            short = model.controls(model.features(self.y[:t+1]),self.foreign,self.local,13)
            np.testing.assert_array_equal(short,self.q[:t+1])

    def test_interventions_and_repeated_paths(self):
        seed = 73
        f = self.foreign*2
        marginal = model.marginal(f)
        self.assertEqual(marginal.dtype,np.uint32)
        for c in range(5):
            np.testing.assert_array_equal(marginal[:,c],f.sum(axis=1))
        perm = np.random.default_rng(seed).permutation(5)
        shuffle = f[:,perm]
        unsigned = f.copy()
        for m in range(32):
            w = 2+m//2
            for j in range(1,w):
                midpoint = (f[m,:,j]+f[m,:,j+w-1])//2
                unsigned[m,:,j] = midpoint
                unsigned[m,:,j+w-1] = midpoint
        zero = np.repeat(f[:,:1],5,axis=1)
        batch = np.stack((self.local,marginal,f,shuffle,unsigned,zero))
        all_paths = model.paths(self.f,batch)
        q = model.controls(self.f,f,self.local,seed)
        np.testing.assert_array_equal(q[:,[2,3,4,5,6,9]],all_paths)
        members = model.members(self.f,f[None])[:,0]
        for i in range(2):
            branch = np.ascontiguousarray(members[:,i::2])
            np.testing.assert_array_equal(q[:,7+i],mixture(self.y,branch))
        self.assertTrue(all(np.any(q[:,j]!=q[:,4]) for j in (3,5,6,7,8,9)))
        np.testing.assert_array_equal(model.fixed(self.f),self.q[:,:2])
        cached = model.controls(self.f,self.foreign,self.local,13,cache=model.fixed(self.f))
        np.testing.assert_array_equal(cached,self.q)
        self.assertEqual(cached.dtype,np.int32)

    def test_large_counts_and_rounding(self):
        y = np.zeros(1600,dtype=np.int64)
        f = model.features(y)
        bank = np.zeros((1,32,5,34),dtype=np.uint32)
        bank[:,:,:,0] = 32768
        q = model.members(f,bank)
        self.assertTrue(((q>=1)&(q<=65535)).all())
        # Every second group has previous word zero. Repricing the
        # highest significance first bit checks scaling at width 17.
        for w in range(2,18):
            one = w
            den = 2*w+65536
            code = max(1,(65536*one+den//2)//den)
            self.assertEqual(q[w,0,2*(w-2)],code)
        masses = np.array([[131071,131069,1],[1,3,131071]],dtype=np.int64)
        np.testing.assert_array_equal(model._wire(masses),[1,2,65535])

    def test_invalid_inputs(self):
        for bad in ([],[-1],[2],[0]*1601,[[1,0]],["1"]):
            with self.assertRaises(ValueError):
                model.features(bad)
        for x in (self.foreign,self.foreign[None].astype(float),
                  -self.foreign[None].astype(int),np.zeros((137,32,5,34),dtype=int)):
            with self.assertRaises(ValueError):
                model.members(self.f,x)
