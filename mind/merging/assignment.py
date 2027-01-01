"""Disjoint matching witnesses and a certified directed assignment upper bound."""
from hashlib import sha256

import numpy as np
from scipy.optimize import linear_sum_assignment


_SCALE = 1<<(49-20)


def _ceiling(gains):
    # Adding _SCALE-1 before division could overflow int64. After division
    # each nonnegative price is at most 2**34 for this input type.
    q,r = np.divmod(np.maximum(gains,0),_SCALE)
    return q+(r!=0)


def _dual(a,p):
    """Verify a proposed assignment via integer column-price differences."""
    n = len(a)
    rows = np.arange(n)
    if p.shape!=(n,) or p.dtype.kind not in "iu" or not np.array_equal(np.sort(p),rows):
        raise ValueError("Expected a permutation of columns")
    matched = a[rows,p]
    # For a tight matched edge, u[i] = matched[i]-v[p[i]]. Every
    # remaining edge imposes v[j] >= v[p[i]]+a[i,j]-matched[i].
    # With no positive cycle a longest path needs at most n-1 steps.
    # Including self edges in each update retains all earlier prices.
    diff = a-matched[:,None]
    v = np.zeros(n,dtype=np.int64)
    for _ in range(n):
        new = (diff+v[p,None]).max(axis=0)
        if np.array_equal(v,new):
            break
        v = new
    # All potentials are bounded by n*2**34 for n<=132. Check coverage and
    # exact primal-dual equality separately from the numerical optimizer.
    u = (a-v).max(axis=1) if n else v.copy()
    primal = sum(matched.tolist())
    dual = sum(u.tolist())+sum(v.tolist())
    if (np.any(u[:,None]+v<a) or not np.array_equal(u+v[p],matched) or primal!=dual):
        raise ValueError("Assignment is not certified by integer dual prices")
    return u,v,primal,dual


def _greedy(gains):
    """Highest positive weight first. Preserve lexicographic order on ties."""
    left,right = np.triu_indices(len(gains),1)
    active = np.flatnonzero(gains[left,right]>0)
    order = active[np.argsort(-gains[left[active],right[active]],kind="stable")]
    used = [False]*len(gains)
    pairs = []
    for a,b in zip(left[order].tolist(),right[order].tolist(),strict=True):
        if not (used[a] or used[b]):
            used[a] = used[b] = True
            pairs.append((a,b))
    return sorted(pairs)


def _line(gains,nodes):
    """Maximum exact weight on a path. On ties leave its last edge out."""
    earlier = best = (0,())
    for i,j in zip(nodes,nodes[1:]):
        candidate = earlier[0]+int(gains[i,j])
        previous = best
        if candidate>best[0]:
            best = (candidate,earlier[1]+((min(i,j),max(i,j)),))
        earlier = previous
    return best


def _cycles(gains,p):
    """Optimize on each cycle, considering both choices for the closing edge."""
    seen = set()
    chosen = []
    count = odd = 0
    for start in range(len(p)):
        if start in seen:
            continue
        nodes = []
        i = start
        while i not in seen:
            seen.add(i)
            nodes.append(i)
            i = int(p[i])
        # A fixed point is unmatched. A transposition offers just one edge.
        if len(nodes)==1:
            continue
        best,pairs = _line(gains,nodes)
        if len(nodes)>=3:
            count += 1
            odd += len(nodes)%2
            # The first vertex is the smallest one in this cycle. Use
            # the assignment direction and omit the last edge on ties.
            tail = nodes[-1]
            inner,inside = _line(gains,nodes[1:-1])
            if inner+int(gains[start,tail])>best:
                pairs = inside+((start,tail),)
        chosen.extend(pairs)
    return sorted(chosen),count,odd


def solve(gains):
    """Price witnesses in 2^-49 bits, certify the directed optimum in 2^-20 bits.

    The directed objective must be halved to bound an undirected matching.
    The digest commits to n, the original symmetric matrix in row-major
    order, the permutation, and row and column prices, all as little-endian
    signed 64-bit integers. No stream or context identity is returned.
    """
    g = np.asarray(gains)
    if (g.ndim!=2 or g.shape[0]!=g.shape[1] or len(g)>132 or g.dtype!=np.int64 or
            np.any(g.diagonal()!=0) or not np.array_equal(g,g.T)):
        raise ValueError("Expected a symmetric int64 matrix with zero diagonal and at most 132 vertices")
    a = _ceiling(g)
    rows,p = linear_sum_assignment(a,maximize=True)
    if not np.array_equal(rows,np.arange(len(g))):
        raise ValueError("Incomplete assignment")
    u,v,objective,dual = _dual(a,p)
    greedy = _greedy(g)
    cycle,cycles,odd = _cycles(g,p)
    for pairs in (greedy,cycle):
        vertices = {x for pair in pairs for x in pair}
        if (len(vertices)!=2*len(pairs) or any(i>=j or g[i,j]<=0 for i,j in pairs) or
                2*sum(int(g[pair]) for pair in pairs)>objective*_SCALE):
            raise ValueError("Invalid matching witness")
    h = sha256()
    for array in ([len(g)],g,p,u,v):
        h.update(np.asarray(array,dtype="<i8").tobytes())
    return dict(greedy=greedy,cycle=cycle,objective=objective,dual=dual,
                cycles=cycles,odd=odd,certificate=h.hexdigest())
