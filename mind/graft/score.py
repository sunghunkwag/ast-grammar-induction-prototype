"""One decision on pooled charged savings. Intervals are paired across fixed seeds."""
from math import fsum

from hiring.controls import check
from hiring.stats import SEEDS, _interval
from specialize.score import CHARGE, NATIVE

REFERENCE=(*NATIVE,"global_mask","bank")
PATHS=("oracle","global_mask","bank","raw","random","held","local","shuffled",
       "held_bank","adaptive","scratch")
COMPARISONS=(("oracle","global_mask"),("oracle","bank"),("oracle","pool"),
             ("oracle","ada_delay"),("oracle","random"),("oracle","raw"),
             ("held","held_bank"),("held","shuffled"),("held","local"),("local","pool"),
             ("held","pool"),("held","ada_delay"),("adaptive","held"),("adaptive","scratch"),
             ("adaptive","pool"),("adaptive","ada_delay"),("scratch","pool"))


def stats(rows):
    def total(key):
        return fsum(float(r[key]) for r in rows)
    raw=total("pool")
    paid=raw+len(rows)*CHARGE
    ref=[min(float(r[k]) for k in REFERENCE) for r in rows]
    gain=fsum(max(0.,v-float(r["oracle"])) for r,v in zip(rows,ref))
    out=dict(pool_bits=raw,paid_bits=paid,reference_bits=fsum(ref),oracle_bits=total("oracle"),
             gain_bits=gain,opportunity_pct=100*gain/paid,raw_opportunity_pct=100*gain/raw,
             signed_pct=100*(fsum(ref)-total("oracle"))/paid,
             improved=sum(float(r["oracle"])<v-1e-9 for r,v in zip(rows,ref)),
             occupied=total("occupied")/len(rows),unique=total("unique")/len(rows))
    for a,b in COMPARISONS:
        out[a+"_vs_"+b+"_pct"]=100*(total(b)-total(a))/paid
    for k in PATHS:
        out[k+"_reuse"]=total(k+"_shared")/(12800*len(rows))
    return out


def summarize(rows):
    check(len(rows)==144 and {(int(r["seed"]),int(r["world"])) for r in rows}==
          {(s,w) for s in SEEDS for w in range(9)},"Partial or duplicate panel")
    for r in rows:
        check(int(r["steps"])==int(r["support_steps"])==102400 and
              all(len(bytes.fromhex(r[part+k]))==32 for part in ("support_","")
                  for k in ("state","trace","signals")) and
              all(0<float(r[k])<=25600 for k in (*NATIVE,*PATHS)) and
              all(0<=int(r[k+"_shared"])<=12800 for k in PATHS),"Invalid visit")
        check(1<=int(r["unique"])<=256 and 1<=int(r["occupied"])<=128 and
              float(r["oracle"])<=min(float(r[k]) for k in
                                      ("transfer","cold","global_mask","bank","local","held",
                                       "shuffled","held_bank"))+1e-8,"Invalid optimizer")
    pooled=stats(rows)
    pairs=[stats([r for r in rows if int(r["seed"])==s]) for s in SEEDS]
    homes={str(w):stats([r for r in rows if int(r["world"])==w]) for w in range(9)}
    ci={k:_interval([s[k] for s in pairs]) for k in pooled if k.endswith(("_pct","_reuse"))}
    return dict(pooled=pooled,paired_95=ci,homes=homes,steps=144*204800,
                decision="implement" if pooled["opportunity_pct"]>=2. else "omit")
