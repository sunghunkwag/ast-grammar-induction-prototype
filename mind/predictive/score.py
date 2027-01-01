"""Reprice the fixed-readout opportunity from public scalar receipts."""
from math import fsum, isfinite

from hiring.controls import check
from hiring.stats import SEEDS, _interval

CHARGE=5504+51200/65536
REF=("pool","ada_self","ada_delay")
FIT=("constant","direct","spatial","lag64")
ALL=FIT+("lag63","lag65","state","shuffle")


def visit(r):
    def cost(k):
        return float(r[k])
    native=min(map(cost,REF))
    low=min(native, *(cost(k+"_lower") for k in FIT))
    high=min(native, *(cost(k+"_value") for k in FIT))
    state=cost("state_value")
    values=dict(raw=cost("pool"),paid=cost("pool")+CHARGE,reference=high,loss=state,
                lower=max(0.,low-state),upper=max(0.,high-cost("state_lower")),
                ideal=max(0.,high-state),signed=high-state,
                error=cost("sse"),null_error=cost("zero_sse"))
    for label,suffix in (("fit","_value"),("forward","_forward")):
        for k in (*REF,*ALL):
            if k!="state":
                values[label+"_vs_"+k]=cost(k if k in REF else k+suffix)-cost("state"+suffix)
        values[label+"_lag64_over_neighbors"]=.5*(cost("lag63"+suffix)+cost("lag65"+suffix))-cost("lag64"+suffix)
    return values


def totals(rows):
    sums={k:fsum(r[k] for r in rows) for k in rows[0]}
    result={k+"_pct":100*v/sums["paid"] for k,v in sums.items()
            if k not in ("raw","paid","reference","loss","error","null_error")}
    result.update(raw_bits=sums["raw"],paid_bits=sums["paid"],reference_bits=sums["reference"],
                  candidate_bits=sums["loss"],raw_ideal_pct=100*sums["ideal"]/sums["raw"],
                  voice_mse_reduction_pct=100*(1-sums["error"]/sums["null_error"]))
    return result


def summarize(rows):
    keys=set()
    calls,uncapped,steps=0,0,0
    for r in rows:
        key=(int(r["seed"]),int(r["world"]),r["phase"])
        check(key not in keys and int(r["steps"])==102400 and int(r["rank"]) in range(3)
              and 0<=float(r["norm"])<=.95000001, "Invalid or duplicate trial")
        keys.add(key)
        steps+=int(r["steps"])
        check(all(len(bytes.fromhex(r[k]))==32 for k in ("trace","baseline","final_sha256","map_sha256")),
              "Bad digest")
        for k in ALL:
            check(0<=float(r[k+"_lower"])<=float(r[k+"_value"])+1e-8 and
                  isfinite(float(r[k+"_value"])), "Invalid convex bound")
            if key[2]!="support":
                check(0<float(r[k+"_forward"])<1e8,"Invalid forward score")
            calls+=int(r[k+"_calls"])
            uncapped+=int(r[k+"_ok"])
    check(keys=={(s,w,t) for s in SEEDS for w in range(9) for t in ("support","query","shift")},
          "Missing visits")
    out=dict(steps=steps,fits=len(rows)*len(ALL),converged=uncapped,evaluations=calls,
             transition_fits=144,forward_scores=288*len(ALL))
    for phase in ("query","shift"):
        panel={(int(r["seed"]),int(r["world"])):visit(r) for r in rows if r["phase"]==phase}
        pooled=totals(list(panel.values()))
        seeds=[totals([panel[s,w] for w in range(9)]) for s in SEEDS]
        homes={str(w):totals([panel[s,w] for s in SEEDS]) for w in range(9)}
        ci={k:_interval([x[k] for x in seeds]) for k in pooled if k.endswith("_pct")}
        out[phase]=dict(pooled=pooled,paired_95=ci,homes=homes)
    q=out["query"]["pooled"]
    out["decision"]="implement" if q["lower_pct"]>=2 else "omit" if q["upper_pct"]<2 else "refine"
    return out
