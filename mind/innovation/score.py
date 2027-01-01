"""Price fixed filter trajectories and decisions made on a preceding support."""
from fractions import Fraction
from math import fsum, sqrt
from statistics import fmean, stdev

import numpy as np

from hiring.controls import check
from hiring.stats import _interval
from specialize.score import CHARGE, NATIVE

LABELS = (*NATIVE, *(f"{k}_{slot}" for k in
           ("identity", *(f"{v}_{d}" for v in ("local","foreign","permuted") for d in (1,4,16)))
           for slot in (0,14)))
MENUS = dict(pool=[0], delayed=[1], native=range(4),
             identity=range(4,6), local=range(6,12), foreign=range(12,18),
             permuted=range(18,24), base=range(12), full=range(18),
             null=[*range(12),*range(18,24)], fresh_base=range(4,12),
             fresh_full=range(4,18), fresh_null=[*range(4,12),*range(18,24)])
CONTRASTS = (("full","base"),("full","null"),("full","pool"),("full","delayed"),
             ("foreign","local"),("foreign","permuted"),("foreign","identity"),
             ("local","identity"),("permuted","identity"),("fresh_full","fresh_base"),
             ("fresh_full","fresh_null"),("foreign","delayed"),("full","native"))
LENGTHS=(25,100,200)


def select(costs,menu):
    ids=np.asarray(menu)
    support=costs[:,0,:,2][:,ids]
    query=costs[:,1,:,2][:,ids]
    index=ids[support.argmin(axis=1)]
    paid=costs[np.arange(len(costs)),1,index]
    return query.min(axis=1),paid,index


def prices(c,h):
    out={}
    oracle={}
    forward={}
    chosen={}
    for k,menu in MENUS.items():
        best,bits,index=select(c,menu)
        chosen[k]=index
        oracle[k]=fsum(best)
        forward[k]=fsum(bits[:,2])
        for j,n in enumerate(LENGTHS):
            out[k+"_bpb"+str(n)]=fsum(bits[:,j])/(len(bits)*n)
    raw=oracle["pool"]
    paid=raw+CHARGE*len(c)
    saved=oracle["base"]-oracle["full"]
    out.update(pool_bits=raw,paid_bits=paid,ref_bits=oracle["base"],oracle_bits=oracle["full"],
               gain_bits=saved,opportunity_pct=100*saved/paid,raw_opportunity_pct=100*saved/raw)
    for a,b in CONTRASTS:
        for kind,measure in (("oracle",oracle),("forward",forward)):
            out[f"{kind}_{a}_vs_{b}_pct"]=100*(measure[b]-measure[a])/paid
    out["improved"]=int((c[:,1,:18,2].min(axis=1)<c[:,1,:12,2].min(axis=1)).sum())
    idx=np.arange(len(c))
    for a,b in (("full","base"),("fresh_full","fresh_base"),("foreign","local"),
                ("foreign","identity"),("foreign","permuted")):
        out[a+"_changed_vs_"+b]=int((h[idx,1,chosen[a]]!=h[idx,1,chosen[b]]).sum())
    out["foreign_selected"]=int((chosen["full"]>=12).sum())
    out["novel_forecasts"]=sum(len(set(row[12:18])-set(row[:12])) for row in h[:,1])
    return out


def group(values):
    # Each of the eight training panels occurs at seeds j and j+8.
    means=[(values[i]+values[i+8])/2 for i in range(8)]
    center=fmean(means)
    delta=2.3646242515927844*stdev(means)/sqrt(8)
    return dict(lower=center-delta,upper=center+delta,means=means)


def summarize(costs,hashes,filters):
    check(costs.shape==(16,9,2,24,3) and hashes.shape==(16,9,2,24)
          and filters.shape==(16,9,10),"Incomplete panel")
    increments=np.diff(costs,axis=-1,prepend=0.)
    check(np.isfinite(costs).all() and np.all(increments>0) and
          np.all(increments<=[3200,9600,12800]),"Invalid prefix costs")
    def aggregate(c,h):
        return prices(c.reshape(-1,2,24,3),h.reshape(-1,2,24))
    p=aggregate(costs,hashes)
    seeds=[aggregate(c,h) for c,h in zip(costs,hashes,strict=True)]
    homes=[aggregate(costs[:,w],hashes[:,w]) for w in range(9)]
    omit=[aggregate(np.delete(costs,w,axis=1),np.delete(hashes,w,axis=1)) for w in range(9)]
    ci={k:_interval([r[k] for r in seeds]) for k in p if k.endswith("_pct") or "_bpb" in k}
    panels={k:group(v["pairs"]) for k,v in ci.items()}
    raw=costs[:,:,1,0,2].ravel()
    base=costs[:,:,1,:12,2].min(axis=2).ravel()
    best=costs[:,:,1,:18,2].min(axis=2).ravel()
    saved=sum(Fraction(float(x))-Fraction(float(y)) for x,y in zip(base,best,strict=True))
    paid=sum(Fraction(float(x))+Fraction(CHARGE) for x in raw)
    return dict(pooled=p,paired_95=ci,grouped_95=panels,homes=homes,
                omit_ranges={k:[min(s[k] for s in omit),max(s[k] for s in omit)] for k in ci},
                labels=list(LABELS),unique_by_path=[len(np.unique(hashes[:,:,1,j])) for j in range(24)],
                unique_filters=[len(np.unique(filters[:,:,j])) for j in range(10)],
                distinct_within=sum(len(set(r)) for r in hashes.reshape(-1,24)),
                decision="implement" if 50*saved>=paid else "omit")
