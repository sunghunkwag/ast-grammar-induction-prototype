"""Home-only measurement of identity-free evidence pooling."""
from pathlib import Path
import sys

import numpy as np

from hiring.controls import check
from innovation.screen import sha
from judge import home
from judge.pooling import events,wire
from pooling.score import LABELS,summarize
from pooling.tables import totals,private,optimal

ROOT = Path("local/pooling")
DEST = Path("pooling/results")
FILES = ("pooling/SCREEN.md","pooling/screen.py","pooling/score.py","pooling/tables.py",
         "judge/pooling.py","tests/test_pooling_events.py","tests/test_pooling_score.py",
         "tests/test_pooling_tables.py","tests/test_pooling_screen.py")
FIELDS = ("costs","hashes","states","rules","occupancy","optima","usage")
OFFSETS = (7625,7825)


def work():
    return dict(native_visits=288*3,compared_packets=288*1600,training_segments=72,
                recipient_segments=18,events=(72*1024+18*1600)*8,fit_codes=72*1024*8*5,
                private_codes=18*1600*8*5,table_fits=144*2+36,causal_codes=288*160*1600,
                oracle_codes=288*1600*16*5,oracle_replay=288*1600*16,
                history_codes=9*(8+4)*1600)


def bits(data):
    return np.unpackbits(np.frombuffer(data,dtype=np.uint8)).astype(np.int64)


def prepare(data):
    loss = np.empty((9,8,64,5),dtype=object)
    records = []
    for w,stream in enumerate(data):
        for panel in range(8):
            y = bits(stream[128*panel:128*panel+128])
            cells,action,_ = events(y)
            loss[w,panel] = totals(y,cells,action)
        rows = []
        for offset in OFFSETS:
            y = bits(stream[offset:offset+200])
            cells,action,bayes = events(y)
            rows.append((y,cells,action,bayes,private(y,cells,action)))
        records.append(rows)
    return loss,records


def rule(loss):
    return loss.reshape(-1,64,5).sum(axis=0,dtype=object).argmin(axis=1).astype(np.uint8)


def fit(prepared,w,seed):
    loss,_ = prepared
    foreign = rule(np.delete(loss,w,axis=0)[:,(seed-1)%8])
    return np.stack((foreign,foreign[np.random.default_rng(seed).permutation(64)],rule(loss[w])))


def choose(action,indices):
    return np.take_along_axis(action,indices[...,None],axis=-1)[...,0]


def forecasts(record,bank,delayed):
    y,cells,action,bayes,local = record
    indices = [local,*(row[cells] for row in bank)]
    p = np.stack([*action.transpose(2,0,1),bayes,*(choose(action,i) for i in indices)],axis=1)
    q = wire(np.concatenate((p,.5*(p+delayed[:,None,None]/65536)),axis=2))
    counts = np.stack([np.bincount(i.ravel(),minlength=5) for i in indices])
    return q.reshape(len(y),160),counts


def probe(prepared,bank,w,j,seed,y,native):
    record = prepared[1][w][j]
    prev,cells,action,_,_ = record
    check(np.array_equal(prev,y),"Input mismatch")
    q,usage = forecasts(record,bank,native[:,1])
    extra,choices = optimal(y,cells,action,native[:,1])
    check(extra.shape==(len(y),16) and choices.shape==(16,64),"Missing optimum")
    return np.column_stack((q,extra)),dict(
        rules=bank,occupancy=np.bincount(cells.ravel(),minlength=64),
        optima=np.array([sha(row,"u1") for row in choices],dtype="S64"),usage=usage)


def diagnostics(prepared):
    loss,records = prepared
    tables = np.empty((9,4,64),dtype=np.uint8)
    grown = np.empty((9,4,3))
    hashes = np.empty((9,4),dtype='S64')
    lags = np.empty(9,dtype=np.int64)
    changes = np.empty((9,3),dtype=np.int64)
    for w in range(9):
        other = np.delete(loss,w,axis=0)
        tables[w] = [rule(other[:,:2*g]) for g in range(1,5)]
        y,cells,action,_,_ = records[w][0]
        support = wire(choose(action,tables[w,0][cells]))
        k = home.price(y,support)[:,-1].argmin()
        lags[w] = k+1
        y,cells,action,_,_ = records[w][1]
        q = wire(np.stack([choose(action[:,k],r[cells[:,k]]) for r in tables[w]],axis=1))
        grown[w] = home.price(y,q)
        hashes[w] = [sha(row,"<u2") for row in q.T]
        changes[w] = (q[:,1:]!=q[:,:-1]).sum(axis=0)
    return dict(grown=grown,grown_hashes=hashes,grown_rules=tables,lags=lags,changes=changes)


def history(extras,arrays):
    index = extras["lags"]-1
    check(np.all((index>=0)&(index<8)),"Invalid paired lag")
    costs = arrays["costs"][0,:,1]
    refs = np.stack([costs[np.arange(9),7+16*j+index] for j in (5,6,0,4)],axis=1)
    visits = np.concatenate((extras["grown"],refs),axis=1)/[25,100,200]
    means = visits.mean(axis=2)
    gains = -np.diff(means[:,:4],axis=1)
    omit = (gains.sum(axis=0)-gains)/8
    tables = extras["grown_rules"]
    return dict(prefixes=visits.mean(axis=0).tolist(),homes=means.tolist(),
                means=means.mean(axis=0).tolist(),adjacent=gains.mean(axis=0).tolist(),
                switches=(tables[:,1:]!=tables[:,:-1]).sum(axis=(0,2)).tolist(),
                changes=extras["changes"].sum(axis=0).tolist(),
                omit_min=omit.min(axis=0).tolist(),omit_max=omit.max(axis=0).tolist())


if __name__=="__main__":
    home.run(sys.modules[__name__])
