"""External opportunity study for private phrase building, with bounded seed receipts."""
import multiprocessing
from pathlib import Path
import sys

import numpy as np

from hiring.controls import check
from hiring.run import worker_start
from innovation.screen import sha
from judge import home
from judge.phrases import bank
from judge.pooling import wire
from phrases.mixture import initial_weights,posterior,prices,prior
from phrases.score import LABELS,summarize

ROOT = Path("local/phrases")
DEST = Path("phrases/results")
FILES = ("phrases/SCREEN.md","phrases/screen.py","phrases/score.py","phrases/mixture.py",
         "judge/phrases.py","judge/pooling.py","tests/test_phrases_parser.py",
         "tests/test_phrases_mixture.py","tests/test_phrases_score.py","tests/test_phrases_screen.py")
FIELDS = ("costs","hashes","states","weights")
OFFSETS = (8425,8625)
FIXED = (0,63,60,48)
UNIFORM = np.full(64,1/64)


def work():
    ticks = 72*1024+18*1600
    return dict(native_visits=288*3,compared_packets=288*1600,training_segments=72,
                recipient_segments=18,parser_ticks=ticks*64,suffix_ticks=ticks,
                fit_prices=72*1024*64,fit_vectors=144*2+36,permutations=144,
                posterior_entries=(288*4+36)*1600*64,
                group_prices=288*34*1600,mask_prices=288*128*1600,
                history_prices=36*1600)


def build(job):
    training,visits = job
    def bits(x):
        return np.unpackbits(np.frombuffer(x,dtype=np.uint8)).astype(np.int64)
    rows = []
    for fragment in training:
        y = bits(fragment)
        rows.append(prices(y,bank(y)[0]))
    records = []
    for fragment in visits:
        y = bits(fragment)
        records.append((y,*bank(y)))
    return np.stack(rows),records


def prepare(data):
    jobs = [([s[i:i+128] for i in range(0,1024,128)],[s[k:k+200] for k in OFFSETS]) for s in data]
    with multiprocessing.get_context("fork").Pool(4,initializer=worker_start) as pool:
        results = pool.map(build,jobs,chunksize=1)
        pool.close()
        pool.join()
    return np.stack([loss for loss,_ in results]),[records for _,records in results]


def fit(prepared,w,seed):
    return initial_weights(prepared[0],w,seed)


def mix(p,post):
    return np.einsum("ij,ij->i",p,post)


def forecasts(record,weights,delayed):
    y,p,p0,shadow,suffix,_ = record
    f,shuffled,local = weights
    private,adapt,null,own = [posterior(y,p,w) for w in (UNIFORM,f,shuffled,local)]
    cols = np.column_stack((suffix,p[:,FIXED],p.mean(axis=1),mix(p,private),mix(p,adapt),
                            mix(p,null),mix(p,own),p@f,p[:,f.argmax()],mix(p0,adapt),
                            mix(shadow,adapt),p))
    return wire(np.stack((cols,.5*(cols+delayed[:,None]/65536)),axis=2)).reshape(len(y),162)


def probe(prepared,weights,w,j,seed,y,native):
    record = prepared[1][w][j]
    check(np.array_equal(y,record[0]),"Changed private stream")
    return forecasts(record,weights,native[:,1]),dict(weights=weights)


def growth(loss,w):
    other = np.delete(loss,w,axis=0)
    return np.stack([prior(other[:,:2*g].reshape(-1,64)) for g in range(1,5)])


def diagnostics(prepared):
    loss,records = prepared
    stats = np.stack([[row[-1] for row in rows] for rows in records])
    grown = np.empty((9,4,3))
    hashes = np.empty((9,4),dtype="S64")
    changes = np.empty((9,3),dtype=np.int64)
    for w in range(9):
        y,p = records[w][1][:2]
        q = wire(np.stack([mix(p,posterior(y,p,b)) for b in growth(loss,w)],axis=1))
        grown[w] = home.price(y,q)
        hashes[w] = [sha(t,"<u2") for t in q.T]
        changes[w] = (q[:,1:]!=q[:,:-1]).sum(axis=0)
    return dict(grown=grown,grown_hashes=hashes,changes=changes,training=loss,stats=stats)


def history(extras,arrays):
    priors = np.stack([growth(extras["training"],w) for w in range(9)])
    top = priors.argmax(axis=2)
    stats = extras["stats"][np.arange(9)[:,None],1,top]
    refs = arrays["costs"][0,:,1][:,[25,13,15,17]]
    visits = np.concatenate((extras["grown"],refs),axis=1)/[25,100,200]
    means = visits.mean(axis=2)
    gains = -np.diff(means[:,:4],axis=1)
    omit = (gains.sum(axis=0)-gains)/8
    return dict(prefixes=visits.mean(axis=0).tolist(),homes=means.tolist(),
                means=means.mean(axis=0).tolist(),adjacent=gains.mean(axis=0).tolist(),
                switches=np.abs(np.diff(priors,axis=1)).sum(axis=2).mean(axis=0).tolist(),
                changes=extras["changes"].sum(axis=0).tolist(),usage=stats.sum(axis=0).tolist(),
                top=top.tolist(),omit_min=omit.min(axis=0).tolist(),omit_max=omit.max(axis=0).tolist())


if __name__=="__main__":
    home.run(sys.modules[__name__])
