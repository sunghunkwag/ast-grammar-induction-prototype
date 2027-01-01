"""Exact chronological group observations for the transition capacity bound."""
from operator import index

import numpy as np


def _inputs(y,s):
    bits = np.asarray(y)
    if (bits.ndim!=1 or not 1<=len(bits)<=1600 or bits.dtype.kind not in "biuf"
            or not np.all((bits==0)|(bits==1))):
        raise ValueError("Expected 1 to 1600 binary observations")
    s = index(s)
    if not 2<=s<=33:
        raise ValueError("Expected width from 2 through 33")
    return list(map(int,bits)),int(s)


def _overlap(lo,hi,total):
    """Intersect a span interval with quartiles on a grid of 4*total units."""
    return [max(0,min(4*hi,(j+1)*total)-max(4*lo,j*total)) for j in range(4)]


def groups(y,s):
    """Give (previous membership numerators, joint numerators, denominator).

    Each emission divided by the denominator is the conditional probability of
    all observed positions in this group given a quartile. The previous vector
    normalizes by its own sum. Group one uses a uniform placeholder.
    """
    bits,s = _inputs(y,s)
    hits = [0]*s
    previous = [0]*s
    histogram = [1]*(s+1)  # twice the half-smoothed counts
    last = [1]*4
    rows = []
    for start in range(0,len(bits),s):
        order = sorted(range(s),key=lambda i:(-hits[i],i))
        raw = bits[start:start+s]
        changed = [bit!=previous[i] for i,bit in enumerate(raw)]
        extent = max((r for r,i in enumerate(order,1) if i<len(raw) and changed[i]),
                     default=0)
        total = sum(histogram)
        lo = sum(histogram[:extent])
        hi = lo+histogram[extent]
        membership = _overlap(lo,hi,total)
        if len(raw)==s:
            # Only the observed span is possible. Its lower ranks are free.
            shift = s-1-max(0,extent-1)
            emission = [v<<shift for v in membership]
        else:
            # For a partial prefix every larger unobserved rank can also be
            # the final changed rank. Count only observed, unconstrained bits.
            emission = [0]*4
            free = 0
            lo = 0
            for k,mass in enumerate(histogram):
                if k==extent or (k>extent and order[k-1]>=len(raw)):
                    share = _overlap(lo,lo+mass,total)
                    for j in range(4):
                        emission[j] += share[j]<<(s-1-free)
                if k>0 and order[k-1]<len(raw):
                    free += 1
                lo += mass
        rows.append((last,emission,total<<(s-1)))
        if len(raw)==s:
            for i,change in enumerate(changed):
                hits[i] += change
            histogram[extent] += 2
            previous = raw
            last = membership
    return rows


def verify(y,s,rows,previous,likelihood):
    """Compare integer reconstruction with the other implementation's joint paths."""
    bits,s = _inputs(y,s)
    n = len(bits)
    p,q = np.asarray(previous),np.asarray(likelihood)
    if (len(rows)!=(n+s-1)//s or p.shape!=(n,4) or q.shape!=(n,4,2)
            or not np.isfinite(p).all() or not np.isfinite(q).all()):
        raise ValueError("Unexpected group evidence")
    members = []
    emitted = []
    ends = []
    for i,(prev,emission,den) in enumerate(rows):
        if (len(prev)!=4 or len(emission)!=4 or type(den) is not int or den<=0
                or any(type(x) is not int or x<0 for x in (*prev,*emission))
                or sum(prev)==0 or sum(emission)==0 or max(emission)>den
                or (i==0 and list(prev)!=[1]*4)):
            raise ValueError("Malformed integer evidence")
        members.append([x/sum(prev) for x in prev] if i else [0.]*4)
        emitted.append([x/den for x in emission])
        ends.append(min(n,(i+1)*s)-1)
    if not np.array_equal(p,np.repeat(members,s,axis=0)[:n]):
        raise ValueError("Previous quartile membership changed")
    # A complete group has just one possible span. A partial group may sum
    # multiple binary64 contributions, so allow a small relative error only.
    assigned = q[ends,:,[bits[t] for t in ends]]
    if not np.allclose(assigned,emitted,atol=0,rtol=1e-14):
        raise ValueError("Observed group likelihood changed")
    return True
