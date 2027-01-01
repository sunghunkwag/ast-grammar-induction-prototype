"""Rebuild proposal decisions independently and price disjoint pair interventions."""
from itertools import combinations
from math import log2

import numpy as np

from hiring.controls import check


_UNIT = 1<<49
_COST = (0,)+tuple(int((16-log2(k))*_UNIT) for k in range(1,65536))


def _wire(counts,tap):
    # Counts here hold zeros and ones, rather than total visits and changes.
    twice = ((2*counts[1-tap]+1)*65536)//(counts[0]+counts[1]+1)
    return min(65535,max(1,(twice+1)//2))


def _loss(q,y):
    return _COST[q if y else 65536-q]


def _together(x,z):
    return x[0]+z[0],x[1]+z[1]


def _match(keys,d,s,h):
    """Enumerate and sort exact-ratio candidate edges using integer counts."""
    counts = [[0]*8 for _ in range(4*s)]
    for t in range(h-2):
        counts[keys[t]][4*d[t]+2*d[t+1]+d[t+2]] += 1
    visits = [sum(row) for row in counts]
    active = {i for i,n in enumerate(visits) if n>=2}
    edges = []
    for a,b in combinations(sorted(active),2):
        x,z = visits[a]+4,visits[b]+4
        top = sum(abs((2*u+1)*z-(2*v+1)*x) for u,v in zip(counts[a],counts[b],strict=True))
        edges.append((top/(4*x*z),a,b))
    pairs,flags = [],[]
    for distance,a,b in sorted(edges):
        if a in active and b in active:
            active.difference_update((a,b))
            pairs.append((a,b))
            flags.append(4*(min(visits[a],visits[b])>=8)+2*(distance<=.25))
    return pairs,flags,len(edges),[[sum(row[:4]),sum(row[4:])] for row in counts]


def _validate(raw,tap,keys,d,s,start,work):
    """Price on the later observations only, with the complete proposal samples as prior."""
    half = start//2
    pairs,labels,edges,local = _match(keys,d,s,half)
    member = {v:i for i,pair in enumerate(pairs) for v in pair}
    gains = [0]*len(pairs)
    ticks = range(half+s+2,start)
    used = 0
    for t in ticks:
        k = keys[t]
        if k in member:
            i = member[k]
            a,b = pairs[i]
            separate = _wire(local[k],tap[t])
            shared = _wire(_together(local[a],local[b]),tap[t])
            gains[i] += _loss(separate,raw[t])-_loss(shared,raw[t])
            used += 1
        local[k][d[t]] += 1
    work += (half-2,edges,len(ticks),used,len(pairs),min(256,len(raw)-start))
    return pairs,[cell+(v>0) for cell,v in zip(labels,gains,strict=True)],member


def _block_gain(positions,delta,mid,merged,optimal,fresh):
    """Assign forecasts for a single pair. Fresh uses only completed first-half prices."""
    early = [t for t in positions if t<mid]
    later = [t for t in positions if t>=mid]
    first = sum(delta[t] for t in early)
    if first>0:
        for t in later:
            fresh[t] = merged[t]
    late = sum(delta[t] for t in later)
    if first+late>0:
        for t in positions:
            optimal[t] = merged[t]
    return first,late,len(later)


def reconstruct(y,row):
    """Return separate hindsight and forward paths, price grids and pair counts.

    The fragment length is known at entry. A pair that wins the first half
    but never reappears does not count as a later tie. Price arithmetic uses
    signed Python integers through the full fixed-width reduction.
    """
    y = np.asarray(y)
    check(y.ndim==1 and 1<=len(y)<=1600 and y.dtype.kind in "biuf" and
          np.all((y==0)|(y==1)) and np.array_equal(y,row["_y"]),"Different observations")
    raw = y.astype(int).tolist()
    n = len(raw)
    check(row["codes"].shape==(n,32,5) and row["cells"].shape==(n,32),"Invalid bank")
    boundaries = range(256,n,256)
    second = np.zeros(n,dtype=bool)
    midpoints = {}
    for start in boundaries:
        end = min(n,start+256)
        midpoints[start] = start+(end-start)//2
        second[midpoints[start]:end] = True
    optimal = np.empty((n,32),dtype=np.int32)
    fresh = np.empty_like(optimal)
    totals = np.empty((32,2),dtype=np.uint64)
    counts = np.zeros((32,8),dtype=np.int64)
    first = np.zeros(32)
    late = np.zeros(32)
    work = np.zeros(6,dtype=np.int64)
    stats = np.zeros((8,5),dtype=np.int64)
    gains = [0]*8
    blocks = iter(row["_blocks"])
    for j,s in enumerate(range(2,34)):
        tap = ([0]*s+raw)[:n]
        d = [v^z for v,z in zip(raw,tap,strict=True)]
        keys = [4*(t%s)+(2*d[t-2] if t>1 else 0)+(d[t-1] if t else 0) for t in range(n)]
        private = [[0,0] for _ in range(4*s)]
        base,merged,delta,assignment = [],[],[],[]
        member = {}
        which = {}
        for t,bit in enumerate(raw):
            if t in boundaries:
                pairs,labels,member = _validate(raw,tap,keys,d,s,t,work)
                block = next(blocks,None)
                check(block is not None and block.width==s and block.start==t and
                      block.pairs.tolist()==[list(p) for p in pairs] and
                      block.cells.tolist()==labels and block.contexts.tolist()==keys[t:t+256] and
                      block.tap.tolist()==tap[t:t+256],"Changed proposal, lag or validation")
                positions = [[] for _ in pairs]
                which[t] = labels,positions
            k = keys[t]
            single = shared = _wire(private[k],tap[t])
            cell = 8
            if k in member:
                i = member[k]
                a,b = pairs[i]
                shared = _wire(_together(private[a],private[b]),tap[t])
                positions[i].append(t)
                cell = labels[i]
            base.append(single)
            merged.append(shared)
            delta.append(_loss(single,bit)-_loss(shared,bit))
            assignment.append(cell)
            private[k][d[t]] += 1
        check(np.array_equal(base,row["codes"][:,j,3]) and np.array_equal(merged,row["codes"][:,j,4])
              and np.array_equal(assignment,row["cells"][:,j]),"Changed private prediction or cell")
        optimal[:,j] = fresh[:,j] = base
        first_sum = late_sum = advantage = 0
        for start,(labels,positions) in which.items():
            for cell,visits in zip(labels,positions,strict=True):
                x,z,reused = _block_gain(visits,delta,midpoints[start],merged,optimal[:,j],fresh[:,j])
                full = x+z
                gains[cell] += full
                stats[cell] += (1,bool(visits),full<0,full>0,len(visits))
                advantage += max(0,full)
                again = x>0 and reused>0
                counts[j] += (1,bool(visits),full>0,x>0,again,again and z>0,again and z<0,again and z==0)
                if x>0:
                    first_sum += x
                    late_sum += z
        first[j],late[j] = first_sum/_UNIT,late_sum/_UNIT
        def price(codes):
            return sum(_loss(q,bit) for q,bit in zip(codes,raw,strict=True))
        original = price(base)
        winner = price(optimal[:,j].tolist())
        check(winner==original-advantage and price(fresh[:,j].tolist())==original-late_sum,
              "Disjoint gain identity")
        totals[j] = original,winner
    check(next(blocks,None) is None and np.array_equal(work,row["work"]) and
          np.array_equal(stats,row["stats"]) and np.array_equal([g/_UNIT for g in gains],row["gains"]),
          "Changed pairing work or per-cell prices")
    return dict(optimal=optimal,fresh=fresh,totals=totals,second=second,counts=counts,first=first,late=late)
