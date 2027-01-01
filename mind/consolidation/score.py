"""Score delayed consolidation policies separately from the exhaustive hindsight search."""
from fractions import Fraction
from math import fsum

import numpy as np

from hiring.controls import check
from hiring.stats import _interval
from innovation.score import group, select
from consolidation import controls
from specialize.score import CHARGE


PREFIX = (25,100,200)
GROUPS = ("never_commit","delayed_commit","positive_credit","private_commit","consolidate",
          "shuffle_credit","local_commit","no_credit","no_return","no_size_commit","invert_credit")
LABELS = controls.LABELS + GROUPS + ("optimal_commit",)
_FORWARD = len(LABELS)-1
WINDOWS = ("allow","recent","private_regime")+tuple(name for name in GROUPS if name!="consolidate")

MENUS = {name:[i] for i,name in enumerate(LABELS[:_FORWARD])}
MENUS["native"] = list(range(7))
MENUS["previous"] = list(range(103))
for prefix,start in (("",0),("restricted_",6)):
    base = list(range(start,107))
    MENUS[prefix+"base"] = base
    MENUS[prefix+"full"] = base+[107]
    MENUS[prefix+"null"] = base+[108]

PAIRS = (("full","base"),("full","null"),("null","base"),
         ("restricted_full","restricted_base"),("restricted_full","restricted_null"),
         ("restricted_null","restricted_base"),("previous","native"),
         ("full","pool"),("full","delayed"),("consolidate","base"),
         ("delayed_commit","allow"),("positive_credit","delayed_commit"),
         ("positive_credit","allow"),("private_commit","positive_credit"),
         ("private_commit","allow"),("private_commit","private_regime"),
         ("local_commit","private_commit")) + tuple(
    (a,b) for a in ("base","full","null","consolidate") for b in ("previous","native")) + tuple(
    ("consolidate",name) for name in LABELS[:_FORWARD] if name!="consolidate")


def _bound(query):
    """Compare complete query paths. Only the primary rule and the oracle enter."""
    reference = query[:,:107].min(axis=1)
    return reference,np.minimum(reference,query[:,[107,114]].min(axis=1))


def stats(c,h):
    """Choose on full support once, breaking ties by column order."""
    n = len(c)
    picks = {name:select(c,menu) for name,menu in MENUS.items()}
    raw = fsum(picks["pool"][0])
    paid = raw+n*CHARGE
    query = c[:,1,:,2]
    ref,expanded = _bound(query)
    gain = fsum(ref-expanded)
    best = fsum(query[:,114])
    out = dict(pool_bits=raw,paid_bits=paid,ref_bits=fsum(ref),oracle_bits=fsum(expanded),
               gain_bits=gain,opportunity_pct=100*gain/paid,raw_opportunity_pct=100*gain/raw,
               improved=int(np.count_nonzero(expanded<ref)),optimal_commit_bits=best,
               optimal_commit_bpb200=best/(n*200))

    chosen = {}
    for name,(_,costs,columns) in picks.items():
        chosen[name] = h[np.arange(n),1,columns]
        for j,size in enumerate(PREFIX):
            out[f"{name}_bpb{size}"] = fsum(costs[:,j])/(n*size)
    for prefix in ("","restricted_"):
        for menu,rule in (("full","consolidate"),("null","shuffle_credit")):
            out[f"{prefix}{menu}_{rule}_selected"] = int(
                np.count_nonzero(picks[prefix+menu][2]==LABELS.index(rule)))
    for a,b in PAIRS:
        out[f"oracle_{a}_vs_{b}_pct"] = 100*fsum(picks[b][0]-picks[a][0])/paid
        out[f"forward_{a}_vs_{b}_pct"] = 100*fsum(picks[b][1][:,2]-picks[a][1][:,2])/paid
        out[f"{a}_changed_{b}"] = int(np.count_nonzero(chosen[a]!=chosen[b]))
    return out


def _windows(costs,control):
    """Mean bits saved per byte by Consolidate in each nonoverlapping query window."""
    delta = costs[:,:,1,LABELS.index(control)]-costs[:,:,1,107]
    values = np.diff(delta,axis=-1,prepend=0.)/[25,75,100]
    rows = []
    for x in values.transpose(2,0,1):
        seed = _interval(x.mean(axis=1).tolist())
        homes = x.mean(axis=0)
        omit = (homes.sum()-homes)/8
        rows.append(dict(seed=seed,panel=group(seed["pairs"]),homes=homes.tolist(),
                         omit=[float(omit.min()),float(omit.max())]))
    return rows


def summarize(costs,hashes):
    """Score every paired visit and test the gate with exact archived charges."""
    width = len(LABELS)
    check(costs.shape==(16,9,2,width,3) and hashes.shape==costs.shape[:-1]
          and costs.dtype==np.float64 and hashes.dtype==np.dtype("S64"),"Incomplete panel")
    increments = np.diff(costs,axis=-1,prepend=0.)
    check(np.isfinite(costs).all() and np.all(increments>0)
          and np.all(increments<=[3200,9600,12800]),"Invalid prefix prices")

    def aggregate(c,h):
        return stats(c.reshape(-1,2,width,3),h.reshape(-1,2,width))

    pooled = aggregate(costs,hashes)
    seeds = [aggregate(c,h) for c,h in zip(costs,hashes,strict=True)]
    homes = [aggregate(costs[:,w],hashes[:,w]) for w in range(9)]
    omit = [aggregate(np.delete(costs,w,axis=1),np.delete(hashes,w,axis=1)) for w in range(9)]
    ci = {k:_interval([s[k] for s in seeds]) for k in pooled
          if k.endswith("_pct") or "_bpb" in k}
    visits = hashes.reshape(-1,width)
    distinct = sum(len(set(row)) for row in visits)
    causal = sum(len(set(row[:_FORWARD])) for row in visits)
    query_distinct = sum(len(set(row[:_FORWARD])) for row in hashes[:,:,1].reshape(-1,width))

    query = costs[:,:,1,:,2].reshape(-1,width)
    paid = len(query)*Fraction(CHARGE)+sum(map(Fraction,query[:,0].tolist()))
    ref,expanded = _bound(query)
    gain = sum(map(Fraction,ref.tolist()))-sum(map(Fraction,expanded.tolist()))
    return dict(pooled=pooled,homes=homes,without_weather=omit[3],paired_95=ci,
                grouped_95={k:group(v["pairs"]) for k,v in ci.items()},
                omit_ranges={k:[min(r[k] for r in omit),max(r[k] for r in omit)] for k in ci},
                distinct_within=distinct,duplicate_within=hashes.size-distinct,
                distinct_causal=causal,duplicate_causal=len(visits)*_FORWARD-causal,
                distinct_query=query_distinct,duplicate_query=len(query)*_FORWARD-query_distinct,
                windows={k:_windows(costs,k) for k in WINDOWS},
                decision="implement" if 50*gain>=paid else "omit")
