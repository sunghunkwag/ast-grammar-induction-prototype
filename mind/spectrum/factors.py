"""Split complete-word costs into count and identity given count before rounding."""
from collections import Counter, defaultdict, deque

import numpy as np

from judge.referee import _LOSS

COLUMNS = (4,1,2,3,6,7,8,9,10)
_TARIFF = np.asarray(_LOSS)


def _private(words,width,ids,cells):
    """Recover the masses of every prefix of the observed word from earlier words.

    Pack each known value at its longest matching prefix. A reverse cumulative
    sum then includes it at all shorter prefixes. Unseen values are implicit.
    """
    freq = Counter()
    edges = defaultdict(Counter)
    pops = deque([{0:1<<width}],maxlen=33)
    shifts = list(reversed(range(width)))
    flips = [0]*width
    cardinality = 1 << np.arange(width,-1,-1)
    prev = 0
    n,m = ids.shape
    out = np.zeros((n,width+1,m,4),dtype=np.int64)
    for t,word in enumerate(words):
        now = pops[-1]
        classes = sorted(now)
        def movement(r,h):
            old = pops[-1-min(t,h)].get(r,0)
            return 1+int(now[r]>old)-int(now[r]<old)
        index = {r:i for i,r in enumerate(classes)}
        expected = [27*min(5,r.bit_length())+9*((now[r]>=2)+(now[r]>=5))
                    +3*movement(r,8)+movement(r,32) for r in classes]
        if (ids[t].tolist()!=classes+[-1]*(m-len(classes)) or
                cells[t].tolist()!=expected+[0]*(m-len(classes))):
            raise ValueError("Incorrect population or movement")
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
        row = out[t]
        for v,r in freq.items():
            k = width-(v^word).bit_length()
            token = 1+list(tree(v))[-1]
            row[k,index[r]] += (token,4096*r,16384*edges[prev][v],1)
        row[:] = np.cumsum(row[::-1],axis=0)[::-1]
        tree_left = cardinality+list(tree(word))-row[:,:,0].sum(axis=1)
        left = cardinality-row[:,:,3].sum(axis=1)
        if 0 in index:
            row[:,0,0] = tree_left
            row[:,0,3] = left
        elif tree_left.any() or left.any():
            raise ValueError("Exhausted alphabet has leftover mass")
        r = freq[word]
        new = now.copy()
        new[r] -= 1
        if not new[r]:
            del new[r]
        new[r+1] = new.get(r+1,0)+1
        pops.append(new)
        freq[word] += 1
        if t:
            edges[prev][word] += 1
            for i,j in enumerate(shifts):
                flips[i] += ((prev^word)>>j)&1
        prev = word
    base,count,direct,size = out.transpose(3,0,1,2)
    return base+count+direct,base+count,(1+(1<<(20-width)))*size+count+direct


def _online(total,cells,real):
    """Rebuild every pre-disclosure factor. Apportion by count before pooling."""
    n = len(cells)
    units,rem = np.divmod(total*4096,total.sum(axis=1,keepdims=True))
    rank = np.argsort(np.argsort(-rem,axis=1,kind="stable"),axis=1)
    units += rank<4096-units.sum(axis=1,keepdims=True)
    increments = np.zeros((n,162,2),dtype=np.int64)
    rows = np.arange(n)[:,None]
    np.add.at(increments[...,0],(rows,cells),real.astype(np.int64))
    np.add.at(increments[...,1],(rows,cells),units)
    prior = increments.cumsum(axis=0)-increments
    h,e = prior[rows,cells].transpose(2,0,1)
    num = (h+2)*2048*4096
    den = e+8192
    return np.clip((2*num+den)//(2*den),128,32768)


def measure(y,width,foreign,local,group,bank):
    """Return bits by final-bit window, path in COLUMNS, and count/identity/wire."""
    bits,foreign,local,bank = map(np.asarray,(y,foreign,local,bank))
    if (bits.ndim!=1 or not 1<=len(bits)<=1600 or not ((bits==0)|(bits==1)).all()
            or not isinstance(width,(int,np.integer)) or not 2<=width<=17
            or foreign.shape!=(4,16,162) or local.shape!=(16,162)
            or any(v.dtype!=np.uint16 or v.min()<128 or v.max()>32768 for v in (foreign,local))
            or bank.shape!=(len(bits),12) or bank.dtype.kind not in 'iu'
            or bank.min()<1 or bank.max()>65535):
        raise ValueError("Expected bits, width, fitted tables and a width-specific path bank")
    width = int(width)
    n,tail = divmod(len(bits),width)
    ng = n+bool(tail)
    if len(group)!=6 or any(a.dtype.kind!='i' or a.shape!=((ng,) if j in (0,4) else (ng,41))
                           for j,a in enumerate(group)):
        raise ValueError("Malformed group ledger")
    if (not np.array_equal(group[4],np.minimum(np.arange(1,ng+1)*width,len(bits)))
            or (tail and group[0][-1]!=-1)):
        raise ValueError("Group end mismatch")
    if n==0:
        return np.zeros((2,len(COLUMNS),3))
    event,cells,match,total,end,ids = [a[:n].astype(np.int64,copy=False) for a in group]
    used = int((ids>=0).sum(axis=1).max())
    if any((v[:,used:]!=pad).any() for v,pad in ((ids,-1),(cells,0),(match,0),(total,0))):
        raise ValueError("Invalid class padding")
    ids,cells,total,match = [a[:,:used] for a in (ids,cells,total,match)]
    real = ids==event[:,None]
    word_bits = bits[:n*width].astype(np.int64).reshape(n,width)
    words = (word_bits @ (1<<np.arange(width-1,-1,-1))).tolist()
    main,no_direct,no_bits = _private(words,width,ids,cells)
    if ((event<0).any() or not np.array_equal(main[:,0],total)
            or not np.array_equal(main[:,-1],match) or not np.array_equal(match>0,real)):
        raise ValueError("Observed word or class mass changed")

    k = width-2
    full,movement,population,long = foreign[:,k][:,cells]
    online = _online(total,cells,real)
    factors = np.stack([full,online,local[k,cells],np.full_like(full,2048),
                        movement,population,long,full,full],axis=1)
    def apply(a,f):
        choice = a[:,0]*real
        return np.einsum("nwc,npc->nwp",a,f),np.einsum("nc,npc->np",choice,f)
    data = [apply(main,factors[:,:7]),apply(no_direct,factors[:,7:8]),apply(no_bits,factors[:,8:])]
    prefix,observed = [np.concatenate(x,axis=-1) for x in zip(*data,strict=True)]
    prior,after = prefix[:,:-1],prefix[:,1:]
    one = np.where(word_bits[...,None],after,prior-after)
    if (one<=0).any() or (one>=prior).any():
        raise ValueError("Invalid branch mass")
    codes = np.clip((65536*one+prior//2)//prior,1,65535)
    if not np.array_equal(codes.reshape(-1,len(COLUMNS)),bank[:n*width,COLUMNS]):
        raise ValueError("Wire paths differ from prefix reconstruction")
    count = np.log2(prefix[:,0]/observed)
    identity = np.log2(observed/prefix[:,-1])
    direct = np.log2(prefix[:,0]/prefix[:,-1])
    if not np.allclose(count+identity,direct,atol=1e-12,rtol=0):
        raise ArithmeticError("Conditional losses do not telescope")
    wire = _TARIFF[np.where(word_bits[...,None],codes,65536-codes)].sum(axis=1)
    terms = np.stack((count,identity,wire),axis=-1)
    return np.stack([terms[mask].sum(axis=0) for mask in (end<=200,end>200)])
