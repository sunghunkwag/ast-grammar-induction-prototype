"""Decision and paired diagnostics, expressed as percentages of original pool charges."""
from math import fsum, isfinite

from hiring.controls import check
from hiring.stats import SEEDS, _interval

CHARGE=5504+51200/65536
KINDS=("win","raw","random")
NATIVE=("pool","ada_delay","transfer","cold")
PATHS=("oracle","private","root","raw","random","held","held_private","shuffled",
       "local","adaptive","scratch")
COMPARISONS=(("oracle","pool"),("oracle","private"),("oracle","ada_delay"),
             ("oracle","root"),("oracle","raw"),("oracle","random"),("private","pool"),
             ("held","pool"),("held","ada_delay"),("held","held_private"),("held","shuffled"),
             ("held","local"),("local","pool"),("adaptive","scratch"),("adaptive","pool"),
             ("adaptive","ada_delay"),("adaptive","held"),("scratch","pool"))


def stats(rows):
    def total(k):
        return fsum(float(r[k]) for r in rows)
    raw=total("pool")
    paid=raw+len(rows)*CHARGE
    ref=[min(float(r[k]) for k in (*NATIVE,"private")) for r in rows]
    gain=fsum(max(0.,v-float(r["oracle"])) for r,v in zip(rows,ref))
    out=dict(pool_bits=raw,paid_bits=paid,reference_bits=fsum(ref),oracle_bits=total("oracle"),
             gain_bits=gain,opportunity_pct=100*gain/paid,raw_opportunity_pct=100*gain/raw,
             signed_pct=100*(fsum(ref)-total("oracle"))/paid,
             improved=sum(float(r["oracle"])<v-1e-9 for r,v in zip(rows,ref)))
    for a,b in COMPARISONS:
        out[a+"_vs_"+b+"_pct"]=100*(total(b)-total(a))/paid
    for a in PATHS:
        out[a+"_reuse"]=total(a+"_shared")/(1600*len(rows))
    return out


def summarize(rows):
    check(len(rows)==144 and {(int(r["seed"]),int(r["world"])) for r in rows}==
          {(s,w) for s in SEEDS for w in range(9)},"Not the registered panel")
    for r in rows:
        check(int(r["steps"])==int(r["support_steps"])==102400 and
              all(len(bytes.fromhex(r[k]))==32 for k in ("trace","state","support_trace","support_state"))
              and all(0<float(r[k])<=25600 for k in (*NATIVE,*PATHS)),"Bad visit")
        check(int(r["private_shared"])==int(r["held_private_shared"])==0 and
              all(0<=int(r[k+"_shared"])<=1600 for k in PATHS) and
              float(r["oracle"])<=min(float(r[k]) for k in ("private","pool","root"))+1e-8,
              "Bad tree or comparison")
    pooled=stats(rows)
    pairs=[stats([r for r in rows if int(r["seed"])==s]) for s in SEEDS]
    homes={str(w):stats([r for r in rows if int(r["world"])==w]) for w in range(9)}
    ci={k:_interval([s[k] for s in pairs]) for k in pooled if k.endswith(("_pct","_reuse"))}
    return dict(pooled=pooled,paired_95=ci,homes=homes,steps=144*204800,
                distinct=sum(int(r["distinct"]) for r in rows),
                decision="implement" if pooled["opportunity_pct"]>=2. else "omit")
