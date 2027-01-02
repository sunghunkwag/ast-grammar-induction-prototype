"""Synthetic scalar comparisons against the streaming eight-target projection probe."""
from fractions import Fraction
import unittest

import numpy as np

from horizon import direct,queued


def bits(n):
    return np.random.default_rng(4310).integers(0,2,n,dtype=np.uint8)


def scalar(y,w):
    z = [int(b)^int(y[t-w] if t>=w else 0) for t,b in enumerate(y)]
    result = []
    def price(p):
        return min(65024,max(512,int(p*65536+Fraction(1,2))))
    for t in range(33,len(y)-7):
        rows = [r for r in range(33,t-7) if (t-r)%w==0]
        matching = [r for r in rows if z[r-4:r]==z[t-4:t]]
        pos,axis = [],[]
        for h in range(8):
            prior = Fraction(2*sum(z[r+h] for r in rows)+1,2*(len(rows)+1))
            cond = (sum(z[r+h] for r in matching)+2*prior)/(len(matching)+2)
            pos.append(price(prior))
            axis.append(price(cond))
        result.append([axis,pos])
    return result


class QueuedProbe(unittest.TestCase):
    def test_first_usable_label(self):
        maps = direct.axis()[None]
        self.assertEqual(queued.forecast(bits(40),maps).shape,(0,2,16,8))
        q = queued.forecast(np.zeros(51,dtype=np.uint8),maps)
        self.assertEqual(q.dtype,np.dtype(np.int32))
        self.assertTrue((q[:8]==32768).all())
        # Tick 41 can see the row enrolled at 33, which is aligned for
        # widths 2, 4 and 8. Axis adds a single visit to the smoothed prior.
        for w in range(2,18):
            aligned = 8%w==0
            self.assertTrue((q[8,1,w-2]==(16384 if aligned else 32768)).all())
            self.assertTrue((q[8,0,w-2]==(10923 if aligned else 32768)).all())

    def test_delayed_counts_all_widths(self):
        y = bits(120)
        q = queued.forecast(y,direct.axis()[None])
        for w in range(2,18):
            np.testing.assert_array_equal(q[:,:,w-2],scalar(y,w))

    def test_no_hidden_suffix(self):
        y = bits(105)
        maps = np.stack([direct.random_map(),direct.axis()])
        q = queued.forecast(y,maps)
        for t in (33,39,40,41,57,90):
            z = y.copy()
            z[t:] ^= 1
            np.testing.assert_array_equal(q[:t-32],queued.forecast(z,maps)[:t-32])

    def test_pending_state(self):
        maps = np.stack([direct.axis(),direct.random_map()])
        y = bits(93)
        state = queued._Private(maps)
        for t in range(56):
            if t>=33:
                state.issue()
            state.reveal(int(y[t]))
        restored = queued._Private.restore(maps,state.save())
        self.assertEqual(len(restored.queue),7)
        for tick,_,row in restored.queue:
            for w in range(2,18):
                observed = y[tick:56]^y[tick-w:56-w]
                np.testing.assert_array_equal(row[w-2,:56-tick],observed)
            self.assertFalse(row[:,56-tick:].any())
        np.testing.assert_array_equal(state.total,restored.total)
        np.testing.assert_array_equal(state.count,restored.count)
        np.testing.assert_array_equal(state.issue(),restored.issue())

    def test_wake(self):
        y = bits(741)
        maps = np.stack([direct.random_map(),direct.axis()])
        q = queued.forecast(y,maps)
        np.testing.assert_array_equal(q,queued.forecast(y,maps,wake=648))
        tiny = y[:61]
        for t in (16,34,56):
            np.testing.assert_array_equal(queued.forecast(tiny,maps),queued.forecast(tiny,maps,wake=t))

    def test_projection_order(self):
        y = bits(107)
        maps = np.stack([direct.axis(),direct.random_map()])
        a = queued.forecast(y,maps)
        b = queued.forecast(y,maps[::-1])
        np.testing.assert_array_equal(a,b[:,[1,0,2]])
        self.assertTrue((a[:,0]!=a[:,1]).any())

    def test_reject_invalid(self):
        maps = direct.axis()[None]
        with self.assertRaises(ValueError):
            queued.forecast(bits(39),maps)
        with self.assertRaises(ValueError):
            queued.forecast(bits(65),maps,wake=65)
        with self.assertRaises(ValueError):
            queued.forecast(bits(100),maps[:,:3])
