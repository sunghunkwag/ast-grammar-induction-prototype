"""External causal pricing of overlapping proposals from private transition graphs."""
import numpy as np

from interleave.mix import mixture
from judge.novelty import _bits, _WIDTHS, _EXTRA, _wire


def _votes(words, size, rewire=False):
    """All observed structural vote counts for the next vertex.

    Only the preceding sequence is provided. The same target permutation
    applies to the entire list of edge occurrences, including duplicates.
    """
    x = words[-1]
    source, dest = words[:-1], words[1:]
    if rewire:
        dest = np.roll(dest, -(len(dest)//2))
    edges = np.bincount(source*size + dest, minlength=size*size).reshape(size, size)
    direct, reverse = edges[x], edges[:,x]
    peers = np.zeros(size, dtype=np.int64)
    if direct.any():
        adj = edges > 0
        successors = adj[x]
        shared = adj[:,successors].sum(axis=1)
        shared[x] = 0
        # Each u != x votes for its neighbors y once per shared successor z.
        # Disallow y == z by subtracting one per other incoming neighbor.
        peers = shared @ adj - successors * (adj.sum(axis=0)-1)
    return direct, reverse, peers


def _graph(words, size, rewire):
    n = len(words)
    vote = np.zeros((n, size, 4), dtype=np.int64)
    context = np.zeros(n, dtype=np.int64)
    hit = words[:,None] == np.arange(size)
    vote[1:,:,0] = np.cumsum(hit[:-1], axis=0)
    for i in range(1,n):
        d,r,p = _votes(words[:i], size, rewire)
        vote[i,:,1],vote[i,:,2],vote[i,:,3] = d,r,p
        if not rewire:
            strength = int(d.sum())
            repeated = int(vote[i-1,words[i-1],1] > 0)
            context[i] = (4*((strength>0)+(strength>=2)+(strength>=5))
                          + 2*repeated + int(np.count_nonzero(r)>=2))
    return vote,context


def _prefix(bits, entries, votes):
    """Integer mass for each bit continuation, before applying fallbacks."""
    n,w = bits.shape
    mass = np.empty((2,n,w,5), dtype=np.int64)
    # B allocates one token per word, plus recursively divided extra tokens.
    previous = np.zeros_like(bits)
    previous[1:] = bits[:-1]
    changes = np.zeros_like(bits)
    changes[2:] = (bits[1:-1] != bits[:-2]).cumsum(axis=0)
    m = np.maximum(0,np.arange(n)-1)
    denominator = 2*m+2
    extra = np.full(n,_EXTRA)
    matches = np.ones(votes.shape[:2],dtype=bool)
    for j in range(w):
        flipped = changes[:,j]
        a = 2*np.where(previous[:,j],m-flipped,flipped)+1
        one = (a*extra + denominator//2)//denominator
        half = 1 << (w-1-j)
        mass[0,:,j,0] = half+extra-one
        mass[1,:,j,0] = half+one
        extra = np.where(bits[:,j],one,extra-one)

        value = (entries >> (w-1-j)) & 1
        for side in range(2):
            keep = matches & (value == side)
            mass[side,:,j,1:] = np.einsum("ij,ijk->ik",keep,votes)
        matches &= bits[:,j,None] == value
    if np.any(mass < 0):
        raise ArithmeticError("Negative proposal votes")
    return mass


def _fallback(mass, omit=None):
    """Return proposal numerators and denominators, with one optional removal."""
    m = mass.copy()
    w = m.shape[2]
    if omit == 0:
        m[:,:,:,0] = 1 << np.arange(w-1,-1,-1)
    elif omit is not None:
        m[:,:,:,omit] = 0
    for k in range(1,5):
        empty = m[:,:,0,k].sum(axis=0) == 0
        m[:,empty,:,k] = m[:,empty,:,0 if k == 1 else 1]
    return m, m[:,:,0].sum(axis=0)


def _credits(bits, mass, total):
    """All pairwise comparisons are exact. Products below 2^42 fit int64."""
    realised = mass[bits[:,-1],np.arange(len(bits)),-1]
    cross = realised[:,:,None]*total[:,None,:]
    winner = (cross>=cross.transpose(0,2,1)).all(axis=-1)
    return (winner * (60//winner.sum(axis=1,keepdims=True))).astype(np.uint16)


def _base(y,w):
    bits = np.pad(y,(0,-len(y)%w)).reshape(-1,w)
    # Compress column storage. Unobserved words have no structural votes.
    entries,words = np.unique(bits @ (1 << np.arange(w-1,-1,-1)),return_inverse=True)
    votes,context = _graph(words,len(entries),False)
    raw = _prefix(bits,entries,votes)
    prepared = _fallback(raw)
    credit = _credits(bits,*prepared)
    if len(y)%w:
        credit[-1] = 0
    return bits,entries,words,raw,prepared,context,credit


def counts(y):
    """Credit the best complete-group probabilities at the prior contexts."""
    y = _bits(y)
    out = np.zeros((16,16,5),dtype=np.uint16)
    for k,w in enumerate(_WIDTHS):
        context,credit = _base(y,w)[-2:]
        np.add.at(out[k],context,credit)
    return out


def normalize(counts, volume=1):
    """Smoothed frequencies with positive integer weights and stable remainder ties."""
    x = np.asarray(counts)
    if (x.ndim<1 or x.shape[-1]!=5 or x.dtype.kind not in "iu" or (x<0).any()
            or (x>64*800*60).any() or np.ndim(volume) or not 0<volume<=8
            or int(volume)!=volume):
        raise ValueError("Invalid credit table or volume")
    num = x.astype(np.int64)+60*int(volume)
    q,r = np.divmod(4091*num,num.sum(axis=-1,keepdims=True))
    order = np.argsort(-r,axis=-1,kind="stable")
    q += np.argsort(order,axis=-1) < 4091-q.sum(axis=-1,keepdims=True)
    return (q+1).astype(np.uint16)


def _record(y,w):
    bits,entries,words,raw,prepared,ctx,credit = _base(y,w)
    index = np.arange(len(bits))
    prior = np.zeros((len(ctx)+1,16,5),dtype=np.int64)
    prior[index+1,ctx] = credit
    online = normalize(prior.cumsum(axis=0)[index,ctx])
    rewired,_ = _graph(words,len(entries),True)
    replaced = _fallback(_prefix(bits,entries,rewired))

    def expand(pair):
        mass,total = pair
        return mass.reshape(2,-1,5)[:,:len(y)], total

    mass = raw.reshape(2,-1,5)[:,:len(y)]
    total = raw[:,:,0,:].sum(axis=0)
    group = np.arange(len(y))//w
    direct = (mass[:,:,2]+mass[:,:,0]/total[group,0])/(total[group,2]+1)
    return dict(group=group,context=ctx,online=online,standard=expand(prepared),
                direct=_wire(*direct),rewired=expand(replaced),
                removals=[expand(_fallback(raw,j)) for j in range(5)])


def features(y):
    y = _bits(y)
    return dict(y=y, rows=[_record(y,w) for w in _WIDTHS])


def _laws(tables):
    a = np.asarray(tables)
    if (a.ndim!=4 or not 1<=len(a)<=140 or a.shape[1:]!=(16,16,5) or a.dtype!=np.uint16
            or not a.all() or not (a.sum(axis=3)==4096).all()):
        raise ValueError("Invalid proposal table")
    return a


def _predict(row, weights, proposals):
    """Inputs are groups by laws by proposal. Add terms in registered order."""
    mass,total = proposals
    group = row["group"]
    score = np.zeros((2,len(group),weights.shape[1]),dtype=np.float64)
    for k in range(5):
        score += mass[:,:,k,None]*weights[group,:,k]/total[group,None,k]
    return _wire(*score)


def members(f,laws):
    laws = _laws(laws)
    out = np.empty((len(f["y"]),len(laws),16),dtype=np.int32)
    for k,row in enumerate(f["rows"]):
        weights = laws[:,k].transpose(1,0,2)[row["context"]]
        out[:,:,k] = _predict(row,weights,row["standard"])
    return out


def fixed(f):
    """Direct, privately refitted and uniform graph forecasts."""
    out = np.empty((len(f["y"]),3,16),dtype=np.int32)
    for k,row in enumerate(f["rows"]):
        online = row["online"]
        out[:,0,k] = row["direct"]
        out[:,1:,k] = _predict(row,np.stack([online,np.ones_like(online)],axis=1),
                              row["standard"])
    return out


def control_members(f,foreign,local,seed,cache=None):
    laws = _laws(np.stack([foreign,local]))
    out = np.empty((len(f["y"]),12,16),dtype=np.int32)
    out[:,[0,1,3]] = fixed(f) if cache is None else cache
    shuffle = np.random.Generator(np.random.PCG64(seed)).permutation(16)
    for k,row in enumerate(f["rows"]):
        ctx = row["context"]
        weights = laws[0,k,ctx]
        bank = np.stack([laws[1,k,ctx],weights,laws[0,k,shuffle[ctx]]],axis=1)
        out[:,[2,4,11],k] = _predict(row,bank,row["standard"])
        for i,proposal in enumerate((row["rewired"],*row["removals"]),5):
            out[:,i,k] = _predict(row,weights[:,None],proposal)[:,0]
    return out


def controls(f,foreign,local,seed,cache=None):
    bank = control_members(f,foreign,local,seed,cache)
    return np.column_stack([mixture(f["y"],np.ascontiguousarray(row))
                            for row in bank.transpose(1,0,2)]).astype(np.int32)
