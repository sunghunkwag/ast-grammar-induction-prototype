"""Batched causal frequency-population predictions in the external judge."""
from math import lcm

import numpy as np

from interleave.mix import mixture
from judge.novelty import _bits, _WIDTHS, _EXTRA


def normalize(counts,volume=1,omit=None):
    """Collapse any removed dimensions before applying a single prior."""
    x = np.asarray(counts)
    if (x.shape[-2:]!=(162,2) or x.dtype.kind not in 'iu' or (x<0).any()
            or (x>64*800*4096).any() or np.ndim(volume) or not 0<volume<=8
            or 8*volume!=int(8*volume) or omit not in (None,'movement','population','long')):
        raise ValueError("Invalid exposure table, ablation or volume")
    x = x.astype(np.int64)
    if omit is not None:
        cells = x.reshape(*x.shape[:-2],6,3,3,3,2)
        axes = {'movement':(-3,-2),'population':(-4,),'long':(-2,)}[omit]
        x = np.broadcast_to(cells.sum(axis=axes,keepdims=True),cells.shape).reshape(x.shape)
    # Multiply the numerator and denominator by four to keep eighths exact.
    prior = int(8*volume)
    top = 2048*4096*(4*x[...,0]+prior)
    bot = 4*x[...,1]+4096*prior
    return np.clip((top+bot//2)//bot,128,32768).astype(np.uint16)


def _classes(freq,width):
    """Compute strictly earlier histograms and pack nonempty counts by row."""
    n = len(freq)
    t = np.arange(n)
    hist = np.zeros((n,int(freq.max())+2),dtype=np.int64)
    np.add.at(hist,(t[:,None],freq),1)
    hist[:,0] += (1<<width)-freq.shape[1]
    # Reserve column zero for unseen words, including where none remain.
    present = hist>0
    present[:,0] = True
    slot = np.cumsum(present,axis=1)-1
    r = np.zeros((n,slot[:,-1].max()+1),dtype=np.int64)
    row,col = np.nonzero(present)
    r[row,slot[row,col]] = col
    size = hist[t[:,None],r].copy()
    size[:,1:] *= r[:,1:]>0
    if not np.all(size.sum(axis=1)==(1<<width)) or not np.array_equal((size*r).sum(axis=1),t):
        raise ArithmeticError("Population drift")
    b = np.searchsorted([1,2,4,8,16],r,side='right')
    p = np.searchsorted([2,5],size,side='right')
    def movement(h):
        return 1+np.sign(size-hist[np.maximum(0,t-h)[:,None],r])
    cells = 27*b+9*p+3*movement(8)+movement(32)
    gt = (r+1)*(hist[t[:,None],r+1]+1)*(size>0)
    return r,size,cells,gt,slot[t[:,None],freq]


def _tree(bits,values):
    """All-word prefix mass and individual tokens for dictionary entries."""
    n,w = bits.shape
    prior = np.zeros_like(bits)
    prior[1:] = bits[:-1]
    changes = np.zeros_like(bits)
    changes[2:] = np.cumsum(bits[1:-1]!=bits[:-2],axis=0)
    pairs = np.maximum(0,np.arange(n)-1)
    den = 2*pairs+2
    a = 2*np.where(prior,pairs[:,None]-changes,changes)+1
    extra = np.full(n,_EXTRA)
    leaf = np.full((n,len(values)),_EXTRA)
    mass = np.empty((2,n,w),dtype=np.int64)
    for j in range(w):
        one = (extra*a[:,j]+den//2)//den
        half = 1 << (w-j-1)
        mass[0,:,j] = half+extra-one
        mass[1,:,j] = half+one
        extra = np.where(bits[:,j],one,extra-one)
        split = (leaf*a[:,j,None]+den[:,None]//2)//den[:,None]
        leaf = np.where(values[:,j],split,leaf-split)
    return mass,leaf+1


def _snapshot(y,w):
    bits = np.pad(y,(0,-len(y)%w)).reshape(-1,w)
    n = len(bits)
    t = np.arange(n)
    shifts = np.arange(w-1,-1,-1)
    # Future entries only reserve storage. A column with no past occurrences
    # cannot contribute to any dictionary sum, vote or movement statistic.
    entries,words = np.unique(bits @ (1<<shifts),return_inverse=True)
    values = (entries[:,None]>>shifts)&1
    events = words[:,None]==np.arange(len(entries))
    freq = events.cumsum(axis=0)-events
    direct = np.zeros_like(freq)
    adj = np.zeros((len(entries),len(entries)),dtype=np.int64)
    for i in range(1,n):
        if i>1:
            adj[words[i-2],words[i-1]] += 1
        direct[i] = adj[words[i-1]]
    r,size,cells,gt,slot = _classes(freq,w)
    tree,leaf = _tree(bits,values)
    known = freq>0
    extra = 4096*(freq+4*direct)
    mass = np.zeros_like(r)
    np.add.at(mass,(t[:,None],slot),known*(leaf+extra))
    mass[:,0] = _EXTRA+(1<<w)-(known*leaf).sum(axis=1)
    if not np.array_equal(mass>0,size>0) or (mass<0).any():
        raise ArithmeticError("Class mass drift")
    total = mass.sum(axis=1,keepdims=True)
    exposure,remainder = np.divmod(4096*mass,total)
    order = np.argsort(-remainder,axis=1,kind="stable")
    exposure += np.argsort(order,axis=1)<4096-exposure.sum(axis=1,keepdims=True)
    credit = np.zeros((n,162,2),dtype=np.uint32)
    credit[t,cells[t,slot[t,words]],0] = 1
    np.add.at(credit[:,:,1],(t[:,None],cells),exposure.astype(np.uint32))
    if len(y)%w:
        credit[-1] = 0
    return credit,(bits,values,known,tree,leaf,extra,direct,r,size,cells,gt,slot,mass)


def counts(y):
    y = _bits(y)
    return np.stack([_snapshot(y,w)[0].sum(axis=0,dtype=np.uint32) for w in _WIDTHS])


def _uniform(count,r,size,gt):
    """Empirical and Good–Turing wire codes with exact rational mass."""
    _,n,w,_ = count.shape
    out = np.empty((n,w,2),dtype=np.int32)
    for i in range(n):
        sizes = size[i].tolist()
        den = lcm(*(s for s in sizes if s))
        emp = [k*s if k else int(bool(s)) for k,s in zip(r[i].tolist(),sizes,strict=True)]
        # Use unbounded integers for the product of class denominators.
        a = [den//s*v if s else 0 for s,v in zip(sizes,emp,strict=True)]
        b = [den//s*v if s else 0 for s,v in zip(sizes,gt[i].tolist(),strict=True)]
        def wire(z,o):
            return min(65535,max(1,(65536*o+(z+o)//2)//(z+o)))
        def masses(row):
            return (sum(c*v for c,v in zip(row,a)),sum(c*v for c,v in zip(row,b)))
        for j,(left,right) in enumerate(zip(*count[:,i].tolist(),strict=True)):
            u,v = masses(left)
            x,z = masses(right)
            out[i,j] = wire(u,x),wire(v,z)
    return out.reshape(-1,2)


def _record(y,w):
    credits,state = _snapshot(y,w)
    bits,values,known,tree,leaf,extra,direct,r,size,cells,gt,slot,mass = state
    n,m = size.shape
    index = np.arange(n)
    # For each branch split known words by count. Unseen mass follows by
    # subtracting the known leaves from the unconditioned prefix totals.
    count = np.zeros((2,n,w,m),dtype=np.int64)
    main = np.zeros_like(count)
    nodirect = np.zeros_like(count)
    nobits = np.zeros_like(count)
    mask = known.copy()
    for j in range(w):
        for bit in range(2):
            i,k = np.nonzero(mask & (values[:,j]==bit))
            idx = (i,slot[i,k])
            dest = main[bit,:,j]
            numbers = count[bit,:,j]
            np.add.at(numbers,idx,1)
            numbers[:,0] = (1<<(w-j-1))-numbers.sum(axis=1)
            a = leaf[i,k]+extra[i,k]
            np.add.at(dest,idx,a)
            np.add.at(nodirect[bit,:,j],idx,a-16384*direct[i,k])
            np.add.at(nobits[bit,:,j],idx,extra[i,k])
            unseen = tree[bit,:,j]-dest.sum(axis=1)+nobits[bit,:,j].sum(axis=1)
            dest[:,0] = nodirect[bit,:,j,0] = unseen
        mask &= bits[:,j,None]==values[:,j]
    nobits += count*(1+(_EXTRA>>w))
    if (not np.array_equal(main[:,:,0].sum(axis=0),mass)
            or not np.array_equal(count[:,:,0].sum(axis=0),size)
            or min(count.min(),main.min(),nodirect.min(),nobits.min())<0):
        raise ArithmeticError("Inconsistent prefix or leaf")
    prior = credits.cumsum(axis=0,dtype=np.int64)-credits
    online = normalize(prior)[index[:,None],cells]
    def flat(a):
        return a.reshape(2,-1,m)[:,:len(y)]
    return dict(cells=cells,group=np.arange(len(y))//w,online=online,
                main=flat(main),nodirect=flat(nodirect),nobits=flat(nobits),
                uniform=_uniform(count,r,size,gt)[:len(y)])


def features(y):
    y = _bits(y)
    return dict(y=y,rows=[_record(y,w) for w in _WIDTHS])


def _predict(row,weights,mode='main'):
    # At most 2^20+2^17+4096*5*800 tokens times 32768 and the 65536
    # wire scale. All sums including the half-up offset fit signed int64.
    z,o = [np.einsum('ij,ikj->ik',m,weights[row['group']],dtype=np.int64)
           for m in row[mode]]
    total = z+o
    return np.clip((o*65536+total//2)//total,1,65535).astype(np.int32)


def _laws(laws):
    a = np.asarray(laws)
    if (a.ndim!=3 or a.dtype!=np.uint16 or a.shape[1:]!=(16,162)
            or not 1<=len(a)<=140 or (a<128).any() or (a>32768).any()):
        raise ValueError("Invalid spectrum laws")
    return a


def members(f,laws):
    laws = _laws(laws)
    out = np.empty((len(f['y']),len(laws),16),dtype=np.int32)
    for k,row in enumerate(f['rows']):
        out[:,:,k] = _predict(row,laws[:,k][:,row['cells']].transpose(1,0,2))
    return out


def fixed(f):
    out = np.empty((len(f['y']),4,16),dtype=np.int32)
    for k,row in enumerate(f['rows']):
        out[:,[0,3],k] = row['uniform']
        online = row['online']
        out[:,1:3,k] = _predict(row,np.stack([online,np.full_like(online,2048)],axis=1))
    return out


def control_members(f,foreign,local,seed,cache=None):
    if np.shape(foreign)!=(4,16,162) or np.shape(local)!=(16,162):
        raise ValueError("Unexpected control inventory")
    laws = _laws(np.concatenate((np.asarray(local)[None],foreign),axis=0))
    out = np.empty((len(f['y']),12,16),dtype=np.int32)
    out[:,[0,1,3,11]] = fixed(f) if cache is None else cache
    perm = np.random.Generator(np.random.PCG64(seed)).permutation(9)
    for k,row in enumerate(f['rows']):
        c = row['cells']
        shuffled = c//9*9+perm[c%9]
        bank = np.stack([laws[0,k,c],laws[1,k,c],laws[1,k,shuffled],
                         *(laws[j,k,c] for j in range(2,5))],axis=1)
        out[:,[2,4,5,6,7,8],k] = _predict(row,bank)
        for i,mode in enumerate(('nodirect','nobits'),9):
            out[:,i,k] = _predict(row,bank[:,1:2],mode)[:,0]
    return out


def controls(f,foreign,local,seed,cache=None):
    bank = control_members(f,foreign,local,seed,cache)
    return np.column_stack([mixture(f['y'],np.ascontiguousarray(path))
                            for path in bank.transpose(1,0,2)]).astype(np.int32)
