"""An external single-count control for decoded raw probabilities."""
from hashlib import sha256
from math import fsum

import numpy as np

from hiring.controls import check
from judge.cycle import LOSS


def measure(y,switch):
    y=np.asarray(y,dtype=np.int64)
    flip=np.asarray(switch,dtype=np.int64)
    check(y.shape==flip.shape==(1600,) and np.all((flip==0)|(flip==1)) and
          np.all((y==0)|(y==1)),"Nonbinary input")
    z=y^flip
    earlier=np.r_[0,z.cumsum()[:-1]]
    denom=np.arange(1,len(z)+1)
    q=np.clip(((2*earlier+1)*32768+denom//2)//denom,1,65535)
    raw=np.where(flip,65536-q,q)
    code=np.where(y,raw,65536-raw)
    check(np.array_equal(code,np.where(z,q,65536-q)),"Control failed to invert")
    loss=LOSS[code].tolist()
    return np.array([z.sum(),*(fsum(loss[:n]) for n in (200,800,1600))]),raw


def signature(mask):
    return sha256(np.packbits(mask,bitorder="big").tobytes()).hexdigest()


def extract(data,filters):
    from innovation.filters import bank,switches
    from innovation.growing import growing
    from innovation.screen import sha
    count=np.empty((16,9,2,10,4))
    switches_hash=np.empty(count.shape[:-1],dtype="S64")
    changes=np.zeros(count.shape[:-1],dtype=np.int32)
    for s in range(16):
        for w,stream in enumerate(data):
            weights=bank(data,w,s+1)
            check([sha(a,"<i8") for a in weights]==[a.decode() for a in filters[s,w]],
                  "A main filter differs")
            for j,start in enumerate((5225,5425)):
                source=stream[start:start+200]
                y=np.unpackbits(np.frombuffer(source,dtype=np.uint8))
                masks=[switches(source,a) for a in weights]
                for k,mask in enumerate(masks):
                    count[s,w,j,k]=measure(y,mask)[0]
                    switches_hash[s,w,j,k]=signature(mask)
                    first=k-(k-1)%3 if k else 0
                    changes[s,w,j,k]=np.count_nonzero(mask!=masks[first])
    generation=np.empty((9,4,3,4))
    movement=np.empty((9,3,3),dtype=np.int32)
    for w,weights in enumerate(growing(data)):
        source=data[w][5425:5625]
        y=np.unpackbits(np.frombuffer(source,dtype=np.uint8))
        for g,group in enumerate(weights):
            masks=np.array([switches(source,a) for a in group])
            for j,mask in enumerate(masks):
                generation[w,g,j]=measure(y,mask)[0]
            if g:
                movement[w,g-1]=(masks!=previous).sum(axis=1)
            previous=masks
    return dict(count=count,switches_hash=switches_hash,changes=changes,
                generation=generation,movement=movement)


def summary(e,original):
    c=e["count"]
    sig=e["switches_hash"]
    a=e["changes"]
    g=e["generation"]
    movement=e["movement"]
    check(c.shape==(16,9,2,10,4) and sig.shape==a.shape==c.shape[:-1] and
          g.shape==(9,4,3,4) and movement.shape==(9,3,3) and
          np.all((movement>=0)&(movement<=1600)) and np.all((a>=0)&(a<=1600)),
          "Invalid control shapes or changes")
    for values in (c,g):
        check(np.isfinite(values).all() and np.all((values[...,0]>=0)&(values[...,0]<=1600))
              and np.all(np.diff(values[...,1:],axis=-1,prepend=0.)>0),"Invalid prices")
    check(np.all(a[:,:,:,[0,1,4,7]]==0) and
          np.array_equal(sig[:8,:,:,4:7],sig[8:,:,:,4:7]) and
          np.all(sig[:,:,:,:4]==sig[:1,:,:,:4]),"Unexpected control dependence")
    out={}
    for phase,label in enumerate(("support","query")):
        part=sig[:,:,phase]
        native=original[:,:,phase,5::2,2]/200
        out[label]=dict(error_rate=(c[:,:,phase,:,0].mean(axis=(0,1))/1600).tolist(),
            count_bpb=(c[:,:,phase,:,3].mean(axis=(0,1))/200).tolist(),
            native_bpb=native.mean(axis=(0,1)).tolist(),
            native_savings=(native[:,:,:1]-native).mean(axis=(0,1)).tolist(),
            changed_vs_first=(a[:,:,phase].mean(axis=(0,1))/1600).tolist(),
            identical_to_first=(a[:,:,phase]==0).sum(axis=(0,1)).tolist(),
            unique_by_filter=[len(np.unique(part[:,:,k])) for k in range(10)],
            distinct_in_visit=sum(len(set(r)) for r in part.reshape(-1,10)))
    rates=g[:,:,:,1:]/[25,100,200]
    avg=rates.mean(axis=-1)
    gains=avg[:,:-1]-avg[:,1:]
    omissions=np.stack([np.delete(gains,i,axis=0).mean(axis=0) for i in range(9)])
    out["growing"]=dict(bpb=rates.mean(axis=0).tolist(),means=avg.mean(axis=0).tolist(),
        error_rate=(g[:,:,:,0].mean(axis=0)/1600).tolist(),homes=avg.tolist(),
        sign_changes=(movement.mean(axis=0)/1600).tolist(),gains=gains.mean(axis=0).tolist(),
        omit_min=omissions.min(axis=0).tolist(),omit_max=omissions.max(axis=0).tolist())
    return out
