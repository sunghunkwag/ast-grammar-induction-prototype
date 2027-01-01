"""Synthetic reference parser with literal strings and exhaustive past positions."""
from collections import Counter,defaultdict
import unittest

import numpy as np

from judge.phrases import bank


def _past(history,context):
    return [int(history[i]) for i in range(len(context),len(history))
            if history[i-len(context):i]==context]


def _rate(series):
    return (sum(series)+.5)/(len(series)+1)


def _mix(series,short):
    return (sum(series)+2*short)/(len(series)+2)


def _literal(bits,mask):
    history = u = v = ""
    dictionary = {""}
    counts = Counter()
    outcomes = defaultdict(list)
    pairs = defaultdict(list)
    ends,used,rows = [],[],[]
    for bit in bits:
        if u:
            used.append(u)
        low = _rate(outcomes[u])
        high = _mix(pairs[v,u],low)
        raw = _mix(_past(history,v+u),_rate(_past(history,u)))
        rows.append((high,low,raw))
        outcomes[u].append(bit)
        pairs[v,u].append(bit)
        history += str(bit)
        u += str(bit)
        counts[u] += 1
        if u in dictionary:
            continue
        ends.append((len(history),len(u)))
        index = 2*int(counts[u]>=2) + 2*int(counts[u]>=4) + int(abs(high-low)>=1/8)
        if len(u)<12 and len(dictionary)<=128 and (mask>>index)%2:
            dictionary.add(u)
        v,u = u,""
    return np.asarray(rows),[len(dictionary)-1,len(set(used)),len(used),len(ends),
                             max(length for _,length in ends),sum(t%8==0 for t,_ in ends)]


class PhraseBank(unittest.TestCase):
    def test_literal_admissions_and_length_matched_controls(self):
        y = np.random.default_rng(108).integers(2,size=93).tolist()
        p1,p0,shadow,suffix,stats = bank(y)
        self.assertEqual(stats.dtype,np.int64)
        self.assertEqual(stats.shape,(64,6))
        for a in (p1,p0,shadow):
            self.assertEqual(a.shape,(93,64))
            self.assertEqual(a.dtype,np.float64)
        for mask in range(64):
            ref,counters = _literal(y,mask)
            values = np.column_stack([p1[:,mask],p0[:,mask],shadow[:,mask]])
            np.testing.assert_array_equal(values,ref)
            np.testing.assert_array_equal(stats[mask],counters)
        self.assertTrue(np.any(shadow[:,63]!=p1[:,63]))
        np.testing.assert_array_equal(shadow[:,0],p1[:,0])

    def test_suffix_counts_at_every_depth(self):
        y = np.random.default_rng(167).integers(2,size=100).tolist()
        suffix = bank(y)[3]
        self.assertEqual(suffix.shape,(100,4))
        hist = ""
        for tick,bit in enumerate(y):
            controls = []
            for d in (2,5,8):
                padded = "0"*d+hist
                controls.append(_rate(_past(padded,padded[-d:])))
            p = _rate(_past(hist,""))
            for depth in range(1,min(tick,24)+1):
                p = _mix(_past(hist,hist[-depth:]),p)
            np.testing.assert_array_equal(suffix[tick],controls+[p])
            hist += str(bit)

    def test_thresholds_and_terminal_prefix(self):
        for mask,k in ((63,1),(60,2),(48,4)):
            seed = np.zeros(k,dtype=np.int64)
            np.testing.assert_array_equal(bank(seed)[4][mask],[1,0,0,k,1,0])
            # Append one matched extension ending the stream, then a prediction
            # from that extension. Reuse is counted only in the second case.
            a = bank(np.zeros(k+1))[4][mask]
            b = bank(np.zeros(k+2))[4][mask]
            np.testing.assert_array_equal(a,[1,0,0,k,1,0])
            self.assertEqual(tuple(b[1:]),(1,1,k+1,2,0))

    def test_caps_and_recurrence(self):
        rng = np.random.default_rng(5)
        y = rng.integers(2,size=1600)
        stats = bank(y)[4]
        np.testing.assert_array_equal(stats[0],[0,0,0,1600,1,200])
        self.assertEqual(stats[63,0],128)
        self.assertTrue((stats[:,1]<=stats[:,0]).all())
        self.assertTrue((stats[:,0]<=128).all())
        zeros = bank(np.zeros(1600))[4][63]
        # Initial lengths 1..11 consume 66 bits. Every later phrase takes 12.
        self.assertEqual(tuple(zeros[:2]),(11,11))
        self.assertEqual(zeros[3],11+(1600-66)//12)
        self.assertEqual(zeros[4],12)

    def test_hidden_current_and_future_bits(self):
        y = np.random.default_rng(82).integers(2,size=311)
        original = bank(y)
        for t in (0,1,57,210,310):
            changed = y.copy()
            changed[t:] ^= 1
            other = bank(changed)
            for a,b in zip(original[:4],other[:4]):
                np.testing.assert_array_equal(a[:t+1],b[:t+1])

    def test_invalid(self):
        for bad in ([],np.zeros(1601),[3],[.5],["0"],[[0]],[np.nan],0):
            with self.assertRaises(ValueError):
                bank(bad)
