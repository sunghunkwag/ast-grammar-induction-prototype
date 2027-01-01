"""External retrieval diagnostics. No observations are shared between recipients."""
from hashlib import sha256

import numpy as np

from hiring.controls import check
from judge.coupled import CoupledSession
from judge.cycle import LOSS
from judge.neighborhood import histogram, local
from judge.specialize import _price, _score, _validate

METRICS=("uniform","private","borrowed","combined","permuted","shuffled_mix")
NATIVE=("pool","ada_delay","transfer","cold")
WIDTHS=(1,2,4,8,16,32,64,128)
MASSES=(.25,1.,4.,16.)
KERNEL=np.exp2(-np.arange(257)[:,None]/np.array(WIDTHS))
LABELS=(*NATIVE,*(f"{name}_{h}_{m}_{prior}" for name in METRICS for h in WIDTHS
                  for m in MASSES for prior in ("pool","neutral")))


def observe(seed,state,data):
    _validate(state,data)
    with CoupledSession(seed,state,arm="pool") as live:
        prior=live.policies()[0]
        result=_score(live,data)
        final=live.snapshot()
        check(live.prior==prior,"Unexpected prior at birth")
    with CoupledSession(seed,state,arm="pool") as copy:
        other=_score(copy,data,pipelined=False)
        check(result==other and final==copy.snapshot() and prior==copy.prior,
              "Native reconstruction mismatch")
    costs,packets,y=_price(result,data)
    meta=dict(steps=other["steps"]+result["steps"],trace=result["all_sha256"],
              state=sha256(final).hexdigest(),prior=sha256(prior).hexdigest(),**costs)
    return meta,packets,y,np.frombuffer(prior,dtype="<f4").astype(np.float64)


def normalize(a):
    check(np.all(np.isfinite(a)) and np.all(a>=0) and a.shape[-1]==64,"Invalid scores")
    total=a.sum(axis=-1,keepdims=True)
    return np.divide(a,total,out=np.full(a.shape,1/64),where=total>0)


def allocate(scores):
    scaled=np.asarray(scores)*256
    units=np.floor(scaled).astype(np.int64)
    order=np.argsort(units-scaled,axis=-1,kind="stable")
    for v,rank in zip(units,order,strict=True):
        left=256-int(v.sum())
        check(0<=left<=64,"Invalid quota")
        v[rank[:left]]+=1
    return units


def schedules(y,prior,seed):
    private=normalize(local(y))
    borrowed=np.broadcast_to(normalize(prior),private.shape)
    permuted=borrowed[:,np.random.default_rng(seed).permutation(64)]
    for raw in (np.full(private.shape,1/64),private,borrowed,
                (private+borrowed)/2,permuted,(private+permuted)/2):
        yield allocate(raw)


def forecast(pool,n,k):
    check(np.all((0<=k)&(k<=n)) and np.array_equal(n.sum(axis=1),np.arange(len(pool))),
          "Noncausal histogram")
    total=(n@KERNEL)[:,:,None,None]
    ones=(k@KERNEL)[:,:,None,None]
    pseudo=np.array(MASSES)[None,None,:,None]
    prior=np.stack([pool,np.full(len(pool),32768)],axis=1)[:,None,None,:]
    wire=(ones*65536+pseudo*prior)/(total+pseudo)
    return np.clip(np.floor(wire+.5),1,65535).astype(np.int64).reshape(len(pool),64)


def paths(packets,y,prior,seed):
    ids=[]
    parts=[packets[:,[0,14,7,8]]]
    for metric in schedules(y,prior,seed):
        ids.append(sha256(metric.astype("<u2").tobytes()).hexdigest())
        parts.append(forecast(packets[:,0],*histogram(y,metric)))
    return np.concatenate(parts,axis=1),ids


def evaluate(seed,state,stream,offset):
    meta,packets,y,prior=observe(seed,state,stream[offset:offset+200])
    q,ids=paths(packets,y,prior,seed)
    loss=LOSS[np.where(y[:,None],q,65536-q)]
    blocks=loss.reshape(8,200,len(LABELS)).sum(axis=1)
    totals=blocks.sum(axis=0)
    for j,key in enumerate(NATIVE):
        check(abs(meta[key]-totals[j])<1e-8,"Native price changed")
    meta.update(schedules=len(set(ids)),distinct=len({a.tobytes() for a in q.T.astype("<u2")}),
                codes=sha256(q.astype("<u2").tobytes()).hexdigest())
    return meta,blocks
