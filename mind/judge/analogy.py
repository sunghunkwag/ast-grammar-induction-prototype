"""External batched forecasts for applying earlier transformations to a new anchor."""
import numpy as np

from interleave.mix import mixture
from judge.novelty import _bits, _WIDTHS, _EXTRA

_UNITS = 65536
_OTHER = 108


def normalize(counts,volume=1,omit=None):
    """Estimate a rate ratio for each cell, pooling before adding the prior."""
    x = np.asarray(counts)
    if (x.shape[-2:]!=(109,2) or x.dtype.kind not in 'iu' or (x<0).any()
            or (x>64*800*_UNITS).any() or not isinstance(volume,(int,np.integer))
            or not 1<=volume<=8 or omit not in (None,'match','votes','support')):
        raise ValueError("Invalid analogy counts, volume or projection")
    x = x.astype(np.int64)
    if (x.sum(axis=-2)>[64*800,64*800*_UNITS]).any():
        raise ValueError("Count budget exceeded")
    if omit:
        axes = {'match':-3,'votes':-4,'support':-2}
        grouped = x[...,:_OTHER,:].reshape(*x.shape[:-2],2,3,3,3,2,2)
        grouped[...] = grouped.sum(axis=axes[omit],keepdims=True)
    u = int(volume)
    top = 2048*_UNITS*(2*x[...,0]+u)
    bot = 2*x[...,1]+_UNITS*u
    return np.clip((top+bot//2)//bot,128,32768).astype(np.uint16)


def _prefix(w,words,rows,values,mass=1,cells=None):
    """Prefix sums of a sparse set of leaves along each disclosed path.

    Each leaf contributes to every prefix through its first mismatch. Thus
    the sum at depth j only depends on the first j disclosed bits.
    """
    depth = w-np.searchsorted(1<<np.arange(w),words[rows]^values,side='right')
    if cells is None:
        x = np.zeros((len(words),w+1),dtype=np.int64)
        np.add.at(x,(rows,depth),mass)
    else:
        x = np.zeros((len(words),w+1,109),dtype=np.int64)
        np.add.at(x,(rows,depth,cells),mass)
    return np.cumsum(x[:,::-1],axis=1)[:,::-1]


def _private(y,w):
    bits = np.pad(y,(0,-len(y)%w)).reshape(-1,w)
    shifts = np.arange(w-1,-1,-1)
    words = bits@(1<<shifts)
    n = len(words)
    t = np.arange(n)
    prev = np.zeros_like(bits)
    prev[1:] = bits[:-1]
    changes = np.zeros_like(bits)
    changes[2:] = np.cumsum(bits[1:-1]!=bits[:-2],axis=0)
    half = np.maximum(1,t)
    odds = 1+2*np.where(prev,half[:,None]-1-changes,changes)
    # Reserve dictionary slots for storage. Contributions require a previous
    # occurrence. The final column holds zero for every unrecognized value.
    entries,index = np.unique(words,return_inverse=True)
    size = len(entries)
    event = index[:,None]==np.arange(size+1)
    freq = event.cumsum(axis=0)-event
    direct = np.zeros_like(freq)
    edges = np.zeros((size,size+1),dtype=np.int64)
    for i in range(1,n):
        if i>1:
            edges[index[i-2],index[i-1]] += 1
        direct[i] = edges[index[i-1]]
    extra = 4096*(freq+4*direct)

    def leaf(rows,values):
        slot = np.searchsorted(entries,values)
        slot[np.r_[entries,-1][slot]!=values] = size
        token = np.full(len(rows),_EXTRA,dtype=np.int64)
        h = half[rows]
        for j,shift in enumerate(shifts):
            one = (token*odds[rows,j]+h)//(2*h)
            token = np.where((values>>shift)&1,one,token-one)
        return token+1,extra[rows,slot]

    tree = np.full((n,w+1),_EXTRA,dtype=np.int64)
    for j in range(w):
        a = tree[:,j]
        one = (a*odds[:,j]+half)//(2*half)
        tree[:,j+1] = np.where(bits[:,j],one,a-one)
    tree += 1<<np.arange(w,-1,-1)
    r,c = np.nonzero(extra)
    base = tree+_prefix(w,words,r,entries[c],extra[r,c])
    return bits,words,base,tree,leaf


def _buffer(words):
    # At time t the most recent legal pair is (t-2,t-1).
    size = np.clip(np.arange(len(words))-1,0,128)
    rows,lag = np.nonzero(np.arange(128)<size[:,None])
    j = rows-1-size[rows]+lag
    before = j-np.where(lag==0,1-size[rows],1)
    return rows,words[j],words[j+1],words[before]


def _proposals(w,words,leaf,buffer,mode):
    """One row per distinct (clock, value), with vote count and closest origin."""
    rows,a,b,prior = buffer
    x = words[rows-(2 if mode=='displaced' else 1)]
    dist = np.bitwise_count(x^(prior if mode=='rotated' else a))
    xor = x^a^b
    add = (x+b-a)%(1<<w)
    if mode in ('xor','add'):
        values = xor if mode=='xor' else add
        ops = np.full(len(rows),1 if mode=='xor' else 2)
    elif mode in ('full','rotated','displaced'):
        values = np.r_[xor,add]
        ops = np.repeat([1,2],len(rows))
        rows = np.tile(rows,2)
        dist = np.tile(dist,2)
    else:
        raise ValueError("Unknown proposal mode")
    keys,inv,votes = np.unique((rows<<w)+values,return_inverse=True,return_counts=True)
    groups,values = np.divmod(keys,1<<w)
    op = np.zeros(len(keys),dtype=np.int64)
    np.bitwise_or.at(op,inv,ops)
    closest = np.full(len(keys),w)
    np.minimum.at(closest,inv,dist)
    tree,extra = leaf(groups,values)
    k = (extra>0).astype(np.int64)
    v = (votes>=2).astype(np.int64)+(votes>=4)
    m = (closest>0).astype(np.int64)+(4*closest>w)
    s = (tree<<w)>=_EXTRA+(1<<w)
    cells = 54*k+18*(op-1)+6*v+2*m+s
    return groups,values,tree+extra,cells


def _credit(words,total,items,partial):
    rows,values,masses,cells = items
    a = np.zeros((len(words),109),dtype=np.int64)
    np.add.at(a,(rows,cells),masses)
    a[:,_OTHER] = total-a.sum(axis=1)
    if (a<0).any():
        raise ArithmeticError("Negative nonproposal mass")
    q,r = np.divmod(a*_UNITS,total[:,None])
    order = np.argsort(-r,axis=1,kind='stable')
    q += np.argsort(order,axis=1)<(_UNITS-q.sum(axis=1,keepdims=True))
    hit = np.full(len(words),_OTHER)
    found = words[rows]==values
    hit[rows[found]] = cells[found]
    result = np.zeros((len(words),109,2),dtype=np.uint32)
    result[np.arange(len(words)),hit,0] = 1
    result[:,:,1] = q
    if partial:
        result[-1] = 0
    return result


def counts(y):
    y = _bits(y)
    result = []
    for w in _WIDTHS:
        _,words,base,_,leaf = _private(y,w)
        items = _proposals(w,words,leaf,_buffer(words),'full')
        events = _credit(words,base[:,0],items,len(y)%w)
        result.append(events.sum(axis=0,dtype=np.uint32))
    return np.stack(result)


def _wire(bits,prefix):
    # At most (2^20 + 2^17 + 4096*5*800) tokens times 32768, then the
    # wire scale 65536. All products fit int64. Both branches at depth j
    # share the prefix of length j. Its two children sum to the parent.
    total = prefix[:,:-1]
    child = prefix[:,1:]
    one = np.where(bits[...,None],child,total-child)
    if (one<=0).any() or (one>=total).any():
        raise ArithmeticError("Invalid prefix split")
    return np.clip((_UNITS*one+total//2)//total,1,65535).astype(np.int32).reshape(-1,prefix.shape[-1])


def _record(y,w):
    bits,words,base,tree,leaf = _private(y,w)
    buffer = _buffer(words)
    items = _proposals(w,words,leaf,buffer,'full')
    credit = _credit(words,base[:,0],items,len(y)%w)
    prior = credit.cumsum(axis=0,dtype=np.int64)-credit

    def pack(proposals):
        row,value,mass,cell = proposals
        part = _prefix(w,words,row,value,mass,cell)
        part[:,:,_OTHER] = base-part.sum(axis=2)
        if (part<0).any():
            raise ArithmeticError("Proposal prefix mass drift")
        used = np.flatnonzero(part[:,0].any(axis=0))
        return used,np.ascontiguousarray(part[:,:,used])

    def equal(votes):
        # Multiply through by both denominators. If empty, retain A.
        return base*np.maximum(1,votes[:,:1])+votes*base[:,:1]

    uniform = equal(_prefix(w,words,*items[:2]))
    copy = equal(_prefix(w,words,buffer[0],buffer[2]))
    full = pack(items)
    used,paths = full
    online = np.einsum('twc,tc->tw',paths,normalize(prior)[:,used],dtype=np.int64)
    fixed = _wire(bits,np.stack([uniform,online,copy,tree],axis=2))[:len(y)]
    alternatives = [pack(_proposals(w,words,leaf,buffer,mode))
                    for mode in ('displaced','xor','add','rotated')]
    return dict(bits=bits,paths=full,other=alternatives,fixed=fixed)


def features(y):
    y = _bits(y)
    return dict(y=y,rows=[_record(y,w) for w in _WIDTHS])


def _laws(laws):
    a = np.asarray(laws)
    if (a.dtype!=np.uint16 or a.ndim!=3 or a.shape[1:]!=(16,109)
            or not 1<=len(a)<=140 or (a<128).any() or (a>32768).any()):
        raise ValueError("Expected bounded uint16 analogy laws")
    return a


def _predict(row,weights,packed):
    used,paths = packed
    prefix = paths@weights[:,used].T.astype(np.int64)
    return _wire(row['bits'],prefix)[:len(row['fixed'])]


def members(f,laws):
    laws = _laws(laws)
    out = np.empty((len(f['y']),len(laws),16),dtype=np.int32)
    for k,row in enumerate(f['rows']):
        out[:,:,k] = _predict(row,laws[:,k],row['paths'])
    return out


def fixed(f):
    return np.stack([r['fixed'] for r in f['rows']],axis=-1)


def control_members(f,foreign,local,seed,cache=None):
    if np.shape(foreign)!=(4,16,109) or np.shape(local)!=(16,109):
        raise ValueError("Unexpected control inventory")
    laws = _laws(np.concatenate((np.asarray(local)[None],foreign)))
    out = np.empty((len(f['y']),13,16),dtype=np.int32)
    out[:,[0,1,3,12]] = fixed(f) if cache is None else cache
    for k,row in enumerate(f['rows']):
        out[:,[2,4,6,7,8],k] = _predict(row,laws[:,k],row['paths'])
        for j,packed in zip((5,9,10,11),row['other'],strict=True):
            out[:,j,k] = _predict(row,laws[1:2,k],packed)[:,0]
    return out


def controls(f,foreign,local,seed,cache=None):
    bank = control_members(f,foreign,local,seed,cache)
    return np.column_stack([mixture(f['y'],np.ascontiguousarray(path))
                            for path in bank.transpose(1,0,2)]).astype(np.int32)
