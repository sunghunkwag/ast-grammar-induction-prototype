"""Independent synthetic checks for the chronological rank reader."""
from copy import deepcopy
import unittest
from unittest.mock import patch

import numpy as np

from copula import replay
from judge import copula


def enumerate_prefix(w,low,history,prefix):
    """Construct a literal sequence of unit masses and count each compatible atom."""
    size = 1<<w
    unit = max(8,size//4)
    prior = 4*unit//size
    cap = unit*(4+len(history))//8
    pos = 0
    bins = [0]*8
    for x in range(size):
        s = f"{x:0{w}b}"
        keep = (s[::-1] if low else s).startswith(prefix)
        for _ in range(prior+history.count(x)*unit):
            if keep:
                bins[pos//cap] += 1
            pos += 1
    return bins


class RankReplay(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        rng = np.random.default_rng(67408)
        cls.y = rng.integers(2,size=1600)
        cls.tables = np.stack([copula.normalize(replay.counts(rng.integers(2,size=111)))
                               for _ in range(9)])

    def test_all_small_prefixes_and_repeated_values(self):
        for w in range(2,6):
            for low in (False,True):
                for x in range(1<<w):
                    reader = replay._Reader(w,low)
                    history = sorted([x,x,0,(1<<w)-1])
                    reader.history = history
                    reader.reset()
                    for used in range(w):
                        for prefix in range(1<<used):
                            reader.prefix,reader.used = prefix,used
                            s = f"{prefix:0{used}b}" if used else ""
                            wanted = enumerate_prefix(w,low,history,(s[::-1] if low else s)+"0")
                            self.assertEqual(reader.zero(),wanted)

    def test_ledger_includes_partial_group(self):
        y = self.y[:31]
        r = replay.replay(y,self.tables[:2])
        for index in range(8):
            width,low = 2+index//2,index%2
            a,b = r["groups"][index]
            self.assertEqual(a.shape,((len(y)+width-1)//width,8))
            self.assertEqual(a.shape,b.shape)
            np.testing.assert_array_equal(a.sum(axis=1),256)
            history = []
            previous = [32]*8
            for group,start in enumerate(range(0,len(y),width)):
                s = ''.join(map(str,y[start:start+width]))
                mass = enumerate_prefix(width,low,history,s)
                self.assertEqual(list(a[group]),previous)
                self.assertEqual(list(b[group]),mass)
                previous = replay._shares(mass)
                if len(s)==width:
                    history.append(int(s[::-1] if low else s,2))
            self.assertEqual(int(r["counts"][index].sum()),(len(history)-1)*65536)

    def test_training_and_all_forecasts(self):
        for y in (self.y, np.zeros(46,dtype=int), np.array([1]), np.arange(87)%2):
            actual = replay.replay(y,self.tables)
            self.assertEqual(actual["counts"].dtype,np.uint32)
            np.testing.assert_array_equal(actual["counts"],replay.counts(y))
            np.testing.assert_array_equal(actual["counts"],copula.counts(y))
            f = copula.features(y)
            for name,fn in (("members",copula.members),("codes",copula.paths)):
                self.assertEqual(actual[name].dtype,np.int32)
                np.testing.assert_array_equal(actual[name],fn(f,self.tables))

    def test_suffix_at_copy_and_state_drift(self):
        y = self.y[:649]
        a = replay.replay(y,self.tables[:2])
        alternate = y.copy()
        alternate[-1] ^= 1
        b = replay.replay(alternate,self.tables[:2])
        for key in ("members","codes"):
            np.testing.assert_array_equal(a[key],b[key])
        def corrupt(state):
            self.assertEqual(state.t,648)
            restored = deepcopy(state)
            restored.cost += 1  # Cancels under normalization, but final state differs.
            return restored
        with patch("copula.replay.deepcopy",side_effect=corrupt):
            with self.assertRaisesRegex(ArithmeticError,"Wake changed"):
                replay.replay(y,self.tables[:1])

    def test_reject_bad_input_and_margins(self):
        for bits in ([],[1,-1],[0,0.5],[[1]],np.zeros(1601)):
            with self.assertRaises(ValueError):
                replay.counts(bits)
            with self.assertRaises(ValueError):
                replay.replay(bits,self.tables)
        bad = self.tables[:1].copy()
        bad[0,0,0,0] -= 1
        for tables in (bad,self.tables[0],self.tables[:0],self.tables.astype(float)):
            with self.assertRaises(ValueError):
                replay.replay([0,1],tables)
