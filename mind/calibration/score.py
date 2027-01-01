"""Frozen full-visit comparisons. All forward choices depend on earlier support."""
from fractions import Fraction
from math import fsum

import numpy as np

from hiring.controls import check
from hiring.stats import _interval,SEEDS
from innovation.score import group
from specialize.score import CHARGE

KINDS=("bins","local","two_local","foreign","both","permuted","shuffled_pair")
MENUS=dict(pool=np.array([0]),delayed=np.array([1]),native=np.arange(6),base=np.arange(174),
           full=np.arange(318),null=np.r_[0:174,318:462])
for name in ("base","full","null"):
    m=MENUS[name]
    MENUS["fresh_"+name]=m[(m>=4)&((m<6)|((m-6)%24>=12))]
for i,key in enumerate(KINDS):
    MENUS[key]=np.arange(6,30) if not i else np.arange(30+(i-1)*72,30+i*72)
PAIRS=(("full","base"),("full","null"),("full","pool"),("full","delayed"),("full","native"),
       ("fresh_full","fresh_base"),("fresh_full","fresh_null"),("both","two_local"),
       ("both","shuffled_pair"),("both","local"),("both","foreign"),("foreign","local"),
       ("foreign","permuted"),("foreign","bins"),("local","bins"),("bins","native"))
PREFIX=(25,100,200)


def choose(row,support,query,hashes):
    for name,ids in MENUS.items():
        winner=int(ids[support[ids,2].argmin()])
        row[name+"_best"]=float(query[ids,2].min())
        row[name+"_path"]=winner
        for j,n in enumerate(PREFIX):
            row[name+"_"+str(n)]=float(query[winner,j])
    for a,b in (("full","base"),("fresh_full","fresh_base"),("both","two_local"),("foreign","local")):
        row[a+"_changed_"+b]=int(hashes[row[a+"_path"]]!=hashes[row[b+"_path"]])
    return row


def stats(rows):
    def total(k):
        return fsum(float(r[k]) for r in rows)
    n=len(rows)
    raw=total("pool_200")
    paid=raw+n*CHARGE
    gain=total("base_best")-total("full_best")
    out=dict(pool_bits=raw,paid_bits=paid,ref_bits=total("base_best"),oracle_bits=total("full_best"),
             gain_bits=gain,opportunity_pct=100*gain/paid,raw_opportunity_pct=100*gain/raw,
             improved=sum(float(r["full_best"])<float(r["base_best"]) for r in rows),
             new_selection=sum(int(r["full_path"])>=174 for r in rows),
             distinct=int(total("distinct")+total("support_distinct")),
             fresh_new_selection=sum(int(r["fresh_full_path"])>=174 for r in rows))
    for k in rows[0]:
        if "_changed_" in k:
            out[k]=int(total(k))
    for a,b in PAIRS:
        for when,k in (("oracle","_best"),("forward","_200")):
            out[when+"_"+a+"_vs_"+b+"_pct"]=100*(total(b+k)-total(a+k))/paid
    for name in MENUS:
        for size in PREFIX:
            out[name+"_bpb"+str(size)]=total(name+"_"+str(size))/(size*n)
    return out


def summarize(rows):
    check([(int(r["seed"]),int(r["world"])) for r in rows]==
          [(s,w) for s in SEEDS for w in range(9)],"Missing, repeated or disordered visits")
    for r in rows:
        for k in ("","support_"):
            check(int(r[k+"steps"])==153600 and 1<=int(r[k+"distinct"])<=462
                  and all(len(bytes.fromhex(r[k+name]))==32 for name in
                          ("trace","state","fresh","decoded")),"Invalid native receipt")
        for name,ids in MENUS.items():
            rates=[float(r[name+"_"+str(n)]) for n in PREFIX]
            check(0<rates[0]<=3200 and 0<rates[1]-rates[0]<=9600 and
                  0<rates[2]-rates[1]<=12800 and int(r[name+"_path"]) in ids
                  and 0<float(r[name+"_best"])<=rates[2],"Invalid prefix or price")
    p=stats(rows)
    seeds=[stats(rows[i:i+9]) for i in range(0,144,9)]
    homes=[stats(rows[w::9]) for w in range(9)]
    omit=[stats([r for r in rows if int(r["world"])!=w]) for w in range(9)]
    ci={k:_interval([v[k] for v in seeds]) for k in p if k.endswith("_pct") or "_bpb" in k}
    def exact(k):
        return sum(Fraction(float(r[k])) for r in rows)
    paid=exact("pool_200")+144*Fraction(CHARGE)
    gain=exact("base_best")-exact("full_best")
    return dict(pooled=p,homes=homes,paired_95=ci,
                grouped_95={k:group(r["pairs"]) for k,r in ci.items()},
                omit_ranges={k:[min(r[k] for r in omit),max(r[k] for r in omit)] for k in ci},
                decision="implement" if 50*gain>=paid else "omit")
