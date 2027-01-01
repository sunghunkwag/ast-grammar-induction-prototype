"""One fixed implementation decision and matched diagnostics on prior support."""
from fractions import Fraction
from math import fsum

import numpy as np

from hiring.controls import check
from hiring.stats import _interval
from innovation.score import group,select
from specialize.score import CHARGE

PREFIX=(25,100,200)
MENUS=dict(pool=[0],delayed=[1],fresh=[5],neutral=[6],native=range(7),
           base=range(55),full=range(79),null=[*range(55),*range(79,103)])
for i,name in enumerate(("uniform","adaptive","foreign","shuffled","local_long")):
    MENUS[name]=range(7+24*i,31+24*i)
for name,original,first in (("fresh",[4,5,6],8),("neutral",[6],16)):
    for rule in ("base","full","null","uniform","adaptive","foreign","shuffled","local_long"):
        MENUS[name+"_"+rule]=[i for i in MENUS[rule] if i in original or (i>=7 and (i-7)%24>=first)]
ABLATED={"freeze":72,"reset":96}
PAIRS=(("full","base"),("full","null"),("full","delayed"),("full","pool"),("base","native"),
       ("foreign","uniform"),("foreign","adaptive"),("foreign","shuffled"),("foreign","local_long"),
       ("foreign","delayed"),("local_long","adaptive"))+tuple(
       (prefix+"_"+a,prefix+"_"+b) for prefix in ("fresh","neutral")
       for a,b in (("full","base"),("full","null"),("foreign","uniform"),("foreign","adaptive"),
                   ("foreign","shuffled"),("foreign","local_long")))
EXTRA=(("foreign","freeze"),("foreign","reset"))


def stats(c,h):
    n=len(c)
    idx=np.arange(n)
    picks={k:select(c,menu) for k,menu in MENUS.items()}
    for name,offset in ABLATED.items():
        fixed=picks["foreign"][2]+offset
        picks[name]=(None,c[idx,1,fixed],fixed)
    oracle={k:fsum(picks[k][0]) for k in MENUS}
    forward={k:fsum(v[1][:,2]) for k,v in picks.items()}
    raw=oracle["pool"]
    paid=raw+n*CHARGE
    saved=oracle["base"]-oracle["full"]
    out=dict(pool_bits=raw,paid_bits=paid,ref_bits=oracle["base"],oracle_bits=oracle["full"],
             gain_bits=saved,opportunity_pct=100*saved/paid,raw_opportunity_pct=100*saved/raw,
             improved=int((picks["full"][0]<picks["base"][0]).sum()))
    for k,(_,rates,choices) in picks.items():
        for j,size in enumerate(PREFIX):
            out[k+"_bpb"+str(size)]=fsum(rates[:,j])/(n*size)
        if k in ("full","fresh_full","neutral_full"):
            out[k+"_foreign_selected"]=int((choices>=55).sum())
    for a,b in PAIRS+EXTRA:
        if (a,b) in PAIRS:
            out["oracle_"+a+"_vs_"+b+"_pct"]=100*(oracle[b]-oracle[a])/paid
        out["forward_"+a+"_vs_"+b+"_pct"]=100*(forward[b]-forward[a])/paid
        out[a+"_changed_"+b]=int((h[idx,1,picks[a][2]]!=h[idx,1,picks[b][2]]).sum())
    return out


def summarize(costs,hashes,scales):
    check(costs.shape==(16,9,2,175,3) and hashes.shape==(16,9,2,175) and
          scales.shape==(16,9,3),"Incomplete panel")
    increments=np.diff(costs,axis=-1,prepend=0.)
    check(np.all(increments>0) and np.all(increments<=[3200,9600,12800]),"Bad prices")
    def aggregate(c,h):
        return stats(c.reshape(-1,2,175,3),h.reshape(-1,2,175))
    p=aggregate(costs,hashes)
    seeds=[aggregate(c,h) for c,h in zip(costs,hashes,strict=True)]
    homes=[aggregate(costs[:,w],hashes[:,w]) for w in range(9)]
    omit=[aggregate(np.delete(costs,w,axis=1),np.delete(hashes,w,axis=1)) for w in range(9)]
    ci={k:_interval([row[k] for row in seeds]) for k in p if k.endswith("_pct") or "_bpb" in k}
    raw=costs[:,:,1,0,2].ravel()
    ref=costs[:,:,1,:55,2].min(axis=2).ravel()
    full=costs[:,:,1,:79,2].min(axis=2).ravel()
    paid=sum(Fraction(float(x))+Fraction(CHARGE) for x in raw)
    gain=sum(Fraction(float(x))-Fraction(float(y)) for x,y in zip(ref,full,strict=True))
    return dict(pooled=p,homes=homes,paired_95=ci,
                grouped_95={k:group(v["pairs"]) for k,v in ci.items()},
                omit_ranges={k:[min(v[k] for v in omit),max(v[k] for v in omit)] for k in ci},
                distinct_within=sum(len(set(row)) for row in hashes.reshape(-1,175)),
                distinct_scales=[len(np.unique(scales[:,:,j])) for j in range(3)],
                decision="implement" if 50*gain>=paid else "omit")
