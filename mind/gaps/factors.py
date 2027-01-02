"""Independent exact-count and conditional-identity prices for return clocks."""
from collections import Counter, defaultdict

import numpy as np

from judge.referee import _LOSS

COLUMNS = (4,1,2,3,5,6,7,8,9,10,0,11)
_TARIFF = np.asarray(_LOSS)


def _cell(age,r,history):
    gaps = sorted(b-a for a,b in zip(history,history[1:]))
    g = gaps[len(gaps)//2]
    s = 0 if gaps[0]==gaps[-1] else 1 if gaps[-1]<=2*gaps[0] else 2
    d = sum(age>=i for i in (2,4,8,16))
    u = 0 if 2*age<g else 1 if age<g else 2 if age==g else 3 if age<=2*g else 4
    return 75*(r>=4)+15*d+5*s+u


def _private(words,width,lengths,foreign,local,group):
    """Recover weighted prefix masses from completed history alone.

    Grouping by clock loses the distinctions needed for exact counts. Rebuild
    every known candidate, then account for unseen words by tree subtraction.
    Use the disclosed prefix only to index sums, never to fit current factors.
    """
    full,relative,spread,age = foreign.tolist()
    local = local.tolist()
    freq = Counter()
    times = {}
    edges = defaultdict(Counter)
    hits,risks = [0]*150,[0]*150
    parent_hits,parent_risks = [0]*10,[0]*10
    shifts = list(reversed(range(width)))
    flips = [0]*width
    cardinality = 1 << np.arange(width,-1,-1)
    uniform = 1+(1<<(20-width))
    prev = 0
    n = len(words)
    prefix = np.zeros((n,width+1,len(COLUMNS)),dtype=np.int64)
    selected = np.zeros((n,len(COLUMNS)),dtype=np.int64)
    coverage = np.zeros((n,4),dtype=np.int64)
    for t,(word,length) in enumerate(zip(words,lengths,strict=True)):
        r = freq[word]
        # Counter preserves first disclosure order. The previous member of
        # the same count donates its interval history, wrapping at the start.
        peers = defaultdict(list)
        for v,count in freq.items():
            if count>=2:
                peers[count].append(v)
        donor = {v:values[i-1] for values in peers.values() for i,v in enumerate(values)}
        coverage[t] = (1,r>=1,r>=2,r>=2 and len(peers[r])>1)
        half = max(t,1)
        numer = [2*half-1-2*c if prev&(1<<j) else 1+2*c
                 for j,c in zip(shifts,flips,strict=True)]
        def tree(v):
            x = 1<<20
            yield x
            for j,a in zip(shifts,numer,strict=True):
                one = (a*x+half)//(2*half)
                x = one if v&(1<<j) else x-one
                yield x

        row = prefix[t]
        totals,matches = Counter(),Counter()
        exposure = []
        event = 0
        known = np.zeros((width+1,2),dtype=np.int64)
        for v,count in freq.items():
            c = rot = 150
            online = 2048
            if count>=2:
                a = t-times[v][-1]
                c = _cell(a,count,times[v])
                rot = _cell(a,count,times[donor[v]])
                exposure.append(c)
                h = parent_hits[c//15]+1
                den = (risks[c]+8)*h
                num = 2048*(hits[c]*(parent_risks[c//15]+4)+8*h)
                online = min(32768,max(128,(num+den//2)//den))
                if v==word:
                    event = c+1
            k = width-(v^word).bit_length()
            b = 1+list(tree(v))[-1]
            known[k] += (b,1)
            base = b+4096*count
            private = base+16384*edges[prev][v]
            totals[c] += private
            if k>=length:
                matches[c] += private
            weights = [full[c],online,local[c],2048,full[rot],relative[c],spread[c],age[c]]
            mass = [private*f for f in weights]+[base*full[c],(private-b+uniform)*full[c]]
            mass += [1+(1024//(t-times[v][-1])<<width),1+(count<<width)]
            row[k] += mass
            if count==r:
                selected[t] += mass

        # Count zero and one share a clock, but only count zero includes
        # the remaining alphabet. Keep those two populations separate.
        row[:] = np.cumsum(row[::-1],axis=0)[::-1]
        seen_b,seen_n = np.cumsum(known[::-1],axis=0)[::-1].T
        unseen = cardinality+list(tree(word))-seen_b
        unseen_uniform = (cardinality-seen_n)*uniform
        row[:,:-3] += 2048*unseen[:,None]
        row[:,-3] += 2048*unseen_uniform
        row[:,-2:] += (cardinality-seen_n)[:,None]
        if r==0:
            selected[t,:-3] = 2048*unseen[0]
            selected[t,-3] = 2048*unseen_uniform[0]
            selected[t,-2:] = int(cardinality[0]-seen_n[0])
        if unseen[0]:
            totals[150] += int(unseen[0])
            matches[150] += int(unseen[length])
        labels = sorted(totals,key=lambda c:(c+1)%151)
        ids = [(c+1)%151 for c in labels]
        pad = 128-len(labels)
        if (group[1][t].tolist()!=labels+[0]*pad or group[5][t].tolist()!=ids+[-1]*pad
                or group[0][t]!=(event if length==width else -1)
                or group[2][t].tolist()!=[matches[c] for c in labels]+[0]*pad
                or group[3][t].tolist()!=[totals[c] for c in labels]+[0]*pad):
            raise ValueError("Observed event, clock or class mass changed")
        if length<width:
            continue
        for c in exposure:
            risks[c] += 1
            parent_risks[c//15] += 1
        if event:
            hits[event-1] += 1
            parent_hits[(event-1)//15] += 1
        times[word] = times.get(word,[])[-3:]+[t]
        freq[word] += 1
        if t:
            edges[prev][word] += 1
            for i,j in enumerate(shifts):
                flips[i] += ((prev^word)>>j)&1
        prev = word
    return prefix,selected,coverage


def measure(y,width,foreign,local,group,bank):
    """Split complete-word prices by final bit, returning losses and coverage."""
    bits,foreign,local,bank = map(np.asarray,(y,foreign,local,bank))
    if (bits.ndim!=1 or not 1<=len(bits)<=1600 or not ((bits==0)|(bits==1)).all()
            or not isinstance(width,(int,np.integer)) or not 2<=width<=17
            or foreign.shape!=(4,16,151) or local.shape!=(16,151)
            or any(v.dtype!=np.uint16 or v.min()<128 or v.max()>32768
                   or (v[...,150]!=2048).any() for v in (foreign,local))
            or bank.shape!=(len(bits),12) or bank.dtype.kind not in 'iu'
            or bank.min()<1 or bank.max()>65535):
        raise ValueError("Expected bits, width, fitted tables and a width-specific path bank")
    width = int(width)
    n,tail = divmod(len(bits),width)
    ng = n+bool(tail)
    if len(group)!=6 or any(a.dtype.kind!='i' or a.shape!=((ng,) if j in (0,4) else (ng,128))
                           for j,a in enumerate(group)):
        raise ValueError("Malformed group ledger")
    if not np.array_equal(group[4],np.minimum(np.arange(1,ng+1)*width,len(bits))):
        raise ValueError("Group end mismatch")
    lengths = np.diff(group[4],prepend=0).tolist()
    word_bits = np.pad(bits.astype(np.int64),(0,ng*width-len(bits))).reshape(ng,width)
    words = (word_bits @ (1<<np.arange(width-1,-1,-1))).tolist()
    k = width-2
    prefix,selected,coverage = _private(words,width,lengths,foreign[:,k],local[k],group)
    prior,after = prefix[:,:-1],prefix[:,1:]
    one = np.where(word_bits[...,None],after,prior-after)
    if (one<=0).any() or (one>=prior).any():
        raise ValueError("Invalid branch mass")
    codes = np.clip((65536*one+prior//2)//prior,1,65535)
    if not np.array_equal(codes.reshape(-1,len(COLUMNS))[:len(bits)],bank[:,COLUMNS]):
        raise ValueError("Wire paths differ from prefix reconstruction")
    count = np.log2(prefix[:n,0]/selected[:n])
    identity = np.log2(selected[:n]/prefix[:n,-1])
    direct = np.log2(prefix[:n,0]/prefix[:n,-1])
    if not np.allclose(count+identity,direct,atol=1e-12,rtol=0):
        raise ArithmeticError("Conditional losses do not telescope")
    wire = _TARIFF[np.where(word_bits[:n,:,None],codes[:n],65536-codes[:n])].sum(axis=1)
    terms = np.stack((count,identity,wire),axis=-1)
    end = group[4][:n]
    masks = (end<=200,end>200)
    prices = np.stack([terms[mask].sum(axis=0) for mask in masks])
    counts = np.stack([coverage[:n][mask].sum(axis=0) for mask in masks])
    return prices,counts
