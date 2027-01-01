"""Selection on prior supports and disclosed blocks, separated from the hindsight gate."""
from math import fsum

import numpy as np

from hiring.controls import check
from hiring.stats import SEEDS, _interval
from neighborhood.retrieve import METRICS, NATIVE
from specialize.score import CHARGE

MENUS={"":np.arange(260),"_ref":np.arange(132),"_null":np.r_[0:132,260:388]}
RULES=("held","own","adaptive","scratch")
FORWARD=tuple(rule+s for s in MENUS for rule in RULES)
COMPARISONS=(("oracle","pool"),("oracle","ada_delay"),("oracle","null"),
             ("null","reference"),("borrowed","private"),("borrowed","uniform"),
             ("borrowed","permuted"),("combined","private"),("combined","borrowed"),
             ("combined","shuffled_mix"),("adaptive","held"),("adaptive","scratch"),
             ("held","own"),*((k,"pool") for k in METRICS),
             *((k,k+s) for s in ("_ref","_null") for k in RULES),
             *((k,n) for n in ("pool","ada_delay") for k in RULES))
PREFIXES=(("25",1),("100",4),("",8))


def select(query,prior,menu,online):
    costs=prior.copy()
    paid=[]
    for block in query:
        j=menu[costs[menu].argmin()]
        paid.append(block[j])
        if online:
            costs+=block
    return np.cumsum(paid)


def visit(row,blocks,own,other):
    loss=blocks.sum(axis=0)
    for name,menu in zip(("oracle","reference","null"),MENUS.values(),strict=True):
        row[name]=float(loss[menu].min())
    for i,k in enumerate(METRICS):
        row[k]=float(loss[4+i*64:4+(i+1)*64].min())
    for j,k in enumerate(NATIVE):
        for suffix,end in PREFIXES[:-1]:
            row[k+suffix]=float(blocks[:end,j].sum())
    for suffix,menu in MENUS.items():
        for rule,source,online in (("held",other,False),("own",own,False),
                                   ("adaptive",other/8,True),("scratch",np.zeros_like(other),True)):
            paid=select(blocks,source,menu,online)
            for label,end in PREFIXES:
                row[rule+suffix+label]=float(paid[end-1])
    return row


def stats(rows):
    def total(key):
        return fsum(float(r[key]) for r in rows)
    raw=total("pool")
    paid=raw+len(rows)*CHARGE
    gain=total("reference")-total("oracle")
    out=dict(pool_bits=raw,paid_bits=paid,reference_bits=total("reference"),oracle_bits=total("oracle"),
             gain_bits=gain,opportunity_pct=100*gain/paid,raw_opportunity_pct=100*gain/raw,
             improved=sum(float(r["oracle"])<float(r["reference"])-1e-9 for r in rows))
    for a,b in COMPARISONS:
        out[a+"_vs_"+b+"_pct"]=100*(total(b)-total(a))/paid
    for k in (*NATIVE,*FORWARD):
        for suffix,end in PREFIXES:
            out[k+"_bpb"+str(end*25)]=total(k+suffix)/(len(rows)*end*25)
    return out


def summarize(rows):
    check([(int(r["seed"]),int(r["world"])) for r in rows]==
          [(s,w) for s in SEEDS for w in range(9)],"Panel mismatch")
    for r in rows:
        check(int(r["steps"])==int(r["support_steps"])==102400 and
              all(len(bytes.fromhex(r[part+k]))==32 for part in ("support_","")
                  for k in ("state","trace","prior","codes")) and
              r["prior"]==r["support_prior"] and
              all(0<float(r[k])<=25600 for k in (*NATIVE,*METRICS,*FORWARD)) and
              all(0<int(r[part+"distinct"])<=388 and 0<int(r[part+"schedules"])<=6
                  for part in ("support_","")),"Invalid visit")
        ref=min(float(r[k]) for k in (*NATIVE,"uniform","private"))
        check(abs(float(r["reference"])-ref)<1e-8 and
              abs(float(r["oracle"])-min(ref,float(r["borrowed"]),float(r["combined"])))<1e-8
              and abs(float(r["null"])-min(ref,float(r["permuted"]),float(r["shuffled_mix"])))<1e-8,
              "Bad search or reference")
    pooled=stats(rows)
    pairs=[stats([r for r in rows if int(r["seed"])==s]) for s in SEEDS]
    homes={str(w):stats([r for r in rows if int(r["world"])==w]) for w in range(9)}
    ci={k:_interval([s[k] for s in pairs]) for k in pooled if k.endswith("_pct") or "_bpb" in k}
    return dict(pooled=pooled,paired_95=ci,homes=homes,steps=144*204800,
                unique_priors=len({r["prior"] for r in rows}),
                distinct=sum(int(r[k+"distinct"]) for k in ("","support_") for r in rows),
                schedules=sum(int(r[k+"schedules"]) for k in ("","support_") for r in rows),
                decision="implement" if pooled["opportunity_pct"]>=2. else "omit")
