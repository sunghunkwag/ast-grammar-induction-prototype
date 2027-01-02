"""Supplementary, query-only comparison of parameter and forecast averages."""
from fractions import Fraction
import re

import numpy as np

from hiring.controls import check
from innovation.report import HOMES
from innovation.screen import sha
from interleave.mix import mixture
from judge.home import price

SOURCES = ("Foreign","Detached","Local")
RULES = ("Parameters","Equal","Adaptive","Best individual")
WINDOWS = ("1–25","26–100","101–200","1–200")
COLUMNS = (246,248,244)
# Eight foreign panels of each kind. The same local group serves all panels.
GROUP = np.column_stack((np.arange(8),8+np.arange(8),np.full(8,16)))


def _groups(training,w):
    check(training.shape==(9,8,2,12,12) and training.dtype==np.int16
          and 0<=w<9 and np.all((training>=-8192)&(training<=8192)),
          "Invalid consensus training bank")
    foreign = training[np.arange(9)!=w].transpose(2,1,0,3,4)
    return np.concatenate((foreign.reshape(16,8,12,12),training[w,None,:,0]))


def _alignment(groups):
    # Scale both quantities by 64. Avoid rounding the centroid to a wire map.
    start = 1024*(2*np.random.default_rng(1729).integers(0,2,size=(12,12))-1)
    d = groups.astype(np.int64)-start
    return np.stack(((d.sum(axis=1)**2).sum(axis=(1,2)),
                     8*(d*d).sum(axis=(1,2,3))),axis=-1)


def _posterior(y,q,p):
    """Maximum difference from the exact, ties-up rounded code over all ticks."""
    mass = [1]*8
    changed = False
    for bit,row,code in zip(y.tolist(),q.tolist(),p.tolist(),strict=True):
        right = [m*c for m,c in zip(mass,row,strict=True)]
        total = sum(mass)
        delta = sum(right)-code*total
        check(abs(delta)<=total,"Adaptive exceeds one code unit from the exact mean")
        changed |= 2*delta>=total or 2*delta < -total
        mass = right if bit else [(m<<16)-r for m,r in zip(mass,right,strict=True)]
    return int(changed)


def _vote(y,paths):
    """Columns contain the parameter mixture, then eight mixed individuals."""
    q = np.ascontiguousarray(paths[:,1:])
    equal = (q.sum(axis=1,dtype=np.int64)+4)//8
    adaptive = mixture(y,q)
    return np.column_stack((paths[:,0],equal,adaptive,q)),_posterior(y,q,adaptive)


def measure(y,training,w,engine):
    """Retain panel × source × rule (then individuals) × cumulative prefix."""
    y = np.asarray(y)
    check(y.shape==(1600,) and ((y==0)|(y==1)).all(),"Invalid consensus query")
    g = _groups(training,w)
    mean = np.stack([engine.average(m) for m in g])
    maps = np.concatenate((mean[:,None],g),axis=1).reshape(-1,12,12)
    bank = engine.members(y,maps)
    mixed = np.column_stack([mixture(y,np.ascontiguousarray(q))
                             for q in bank.transpose(1,0,2)]).reshape(1600,17,9)
    del bank
    costs,hashes,errors = [],[],[]
    for group in mixed.transpose(1,0,2):
        paths,error = _vote(y,group)
        totals = price(y,paths)
        # Check all three prefixes independently with direct probability logs.
        paid = np.where(y[:,None],paths,65536-paths)
        direct = np.cumsum(-np.log2(paid/65536.),axis=0)[[199,799,1599]].T
        check(np.allclose(totals,direct,rtol=1e-12,atol=1e-10),"Consensus price drift")
        costs.append(totals)
        hashes.append([sha(q,"<u2") for q in paths.T])
        errors.append(error)
    return dict(vote_costs=np.asarray(costs)[GROUP],vote_hashes=np.asarray(hashes,dtype="S64")[GROUP],
                vote_alignment=_alignment(g)[GROUP],vote_errors=np.asarray(errors,dtype=np.int64)[GROUP])


def validate(x,a):
    shape = (9,8,3)
    spec = dict(vote_costs=(shape+(11,3),"<f8"),vote_hashes=(shape+(11,),"S64"),
                vote_alignment=(shape+(2,),"<i8"),vote_errors=(shape,"<i8"))
    check(set(k for k in x if k.startswith("vote_"))==set(spec),"Consensus keys")
    for name,(size,dtype) in spec.items():
        v = x[name]
        check(v.shape==size and v.dtype==np.dtype(dtype),"Consensus inventory "+name)
        check((v[:,:,2]==v[:,:1,2]).all(),"Local consensus varies by panel")
    costs,tags = x["vote_costs"],x["vote_hashes"]
    delta = np.diff(costs,axis=-1,prepend=0.)
    check(((delta>0)&(delta<=[1400,4200,5600])).all(),"Invalid consensus price")
    check(np.isin(x["vote_errors"],(0,1)).all(),"Invalid posterior audit")
    check(all(re.fullmatch(rb"[0-9a-f]{64}",v) for v in tags.flat),"Invalid consensus digest")
    for v,key in ((costs,"costs"),(tags,"hashes")):
        paired = a[key][:,:,1][:,:,COLUMNS].swapaxes(0,1)
        check(np.array_equal(v[:,:,:,0][:,np.arange(16)%8],paired),"Consensus parameter "+key)
    for w in range(9):
        groups = _groups(a["training"],w)
        check(np.array_equal(x["vote_alignment"][w],_alignment(groups)[GROUP]),
              "Consensus alignment drift")
        seen,maps = {},{}
        for h,row in zip(tags[w].flat,costs[w].reshape(-1,3),strict=True):
            check(np.array_equal(seen.setdefault(h,row),row),"Consensus price alias")
        for g,t in zip(groups[GROUP].reshape(-1,8,12,12),tags[w].reshape(-1,11),strict=True):
            mean = ((g.sum(axis=0,dtype=np.int64)+4)//8).astype(np.int16)
            for m,h in zip([mean,*g],[t[0],*t[3:]],strict=True):
                check(maps.setdefault(m.tobytes(),h)==h,"Consensus map alias")
            if np.all(t[3:]==t[3]):
                check(np.all(t[1:]==t[3]),"Consensus identical individuals drift")


def _prices(x):
    costs = x["vote_costs"]
    individuals = costs[:,:,:,3:]
    winner = individuals[...,2].argmin(axis=-1)
    best = np.take_along_axis(individuals,winner[...,None,None],axis=3)
    rows = np.concatenate((costs[:,:,:,:3],best),axis=3)
    return np.concatenate((np.diff(rows,axis=-1,prepend=0.),rows[...,2:]),axis=-1)/[25,75,100,200]


def _interval(v):
    rows = []
    for axis,t in ((1,2.306004135204166),(0,2.3646242515927844)):
        means = v.mean(axis=axis)
        half = t*means.std(ddof=1)/np.sqrt(len(means))
        rows.append(f"[{means.mean()-half:+.6f}, {means.mean()+half:+.6f}]")
    return f"{v.mean():+.6f} | "+" | ".join(rows)


def _drop(v):
    return np.stack([np.delete(v,w,axis=0).mean(axis=(0,1)) for w in range(9)])


def _table(out,labels):
    out.extend(["","| "+" | ".join(labels)+" |","| --- |"+" ---: |"*(len(labels)-1)])


def _headroom(out,x,a):
    joint = a["costs"][:,:,1,:,2]
    before = joint[:,:,:247].min(axis=2)
    extra = x["vote_costs"][:,:,0,1:3,2].min(axis=2)
    after = np.minimum(before,extra.T[np.arange(16)%8])
    paid = joint[:,:,0]+5504+51200/65536
    out += ["","## Additional opportunity","",
            "Give Base plus Feature free hindsight fallback against the cheaper whole foreign "
            "Equal or Adaptive path on each of 144 visits. Divide the total saving by pooled "
            "column zero plus 5,504 + 51,200 / 65,536 bits per visit. Remove both charges and "
            "savings of excluded destinations. This comparison cannot authorize implementation."]
    _table(out,("Excluded","Before bits","After bits","Saved bits","Charged bits","Extra %","Wins"))
    for j,name in enumerate(("None",*HOMES)):
        keep = np.arange(9)!=j-1
        b,c,p = (sum(map(Fraction,v[:,keep].flat)) for v in (before,after,paid))
        wins = int((before[:,keep]>after[:,keep]).sum())
        out.append(f"| {name} | {float(b):.6f} | {float(c):.6f} | {float(b-c):.6f} | "
                   f"{float(p):.6f} | {float(100*(b-c)/p):.8f} | {wins} |")


def _comparisons(out,rates,method):
    v = rates[:,:,0,method]
    savings = np.stack((rates[:,:,0,0]-v,rates[:,:,2,method]-v,rates[:,:,1,method]-v),axis=2)
    labels = ("Feature",RULES[method]+" local",RULES[method]+" Detached")
    dropped = _drop(savings)
    combined = np.concatenate((savings.mean(axis=(0,1))[None],dropped))
    passed = (combined[:,:,[2,3]]>0).all(axis=(0,2))
    if passed.all():
        verdict = "Consistent with useful specialization lost by parameter averaging."
    elif passed[0]:
        verdict = "Within-foreign benefit only. The full specialization criterion failed."
    else:
        verdict = "The required savings over the parameter average failed."
    out.extend(["",f"## Foreign {RULES[method]}","",verdict,"",
                "Positive savings favor this foreign mixture. The criterion requires strictly "
                "positive full and last-window savings over all three controls, including all omissions."])
    _table(out,("Control","Bytes","Saved bits/byte","Home 95%","Panel 95%"))
    for j,label in enumerate(labels):
        for k,window in enumerate(WINDOWS):
            out.append(f"| {label} | {window} | {_interval(savings[:,:,j,k])} |")
    _table(out,("Excluded","Bytes",*labels))
    for name,values in zip(HOMES,dropped,strict=True):
        for k,window in enumerate(WINDOWS):
            out.append(f"| {name} | {window} | "+" | ".join(f"{u:+.6f}" for u in values[:,k])+" |")


def render(x,a):
    validate(x,a)
    rates = _prices(x)
    out = ["# Averaging maps or averaging predictions?", "",
           "This [supplement](../CONSENSUS.md) reuses the primary queries. Each home has "
           "eight historical panels, each used by two seeds. Local repeats across all panels. "
           "Average each panel and destination equally. Intervals are descriptive paired 95% "
           "Student intervals over nine destination means or eight panel means. Queries and "
           "histories overlap, limiting inference. Best individual selects one complete trajectory "
           "by final cost with ties to the first. Its earlier windows include hindsight.",
           "", "## Disjoint and complete query costs"]
    _table(out,("Source","Method","Bytes","Bits/byte","Home 95%","Panel 95%"))
    for s,m,k in np.ndindex(3,4,4):
        out.append(f"| {SOURCES[s]} | {RULES[m]} | {WINDOWS[k]} | {_interval(rates[:,:,s,m,k])} |")
    for method in (1,2):
        _comparisons(out,rates,method)
    _headroom(out,x,a)
    out.extend(["","## Alignment","",
                "Squared norm of the unrounded mean displacement divided by mean squared "
                "displacement from initialization, for each panel. A zero denominator is "
                "undefined. Small values indicate geometric cancellation. The prediction "
                "comparisons change private compute and access to individual maps, so they "
                "cannot isolate destructive interference."])
    _table(out,("Destination","Source",*[str(i) for i in range(1,9)]))
    for w,name in enumerate(HOMES):
        for s,source in enumerate(SOURCES):
            ratios = [f"{n/d:.6f}" if d else "undefined" for n,d in x["vote_alignment"][w,:,s]]
            out.append(f"| {name} | {source} | "+" | ".join(ratios)+" |")
    out.extend(["","## Work and checks","",
                "Each group uses 1,024 historical bytes and existing training. Parameters "
                "requires one 288-byte map and 15,808 bytes of binary64 readouts. Equal and "
                "Adaptive each require eight maps (2,304 bytes), 126,464 bytes of readouts and "
                "eight width mixtures per tick, plus the final combination. Figures exclude "
                "temporary buffers, input history and mixture state. A query uses 204,800 "
                "width updates per ensemble versus 25,600 per parameter average. These are "
                "unmatched private costs and the tariff waives them.","",
                "Each reconstruction shares individual paths across rules, repeated seeds and "
                "local panels. Nine destinations × 17 groups × nine maps × 1,600 ticks × 16 widths "
                "gives 35,251,200 readout updates. Each pass prices 1,683 paths at three prefixes. "
                "All 244,800 Adaptive outputs were within one unit of their exact integer-product "
                f"posterior means. The maximum rounded code discrepancy was {x['vote_errors'].max()}. "
                "All Parameters hashes and prefixes matched the primary archive. See "
                "[reproduction and accounting](../REPRODUCE.md).",""])
    return "\n".join(out)
