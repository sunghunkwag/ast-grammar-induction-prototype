"""Independent chronological checks of directed change-bit proposals."""
from math import floor,log2
import unittest

import numpy as np

from judge.carry import paths
from judge.edges import bank


def _forecast(pair,previous):
    # Pair stores observed zeros then ones. With inversion, the zero count
    # becomes the evidence for the next raw one.
    p = (pair[1-previous]+.5)/(sum(pair)+1)
    return min(65535,max(1,floor(65536*p+.5)))


def _loss(code,truth):
    units = code if truth else 65536-code
    return floor(-1024*log2(units/65536)+.5)


def _literal(sequence,s):
    raw,delta = [],[]
    marginals = [[0,0] for _ in range(s)]
    stats = [{lag:[[0,0],[0,0]] for lag in range(1,s+p+1)} for p in range(s)]
    gains = [dict.fromkeys(row,0) for row in stats]
    rng = np.random.Generator(np.random.PCG64(89000+s))
    results = []
    for tick in range(len(sequence)):
        p = tick%s
        x = raw[-s] if tick>=s else 0
        node = stats[p]
        benefit = gains[p]
        marginal = _forecast(marginals[p],x)
        relevant = {lag:counts[delta[-lag] if tick>=lag else 0]
                    for lag,counts in node.items()}
        q = {lag:_forecast(pair,x) for lag,pair in relevant.items()}
        a,b = sorted(q,key=lambda k:(-benefit[k],k))[:2]
        support = sum(relevant[a])
        cell = (24*(a==1)+8*sum(support>=k for k in (4,16))+
                4*(abs(q[a]-marginal)>=8192)+sum(benefit[a]>=k for k in (0,2048,8192)))
        def actions(r):
            def rotated(lag):
                return q[1+(lag-1+r)%len(node)]
            first = rotated(a)
            return [marginal,first,rotated(b),rotated(1),floor((first+marginal)/2+.5)]
        r = int(rng.integers(1,len(node)))
        results.append((cell,actions(0),actions(r),q[s],q[a] if benefit[a]>0 else marginal,[a,b]))

        # The current observation is read only after all outputs are captured.
        truth = int(sequence[tick])
        raw.append(truth)
        delta.append(truth^x)
        marginals[p][truth^x] += 1
        for lag in node:
            relevant[lag][truth^x] += 1
            benefit[lag] += _loss(marginal,truth)-_loss(q[lag],truth)
    return [np.array(values) for values in zip(*results,strict=True)]


class DirectedChanges(unittest.TestCase):
    def test_chronological_all_widths(self):
        bits = np.random.default_rng(3104).integers(0,2,183)
        actual = bank(bits)
        for s in range(2,34):
            for result,want in zip(actual,_literal(bits,s),strict=True):
                np.testing.assert_array_equal(result[:,s-2],want)

    def test_long_and_persistent_histories(self):
        rng = np.random.default_rng(9696)
        bits = np.repeat(rng.integers(2,size=320),5)
        cells,actions,shuffled,matching,positive,lags = result = bank(bits)
        self.assertTrue(((cells>=0)&(cells<48)).all())
        self.assertTrue((cells%4==3).any())
        self.assertTrue((cells%4==0).any())
        self.assertTrue(((cells//8)%3==2).any())
        for forecasts in (actions,shuffled,matching,positive):
            self.assertTrue(((forecasts>0)&(forecasts<65536)).all())
        np.testing.assert_array_equal(shuffled[:,:,0],actions[:,:,0])
        self.assertTrue((lags[:,:,0]!=lags[:,:,1]).all())
        for s in (2,9,33):
            for got,want in zip(result,_literal(bits,s),strict=True):
                np.testing.assert_array_equal(got[:,s-2],want)
            # A marginal prediction should coincide with pure XOR differencing.
            np.testing.assert_array_equal(actions[:,s-2,0],paths(bits,s)[:,0])

    def test_exclusive_prefix_and_interventions(self):
        bits = np.random.default_rng(193).integers(0,2,217,dtype=np.uint8)
        base = bank(bits)
        for tick in (0,1,2,8,19,32,33,78,196,216):
            changed = bits.copy()
            changed[tick:] ^= 1
            for orig,long,short in zip(base,bank(changed),bank(changed[:tick+1]),strict=True):
                np.testing.assert_array_equal(orig[:tick+1],long[:tick+1])
                np.testing.assert_array_equal(orig[:tick+1],short)

    def test_all_ties_and_extreme_counts(self):
        cells,actions,shuffled,matching,positive,lags = bank(np.zeros(1600,dtype=bool))
        self.assertTrue((lags==[1,2]).all())
        visits = np.arange(1600)[:,None]//np.arange(2,34)
        np.testing.assert_array_equal(cells,25+8*(visits>=4)+8*(visits>=16))
        expected = np.floor(32768/(visits+1)+.5)
        for x in (actions,shuffled):
            self.assertTrue((x==expected[:,:,None]).all())
        np.testing.assert_array_equal(matching,expected)
        np.testing.assert_array_equal(positive,expected)

    def test_shape_and_validation(self):
        result = bank([1])
        self.assertEqual(len(result),6)
        for x,tail in zip(result,((),(5,),(5,),(),(),(2,)),strict=True):
            self.assertEqual(x.shape,(1,32,*tail))
            self.assertEqual(x.dtype,np.int32)
        for bad in (None,[],[2],["1"],[-1],[.1],[np.nan],[[0]],np.zeros(1601)):
            with self.assertRaises(ValueError):
                bank(bad)


if __name__=="__main__":
    unittest.main()
