"""Prequential predictions with reversible merges of private predictive states."""
from operator import index
from typing import NamedTuple

import numpy as np

from pooling.tables import _PRICES, _UNIT


WIDTHS = range(2,34)
BLOCK = 256
UNPAIRED = 8


class _Block(NamedTuple):
    start: int
    width: int
    contexts: np.ndarray
    tap: np.ndarray
    history: np.ndarray
    pairs: np.ndarray
    cells: np.ndarray


def _bits(y):
    y = np.asarray(y)
    if (y.ndim!=1 or not 1<=len(y)<=1600 or y.dtype.kind not in "biuf"
            or not np.all((y==0)|(y==1))):
        raise ValueError("Expected 1 to 1600 binary observations")
    return y.astype(np.int32,copy=False)


def _counts(keys,d,size):
    """Each row describes [0,t). Both visits and changes fit signed 16 bits."""
    prefix = np.zeros((len(d),size,2),dtype=np.int16)
    tick = np.arange(1,len(d))
    prefix[tick,keys[:-1],0] = 1
    prefix[tick,keys[:-1],1] = d[:-1]
    np.cumsum(prefix,axis=0,out=prefix)
    return prefix


def _code(counts,tap):
    """KT counts of changes, inverted to raw probability before rounding."""
    total,positive = counts.astype(np.int32,copy=False).T
    raw = np.where(tap,total-positive,positive)
    den = total+1
    return np.clip(((2*raw+1)*32768+den//2)//den,1,65535)


def _propose(keys,d,size,h):
    """Only complete three-change continuations wholly within [0,h)."""
    triple = 4*d[:h-2]+2*d[1:h-1]+d[2:h]
    counts = np.bincount(8*keys[:h-2]+triple,minlength=8*size).reshape(size,8)
    n = counts.sum(axis=1)
    qualified = np.flatnonzero(n>=2)
    a,b = np.triu_indices(len(qualified),1)
    left,right = qualified[a],qualified[b]
    mass = 2*counts+1
    total = 2*n+8
    numerator = np.abs(mass[left]*total[right,None]-mass[right]*total[left,None]).sum(axis=1)
    distance = numerator/(2*total[left]*total[right])
    # triu_indices visits pairs in lexicographic order. Preserve ties.
    order = np.argsort(distance,kind="stable")
    taken = [False]*size
    chosen = []
    for j,x,y in zip(order.tolist(),left[order].tolist(),right[order].tolist(),strict=True):
        if not (taken[x] or taken[y]):
            taken[x] = taken[y] = True
            chosen.append(j)
            if len(chosen)==len(qualified)//2:
                break
    pairs = np.column_stack((left[chosen],right[chosen]))
    flags = 4*(n[pairs].min(axis=1)>=8)+2*(distance[chosen]<=.25)
    return pairs,flags.astype(np.int8),len(order)


def _pair_ids(size,pairs):
    ids = np.full(size,-1,dtype=np.int32)
    ids[pairs] = np.arange(len(pairs))[:,None]
    return ids


def _gain(y,private,shared,ids,count):
    # 16 bits per symbol at most. The signed sum is bounded by
    # 768 * 16 * 2**49 < 2**63 for either validation or subsequent use.
    if len(y)>768:
        raise ValueError("Unexpected comparison horizon")
    a = _PRICES[np.where(y,private,65536-private)].astype(np.int64)
    b = _PRICES[np.where(y,shared,65536-shared)].astype(np.int64)
    delta = np.zeros(count,dtype=np.int64)
    np.add.at(delta,ids,a-b)
    return delta


def _validate(y,s,start,keys,tap,history,pairs,ids):
    h = start//2
    first = h+s+2
    target = ids[keys[first:start]]
    t = first+np.flatnonzero(target>=0)
    pos = target[target>=0]
    # Remove all observations from the last two proposal ticks through the
    # lag/suffix gap. The first raw sample seen in validation is exactly h.
    adjustment = history[h-2]-history[first]
    k = keys[t]
    partner = np.where(pairs[pos,0]==k,pairs[pos,1],pairs[pos,0])
    own = history[t,k]+adjustment[k]
    combined = own+history[t,partner]+adjustment[partner]
    delta = _gain(y[t],_code(own,tap[t]),_code(combined,tap[t]),pos,len(pairs))
    return delta>0,start-first,len(t)


def _apply(block,pairs,out):
    """Reconsult original histories for both endpoints at every tick."""
    partner = np.full(4*block.width,-1,dtype=np.int32)
    partner[pairs] = pairs[:,::-1]
    tick = np.flatnonzero(partner[block.contexts]>=0)
    own = block.contexts[tick]
    combined = block.history[tick,own]+block.history[tick,partner[own]]
    out[tick] = _code(combined,block.tap[tick])


def _width(y,s,codes,cells,stats,gains,work,blocks):
    tap = np.zeros_like(y)
    tap[s:] = y[:-s]
    d = y^tap
    tick = np.arange(len(y))
    phase = tick%s
    suffix = np.zeros_like(y)
    suffix[1:] = d[:-1]
    suffix[2:] += 2*d[:-2]
    keys = 4*phase+suffix
    for j,(k,size) in enumerate(((np.zeros_like(tick),1),(phase,s),(suffix,4),(keys,4*s))):
        history = _counts(k,d,size)
        codes[:,j] = _code(history[tick,k],tap)
    # Keep the last history, which is indexed by original private contexts.
    codes[:,4] = codes[:,3]
    for start in range(BLOCK,len(y),BLOCK):
        section = slice(start,min(start+BLOCK,len(y)))
        pairs,flags,edges = _propose(keys,d,4*s,start//2)
        ids = _pair_ids(4*s,pairs)
        validation,n,m = _validate(y,s,start,keys,tap,history,pairs,ids)
        labels = flags+validation
        block = _Block(start,s,keys[section],tap[section],history[section],pairs,labels)
        blocks.append(block)
        target = ids[block.contexts]
        work += (start//2-2,edges,n,m,len(pairs),len(target))
        matched = target>=0
        pos = target[matched]
        cells[section][matched] = labels[pos]
        _apply(block,pairs,codes[section,4])
        visits = np.bincount(pos,minlength=len(pairs))
        delta = _gain(y[section][matched],codes[section,3][matched],
                      codes[section,4][matched],pos,len(pairs))
        by_pair = np.column_stack((np.ones_like(visits),visits>0,delta<0,delta>0,visits))
        np.add.at(stats,labels,by_pair)
        # Several widths can accrue a loss on the same tick. Widen before
        # combining across pairs, blocks and widths.
        for cell,value in zip(labels.tolist(),delta.tolist(),strict=True):
            gains[cell] += value


def bank(y):
    """Return raw wire codes, decision cells and causal pairing diagnostics.

    Code columns are global, phase, suffix, separate and paired. Cell 8
    denotes an unavailable action. Stats per cell count proposed, used,
    harmful and helpful pairs and total matched visits. Gains are raw bits
    saved against separate before averaging over widths. Work counts proposal
    windows, candidate edges, all and matched validation ticks, proposed
    pairs and post-boundary ticks summed over widths. Keep the replay cache
    private and discard after pricing the random control.
    """
    y = _bits(y)
    codes = np.empty((len(y),32,5),dtype=np.int32)
    cells = np.full((len(y),32),UNPAIRED,dtype=np.int8)
    stats = np.zeros((8,5),dtype=np.int64)
    gains = [0]*8
    work = np.zeros(6,dtype=np.int64)
    blocks = []
    for i,s in enumerate(WIDTHS):
        _width(y,s,codes[:,i],cells[:,i],stats,gains,work,blocks)
    return dict(codes=codes,cells=cells,stats=stats,work=work,
                gains=np.asarray([v/_UNIT for v in gains]),_blocks=blocks,_y=y.copy())


def random(y,row,mask):
    """Repartition exactly the selected endpoints, counting changed unordered pairs."""
    mask = index(mask)
    if not 0<=mask<256 or not np.array_equal(_bits(y),row["_y"]):
        raise ValueError("Invalid merge mask or different observations")
    q = row["codes"][:,:,3].copy()
    changed = 0
    select = ((mask>>np.arange(8))&1).astype(bool)
    for block in row["_blocks"]:
        selected = block.pairs[select[block.cells]]
        if not len(selected):
            continue
        seed = 91000+256*block.width+block.start//BLOCK
        rng = np.random.Generator(np.random.PCG64(seed))
        pairs = rng.permutation(selected.ravel()).reshape(-1,2)
        ids = _pair_ids(4*block.width,selected)
        changed += int(np.count_nonzero(ids[pairs[:,0]]!=ids[pairs[:,1]]))
        _apply(block,pairs,q[block.start:block.start+BLOCK,block.width-2])
    return q,changed
