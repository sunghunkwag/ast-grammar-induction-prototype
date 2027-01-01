"""The retrieval-only paths in this comparison have no recipient seed dependence."""
from math import fsum

import numpy as np

from hiring.controls import check
from hiring.stats import _interval, SEEDS
from specialize.score import CHARGE, NATIVE

SINGLE=[1<<i for i in range(8)]
EXTRA=[m for m in range(1,256) if 2<=m.bit_count()<=7]
NULL={m:i+257 for i,m in enumerate(EXTRA)}
BASE=[0,1]+[m+1 for m in (*SINGLE,255)]
FULL=list(range(257))
CONTROL=[0,1]+[NULL.get(m,m+1) for m in range(1,256)]
COMP=(("oracle","pool"),("oracle","ada_delay"),("oracle","null"),("null","ref"),
      ("forward","native"),("forward","ref_fwd"),("forward","null_fwd"),
      ("forward","pool"),("forward","ada_delay"),("external_fwd","external_ref_fwd"),
      ("external","external_ref"),("foreign","all_nine"),("foreign_fwd","all_nine_fwd"),
      ("foreign","self"),("foreign_fwd","self_fwd"),("foreign_fwd","private_fwd"),
      ("foreign_fwd","uniform_fwd"),("foreign_fwd","pool"),("foreign_fwd","ada_delay"))


def assess(row,prices):
    native=np.array([[row["support_"+k],row[k],row[k]] for k in NATIVE],dtype=float)
    def choose(table):
        return float(table[:,1].min()),float(table[table[:,0].argmin(),2])
    row["native"]=choose(native)[1]
    for name,key,menu in (("ref","ref_fwd",BASE),("oracle","forward",FULL),
                          ("null","null_fwd",CONTROL)):
        row[name],row[key]=choose(np.vstack((native,prices[menu])))
    for name,idx in (("foreign",256),("all_nine",503),("self",504),("uniform",0),("private",1)):
        row[name],row[name+"_fwd"]=map(float,prices[idx,1:])
    for name,menu in (("external",FULL),("external_ref",BASE)):
        row[name],row[name+"_fwd"]=choose(prices[menu])
    return row


def stats(rows):
    def total(k):
        return fsum(float(r[k]) for r in rows)
    base=total("pool")
    paid=base+len(rows)*CHARGE
    gain=total("ref")-total("oracle")
    d=dict(pool_bits=base,paid_bits=paid,ref_bits=total("ref"),oracle_bits=total("oracle"),
           gain_bits=gain,opportunity_pct=100*gain/paid,raw_opportunity_pct=100*gain/base,
           improved=sum(float(r["oracle"])<float(r["ref"])-1e-9 for r in rows))
    for a,b in COMP:
        d[a+"_vs_"+b+"_pct"]=100*(total(b)-total(a))/paid
    for k in (*NATIVE,"external","external_ref","external_fwd","external_ref_fwd","forward",
              "ref_fwd","null_fwd","foreign_fwd","self_fwd","all_nine_fwd","private_fwd","uniform_fwd"):
        d[k+"_bpb"]=total(k)/(len(rows)*200)
    return d


def summarize(rows):
    check([(int(r["seed"]),int(r["world"])) for r in rows]==
          [(s,w) for s in SEEDS for w in range(9)],"Panel drift")
    for r in rows:
        check(int(r["steps"])==int(r["support_steps"])==102400 and
              all(len(bytes.fromhex(r[part+k]))==32 for part in ("","support_")
                  for k in ("trace","state")) and
              all(0<float(r[k])<=25600 for a,b in COMP for k in (a,b)) and
              float(r["oracle"])<=float(r["ref"])<=float(r["pool"]),"Bad visit")
    pooled=stats(rows)
    seeds=[stats([r for r in rows if int(r["seed"])==s]) for s in SEEDS]
    homes={str(w):stats([r for r in rows if int(r["world"])==w]) for w in range(9)}
    interval={k:_interval([s[k] for s in seeds]) for k in pooled if k.endswith("_pct")}
    omissions=[stats([r for r in rows if int(r["world"])!=w]) for w in range(9)]
    return dict(pooled=pooled,paired_95=interval,homes=homes,omit_destination=omissions,
                decision="implement" if pooled["opportunity_pct"]>=2. else "omit")
