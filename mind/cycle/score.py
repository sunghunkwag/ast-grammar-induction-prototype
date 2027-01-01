"""Opportunity and forward pricing from the independently replayable losses."""
from math import fsum

import numpy as np

from hiring.controls import check
from hiring.stats import _interval, SEEDS
from judge.cycle import LABELS

NAMES=("pool","ada_self","ada_delay")+LABELS
REF=tuple(range(132))
NEW=tuple(range(132,386))
FULL=REF+NEW
RANDOM=REF+tuple(range(386,640))
OFF=REF+tuple(i for i in NEW if int(NAMES[i][5:])%8)
SETS={"ref":REF,"full":FULL,"random":RANDOM,"off":OFF}
CHARGE=5504+51200/65536


def choice(v,ids):
    return min(ids,key=v.__getitem__)


def stats(pairs):
    pool=fsum(q[0] for _,q in pairs)
    paid=pool+CHARGE*len(pairs)
    out=dict(pool_bits=pool,paid_bits=paid)
    for tag in ("oracle","forward"):
        pick={k:[choice(q if tag=="oracle" else s,ids) for s,q in pairs]
              for k,ids in SETS.items()}
        costs={k:fsum(q[i] for i,(_,q) in zip(ix,pairs,strict=True)) for k,ix in pick.items()}
        out.update({tag+"_"+k+"_bits":v for k,v in costs.items()})
        out[tag+"_uses_phase"]=sum(i in NEW for i in pick["full"])
        out[tag+"_multiple8"]=sum(i in NEW and int(NAMES[i][5:])%8==0 for i in pick["full"])
        saving=costs["ref"]-costs["full"]
        out[tag+"_incremental_pct"]=100*saving/paid
        out[tag+"_raw_pct"]=100*saving/pool
        out[tag+"_vs_pool_pct"]=100*(pool-costs["full"])/paid
        out[tag+"_vs_random_pct"]=100*(costs["random"]-costs["full"])/paid
        out[tag+"_excluding8_pct"]=100*(costs["ref"]-costs["off"])/paid
    return out


def summarize(rows,losses):
    check(losses.shape==(288,len(NAMES)) and len(NAMES)==640 and
          np.all((losses>0)&(losses<=25600)),"Invalid loss panel")
    visits={}
    for r,values in zip(rows,losses,strict=True):
        seed,w,tag=int(r["seed"]),int(r["world"]),r["phase"]
        key=seed,w,tag
        check(key not in visits and int(r["steps"])==102400 and 0<int(r["unique"])<=640
              and len(bytes.fromhex(r["trace"]))==len(bytes.fromhex(r["state"]))==32,"Bad receipt")
        visits[key]=values.tolist()
        if seed!=1:
            check(visits[key][3:386]==visits[1,w,tag][3:386],"A data-only option changed by seed")
    pairs={(s,w):(visits[s,w,"support"],visits[s,w,"query"]) for s in SEEDS for w in range(9)}
    pooled=stats(list(pairs.values()))
    homes={str(w):stats([pairs[s,w] for s in SEEDS]) for w in range(9)}
    held={str(w):stats([v for (_,h),v in pairs.items() if h!=w]) for w in range(9)}
    seeds=[stats([pairs[s,w] for w in range(9)]) for s in SEEDS]
    ci={k:_interval([s[k] for s in seeds]) for k in pooled if k.endswith("_pct")}
    return dict(pooled=pooled,paired_95=ci,homes=homes,without_one_home=held,
                decision="implement" if pooled["oracle_incremental_pct"]>=2 else "omit",
                steps=288*102400,paths=len(NAMES)*288,unique_within_visits=sum(int(r["unique"]) for r in rows))
