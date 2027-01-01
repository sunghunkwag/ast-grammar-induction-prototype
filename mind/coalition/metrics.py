"""Produce every legal source subset in canonical order, then search the matched null."""
from hashlib import sha256

import numpy as np

from coalition.score import EXTRA
from coalition.source import mean
from hiring.controls import check
from judge.cycle import LOSS
from judge.neighborhood import histogram, local
from neighborhood.retrieve import allocate, KERNEL, MASSES, normalize


def weights(sources,w):
    foreign=np.delete(sources,w,axis=0)
    group=np.array([mean(foreign[((m>>np.arange(8))&1).astype(bool)])
                    for m in range(1,256)])
    order=np.random.default_rng(4825).permutation(64)
    null=group[np.array(EXTRA)-1][:,order]
    scores=np.vstack((np.ones(64),group,null,mean(sources),sources[w]))
    return allocate(normalize(scores.astype(np.float64)))


def kernels(y,metric):
    n,k=histogram(y,metric)
    m=np.array(MASSES)[None,None,:]
    v=((k@KERNEL)[:,:,None]+.5*m)/((n@KERNEL)[:,:,None]+m)
    q=np.clip(np.floor(65536*v+.5),1,65535).astype(np.int64).reshape(1600,32)
    loss=LOSS[np.where(y[:,None],q,65536-q)].sum(axis=0)
    check(np.all(np.isfinite(loss)) and np.all(loss>0),"Invalid candidate")
    return loss,[sha256(col.tobytes()).digest() for col in q.T.astype("<u2")]


def fragment(data):
    check(len(data)==400,"Expected paired support and query")
    return np.unpackbits(np.frombuffer(data,dtype=np.uint8),bitorder="big").reshape(2,1600)


def batch(job):
    w,part,data=job
    y=fragment(data)
    answers=[]
    for i,units in part:
        losses=[]
        traces=[]
        for labels in y:
            metric=(allocate(normalize(local(labels))) if units is None else
                    np.broadcast_to(units,(8,64)))
            loss,fingerprints=kernels(labels,metric)
            losses.append(loss)
            traces.append(fingerprints)
        a,b=losses
        answers.append((w,i,(a.min(),b.min(),b[a.argmin()]),traces))
    return answers
