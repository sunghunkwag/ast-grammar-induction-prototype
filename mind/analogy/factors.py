"""Rebuild prefix distributions and separate first-appearance and identity costs."""
from collections import Counter

import numpy as np

from analogy import replay
from hiring.controls import check
from judge.referee import _LOSS

COLUMNS = (4,1,2,13,5,6,7,8,9,10,11,0,3,12)
MODES = ("both","both","xor","add","rotated")
TARIFF = np.asarray(_LOSS)


def prepare(y,w,group):
    """Enumerate seen and proposed leaves. Integrate every other leaf by subtraction.

    The final coordinate of a path is its total mass on all previously seen
    values. The first w+1 entries are masses at each depth of the observed prefix.
    """
    check(2<=w<=17 and len(y)<=1600 and np.isin(y,[0,1]).all(),"Invalid stream")
    n = len(y)//w
    words = (y[:n*w].astype(int).reshape(-1,w)@(1<<np.arange(w-1,-1,-1))).tolist()
    masses = np.zeros((n,5,w+2,109),dtype=np.int64)
    fixed = np.zeros((n,w+2,4),dtype=np.int64)
    online = np.zeros((n,109),dtype=np.int64)
    counts = np.zeros((2,2,2),dtype=np.int64)
    keys = []
    freq,edges = Counter(),Counter()
    hits,risk = np.zeros((2,109),dtype=np.int64)
    flips = [0]*w
    for t,actual in enumerate(words):
        buf = list(zip(words[max(0,t-129):t-1],words[max(1,t-128):t])) if t>=2 else []
        anchor = words[t-1] if t else 0
        tables = [replay.proposals(buf,words[t-2] if j==1 and t>=2 else anchor,w,mode)
                  for j,mode in enumerate(MODES)]
        copies = Counter(b for _,b in buf)
        offers = set(tables[0])
        key = (int((t+1)*w>200),int(actual in freq),int(actual in offers))
        keys.append(key)
        counts[key] += 1
        half = max(1,t)
        odds = [2*(half-1-f if (anchor>>k)&1 else f)+1 for k,f in enumerate(flips)]

        def tree(value):
            m = 1<<20
            yield m
            for j in range(w-1,-1,-1):
                one = (odds[j]*m+half)//(2*half)
                m = one if (value>>j)&1 else m-one
                yield m

        # A sparse trie is represented by the last matching depth per value.
        part = masses[t]
        plain = fixed[t]
        for v in sorted(set(freq)|offers|set(tables[1])):
            known = v in freq
            b = list(tree(v))[-1]+1
            a = b+4096*(freq[v]+4*edges[anchor,v])
            d = w-(actual^v).bit_length()
            for i,table in enumerate(tables):
                c = replay.cell(table.get(v),known,b,w)
                part[i,d,c] += a
                if known:
                    part[i,-1,c] += a
            simple = (a,int(v in offers),copies[v],b)
            plain[d] += simple
            if known:
                plain[-1] += simple

        part[:,:-1] = part[:,w::-1].cumsum(axis=1)[:,::-1]
        plain[:-1] = plain[w::-1].cumsum(axis=0)[::-1]
        left = (1<<np.arange(w,-1,-1))+list(tree(actual))-plain[:-1,3]
        check((left>=0).all(),"Unaccounted tree mass")
        part[:,:-1,108] += left
        plain[:-1,0] += left
        plain[:-1,3] += left
        check(np.all(part.sum(axis=2)==plain[:,0]),"Lost proposal mass")
        for j in (1,2):
            plain[:,j] = max(1,plain[0,j])*plain[:,0]+plain[:,j]*plain[0,0]

        event,cell,match,total,end,ids = (x[t] for x in group)
        used = ids>=0
        truth = int(np.argmax(part[0,w]))
        check(end==(t+1)*w and event==(truth+1)%109 and bool(event)==bool(key[2])
              and np.array_equal(part[0,0,cell[used]],total[used])
              and np.array_equal(part[0,w,cell[used]],match[used]),"Replayed cells differ")
        num = (2*hits+1)<<27
        den = 2*risk+65536
        online[t] = ((num+den//2)//den).clip(128,32768)
        hits[truth] += 1
        risk += replay._exposure(list(range(109)),part[0,0].tolist())
        if t:
            edges[anchor,actual] += 1
            for j in range(w):
                flips[j] += ((anchor^actual)>>j)&1
        freq[actual] += 1
    return masses,fixed,online,keys,counts


def measure(y,w,foreign,local,bank,prepared):
    """Price all 13 new paths plus Neutral at the same support-selected width."""
    masses,fixed,online,keys,counts = prepared
    n = len(keys)
    prefix = np.zeros((n,w+2,14),dtype=np.int64)
    prefix[:,:,[13,0,3,12]] = fixed
    prefix[:,:,1] = np.einsum('twc,tc->tw',masses[:,0],online)
    prefix[:,:,[2,4,6,7,8]] = masses[:,0]@np.vstack([local[w-2],foreign[:,w-2]]).T
    for i,j in enumerate((5,9,10,11),1):
        prefix[:,:,j] = masses[:,i]@foreign[0,w-2]
    before,after = prefix[:,:w],prefix[:,1:w+1]
    bits = y[:n*w,None].reshape(n,w,1)
    one = np.where(bits,after,before-after)
    check(((one>0)&(one<before)).all(),"Empty branch")
    codes = np.clip((65536*one+before//2)//before,1,65535)
    check(np.array_equal(codes.reshape(n*w,14),bank[:n*w]),"Wire reconstruction drift")
    costs = TARIFF[np.where(bits,codes,65536-codes)].sum(axis=1)
    full,word,old = prefix[:,0],prefix[:,w],prefix[:,-1]
    observed = np.where(np.array([k[1] for k in keys],dtype=bool)[:,None],old,full-old)
    check(((observed>=word)&(full>=observed)).all(),"Invalid status mass")
    terms = np.stack((np.log2(full/observed),np.log2(observed/word),costs),axis=-1)
    prices = np.zeros((2,2,2,14,3))
    for key,row in zip(keys,terms,strict=True):
        prices[key] += row[list(COLUMNS)]
    return prices,counts
