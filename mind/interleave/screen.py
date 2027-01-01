"""Matched home-only decision for transfer of a switching prior."""
import multiprocessing
from pathlib import Path
import sys

import numpy as np

from hiring.controls import check
from hiring.run import worker_start
from innovation.screen import sha
from interleave import mix
from interleave.score import LABELS,summarize
from judge import home,roles
from judge.interleave import bank

ROOT = Path("local/interleave")
DEST = Path("interleave/results")
FILES = ("interleave/SCREEN.md","interleave/screen.py","interleave/mix.py","interleave/score.py",
         "judge/interleave.py","judge/roles.py","judge/phrases.py","judge/pooling.py",
         "tests/test_interleave_bank.py","tests/test_interleave_mix.py",
         "tests/test_interleave_score.py","tests/test_interleave_screen.py")
FIELDS = ("costs","hashes","states","weights")
OFFSETS = (9225,9425)
SPACING = np.repeat(np.arange(2,34),3)


def work():
    ticks = 72*1024+18*1600
    return dict(native_visits=288*3,compared_packets=288*1600,training_segments=72,
                recipient_segments=18,channel_forecasts=ticks*2*224,
                mode_terms=ticks*2*192,phase_terms=18*1600*32,
                switch_forecasts=ticks*2*25,fit_prices=72*1024*2*25,
                top_bank_terms=18*1600*4*64,top_reindexed=18*128*sum(range(13))*4*64,
                top_suffix_codes=18*1600*4,exclusion_terms=18*1600*16*84,
                exclusion_prices=18*1600*16,priors=144*3+36,permutations=144,
                posterior_terms=(288*6+36)*1600*25,frozen_terms=288*1600*25,
                external_prices=288*1600*80,history_prices=36*1600)


def heads(y,scrambled):
    raw = bank(y,scrambled=scrambled)
    shared,split = [mix.mixture(y,q) for q in raw[:2]]
    return raw,shared,split,mix.switches(y,shared,split)


def record(y):
    raw,shared,split,paths = heads(y,False)
    random = heads(y,True)[-1]
    phase = mix.mixture(y,raw[2])
    top = roles.bank(y)[0][0,:,15].copy()
    removed = np.column_stack([mix.mixture(y,q[:,SPACING%8!=r])
                               for q in raw[:2] for r in range(8)])
    return y,top,phase,shared,split,paths,random,removed


def build(job):
    train,visits = job
    def bits(x):
        return np.unpackbits(np.frombuffer(x,dtype=np.uint8)).astype(np.int64)
    loss = []
    for fragment in train:
        y = bits(fragment)
        loss.append([mix.prices(y,heads(y,b)[-1]) for b in (False,True)])
    return np.asarray(loss),[record(bits(x)) for x in visits]


def prepare(data):
    jobs = [([s[i:i+128] for i in range(0,1024,128)],[s[k:k+200] for k in OFFSETS]) for s in data]
    with multiprocessing.get_context("fork").Pool(4,initializer=worker_start) as pool:
        results = pool.map(build,jobs,chunksize=1)
        pool.close()
        pool.join()
    return np.stack([loss for loss,_ in results]),[records for _,records in results]


def fit(prepared,w,seed):
    return mix.fit(prepared[0],w,seed)


def forecasts(row,weights,delayed):
    y,top,phase,shared,split,paths,random,_ = row
    foreign,shuffled,local,scrambled = weights
    p = np.column_stack((top,phase,shared,split,paths[:,0],(shared+split+1)//2,
                         mix.mixture(y,paths),mix.mixture(y,paths,foreign),
                         mix.mixture(y,paths,shuffled),mix.mixture(y,paths,local),
                         mix.frozen(paths,foreign),paths[:,foreign.argmax()],
                         mix.mixture(y,random,scrambled),mix.mixture(y,random),paths))
    # The last two columns alone may use the current bit. They never enter a menu.
    lo,hi = np.minimum(shared,split),np.maximum(shared,split)
    check(np.all((p[:,4:12]>=lo[:,None])&(p[:,4:12]<=hi[:,None])) and
          np.all((paths>=lo[:,None])&(paths<=hi[:,None])),"Switch outside endpoint hull")
    ideal = np.where(y,hi,lo)
    q = np.column_stack((p,ideal))
    return np.stack((q,(q+delayed[:,None]+1)//2),axis=2).reshape(len(y),80)


def probe(prepared,weights,w,j,seed,y,native):
    row = prepared[1][w][j]
    check(np.array_equal(y,row[0]),"Private input drift")
    return forecasts(row,weights,native[:,1]),dict(weights=weights)


def growth(loss,w):
    other = np.delete(loss[:,:,0],w,axis=0)
    return np.stack([mix.prior(other[:,:2*g].reshape(-1,25)) for g in range(1,5)])


def diagnostics(prepared):
    loss,records = prepared
    grown = np.empty((9,4,3))
    hashes = np.empty((9,4),dtype="S64")
    changes = np.empty((9,3),dtype=np.int64)
    removed = np.empty((9,2,2,8,3))
    tags = np.empty((9,2,2,8),dtype="S64")
    for w in range(9):
        for j,row in enumerate(records[w]):
            removed[w,j] = home.price(row[0],row[-1]).reshape(2,8,3)
            tags[w,j] = np.array([sha(t,"<u2") for t in row[-1].T],dtype="S64").reshape(2,8)
        y,paths = records[w][1][0],records[w][1][5]
        q = np.column_stack([mix.mixture(y,paths,b) for b in growth(loss,w)])
        grown[w] = home.price(y,q)
        hashes[w] = [sha(t,"<u2") for t in q.T]
        changes[w] = (q[:,1:]!=q[:,:-1]).sum(axis=0)
    return dict(grown=grown,grown_hashes=hashes,changes=changes,training=loss,
                removed=removed,removed_hashes=tags)


def history(extras,arrays):
    priors = np.stack([growth(extras["training"],w) for w in range(9)])
    refs = arrays["costs"][0,:,1][:,[19,11,13,9]]
    visits = np.concatenate((extras["grown"],refs),axis=1)/[25,100,200]
    means = visits.mean(axis=2)
    gains = -np.diff(means[:,:4],axis=1)
    omit = (gains.sum(axis=0)-gains)/8
    return dict(prefixes=visits.mean(axis=0).tolist(),homes=means.tolist(),
                means=means.mean(axis=0).tolist(),adjacent=gains.mean(axis=0).tolist(),
                switches=np.abs(np.diff(priors,axis=1)).sum(axis=2).mean(axis=0).tolist(),
                effective=(1/np.square(priors).sum(axis=2)).mean(axis=0).tolist(),
                changes=extras["changes"].sum(axis=0).tolist(),
                omit_min=omit.min(axis=0).tolist(),omit_max=omit.max(axis=0).tolist())


if __name__=="__main__":
    home.run(sys.modules[__name__])
