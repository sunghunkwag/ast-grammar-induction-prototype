"""Conditional assignment of peer votes on first links to known values."""
from collections import Counter, defaultdict
from fractions import Fraction
from math import fsum, log2

import numpy as np


def _token(word, previous, flips, step):
    """Follow the revealed word down its private change-probability tree."""
    extra = 1 << 20
    half = max(1,step)
    for j,count in enumerate(flips):
        bit = 1 << (len(flips)-j-1)
        numerator = 2*count+1
        if previous & bit:
            numerator = 2*half-numerator
        one = (numerator*extra+half)//(2*half)
        extra = one if word & bit else extra-one
    return 1+extra


def _ballot(previous, outgoing, incoming):
    """Enumerate the three-edge paths directly through each shared successor."""
    votes = Counter()
    for z in outgoing[previous]:
        for source in incoming[z]:
            if source != previous:
                for candidate in outgoing[source]:
                    if candidate != z:
                        votes[candidate] += 1
    return votes


def _losses(mass, total, weights, counts):
    """Exact rational probabilities and uniform expectation over assigned votes."""
    base = sum(Fraction(w*m,t) for w,m,t in zip(weights[:4],mass,total))
    unit = Fraction(weights[4],total[4])

    def loss(votes):
        probability = (base+unit*votes)/4096
        if not 0<probability<=1:
            raise ArithmeticError("Invalid event probability")
        return -log2(float(probability))

    original = loss(mass[4])
    if len(counts)==1:
        return original, original, original
    size = sum(counts.values())
    mean = Fraction(sum(v*n for v,n in counts.items()),size)
    expected = fsum(n*loss(v) for v,n in counts.items())/size
    return original,expected,loss(mean)


def measure(y,width,table,group,peer_totals):
    """Check the replay ledger and score matched peer assignments on complete links.

    Report number of first links, available peers, varying ballots, above-mean
    ballots, total matched candidates, original, permuted and smoothed losses.
    Losses sum ideal group bits. No intervention affects future state.
    """
    y,table = np.asarray(y),np.asarray(table)
    if (y.ndim!=1 or not 1<=len(y)<=1600 or y.dtype.kind not in "biuf" or
            not ((y==0)|(y==1)).all() or not isinstance(width,(int,np.integer))
            or not 2<=width<=17 or table.shape!=(16,5) or table.dtype!=np.uint16
            or not table.all() or not (table.sum(axis=1)==4096).all()):
        raise ValueError("Expected a bit fragment, valid width and fitted graph table")
    width = int(width)
    size = (len(y)+width-1)//width
    columns = [np.asarray(row) for row in (*group,peer_totals)]
    if len(columns)!=6 or any(row.dtype.kind not in 'iu' or
            row.shape!=((size,5) if i in (1,2) else (size,))
            for i,row in enumerate(columns)):
        raise ValueError("Invalid group ledger")
    events,match,total,context,observed,available = [row.tolist() for row in columns]
    if len(y)%width and events[-1]!=-1:
        raise ValueError("Expected an incomplete tail")
    labels = ''.join(map(str,y.astype(int).tolist()))
    words = [int(labels[i:i+width],2) for i in range(0,len(y)-width+1,width)]
    totals = [0]*5
    prices = []
    outgoing,incoming = defaultdict(Counter),defaultdict(Counter)
    seen = Counter()
    prev = repeated = 0
    flips = [0]*width
    for t,word in enumerate(words):
        direct,rev = outgoing[prev],incoming[prev]
        ballot = _ballot(prev,outgoing,incoming)
        strength = sum(direct.values())
        ctx = 4*sum(strength>=k for k in (1,2,5)) + 2*repeated + (len(rev)>=2)
        leaf = 0 if not seen[word] else (2 if direct[word] else 1)
        mass = [_token(word,prev,flips,t)]
        den = [(1<<20)+(1<<width)]
        for votes in (seen,direct,rev,ballot):
            counts = votes or seen
            mass.append(counts[word] if counts else mass[0])
            den.append(sum(counts.values()) if counts else den[0])
        if (leaf!=events[t] or mass!=match[t] or den!=total[t] or ctx!=context[t]
                or ballot[word]!=observed[t] or sum(ballot.values())!=available[t]):
            raise ValueError("Independent graph or group probability drift")

        if leaf==1:
            # Entries without peers still contribute zero contrast. The F
            # fallback assigns identical votes at a matched frequency.
            candidates = [v for v,n in seen.items() if n==seen[word] and not direct[v]]
            frequencies = Counter((ballot or seen)[v] for v in candidates)
            totals[0] += 1
            totals[1] += bool(ballot)
            totals[2] += len(frequencies)>1
            totals[3] += ballot[word]*len(candidates)>sum(ballot[v] for v in candidates)
            totals[4] += len(candidates)
            prices.append(_losses(mass,den,table[ctx].tolist(),frequencies))

        if t:
            outgoing[prev][word] += 1
            incoming[word][prev] += 1
            changed = prev ^ word
            for j in range(width):
                flips[j] += (changed>>(width-1-j))&1
        seen[word] += 1
        prev,repeated = word,int(leaf==2)
    return np.array([*totals,*(fsum(row[k] for row in prices) for k in range(3))],
                    dtype=np.float64)
