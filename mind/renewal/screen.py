"""Reset-schedule experiments on disjoint familiar continuations."""
from pathlib import Path
import sys

import numpy as np

from hiring.controls import check
from innovation.screen import sha
from judge import home
from judge.renewal import estimates, signals, wire
from renewal.optimal import optimal
from renewal.score import LABELS, summarize

ROOT = Path("local/renewal")
DEST = Path("renewal/results")
FILES = ("renewal/SCREEN.md","renewal/screen.py","renewal/score.py","renewal/optimal.py",
         "judge/renewal.py","tests/test_renewal_counts.py","tests/test_renewal_score.py",
         "tests/test_renewal_dp.py","tests/test_renewal_screen.py")
FIELDS = ("costs","hashes","states","rates","resets","schedules")
OFFSETS = (6825,7025)


def work():
    return dict(native_visits=288*3, compared_packets=288*1600, training_segments=72,
                recipient_segments=18, fit_responses=72*63, private_responses=18*99,
                depth_ratios=4*(72*64*1024+18*100*1600), signal_codes=3*(72*1024+18*1600),
                historical_fits=2*144+36, causal_codes=288*30*1600, history_codes=36*1600,
                dp_candidates=288*3*5050, dp_codes=288*3*5050*16, dp_replay_codes=288*3*1600)


def bits(fragment):
    return np.unpackbits(np.frombuffer(fragment,dtype=np.uint8)).astype(np.int64)


def prepare(data):
    totals = np.empty((9,8,2,16))
    records = []
    for w,stream in enumerate(data):
        for i in range(8):
            y = bits(stream[128*i:128*i+128])
            cells,outcomes = signals(y,estimates(y))
            totals[w,i,0] = np.bincount(cells,weights=outcomes,minlength=16)
            totals[w,i,1] = np.bincount(cells,minlength=16)
        rows = []
        for offset in OFFSETS:
            y = bits(stream[offset:offset+200])
            p = estimates(y)
            cells,outcomes = signals(y,p)
            rows.append((y,p,cells,earlier(cells,outcomes)))
        records.append(rows)
    return totals,records


def earlier(cells,outcomes):
    evidence = np.zeros(16)
    before = np.empty(len(cells))
    for b,key in enumerate(cells):
        before[b] = evidence[key]
        evidence[key] += outcomes[b]
    return before


def prior(table):
    score,n = table.reshape(-1,2,16).sum(axis=0)
    return score/(n+8)


def fit(prepared,w,seed):
    totals,_ = prepared
    foreign = prior(np.delete(totals,w,axis=0)[:,(seed-1)%8])
    permutation = np.random.default_rng(seed).permutation(16)
    return np.stack((foreign,foreign[permutation],prior(totals[w])))


def resets(cells,before,bank,seed):
    b = np.arange(1,len(cells)+1)
    other,shuffle,local = 16*bank[:,cells]
    random = np.random.default_rng(seed).random(len(cells))<.125
    return np.stack((b==0,b>0,b%4==0,b%16==0,random,before>0,
                     before+other>0,other>0,before+shuffle>0,before+local>0))


def probabilities(p,mask):
    starts = np.where(mask,np.arange(1,len(p)),0)
    last = np.maximum.accumulate(np.pad(starts,((0,0),(1,0))),axis=1)
    return p[last.repeat(16,axis=1),np.arange(p.shape[1])].T


def forward(p,native,mask):
    raw = probabilities(p,mask)
    return wire(np.stack((raw,(raw+native[:,[1]]/65536)*.5,
                          (raw+native[:,[5]]/65536)*.5),axis=2).reshape(len(native),-1))


def probe(prepared,bank,w,j,seed,y,native):
    prev,p,cells,before = prepared[1][w][j]
    check(np.array_equal(prev,y),"Input drift")
    mask = resets(cells,before,bank,seed)
    causal = forward(p,native,mask)
    oracle,extra,_ = optimal(y,p,native)
    all_masks = np.vstack((mask,extra))
    return np.column_stack((causal,oracle)),dict(
        rates=np.array([sha(v,"<f8") for v in bank],dtype='S64'),
        resets=all_masks.sum(axis=1,dtype=np.int64),
        schedules=np.array([sha(v,"u1") for v in all_masks],dtype='S64'))


def diagnostics(prepared):
    totals,records = prepared
    grown = np.empty((9,4,3))
    hashes = np.empty((9,4),dtype="S64")
    masks = np.empty((9,4,99),dtype=bool)
    for w in range(9):
        y,p,cells,before = records[w][1]
        other = np.delete(totals,w,axis=0)
        for g in range(4):
            bias = prior(other[:,:2*(g+1)])
            masks[w,g] = before+16*bias[cells]>0
        q = wire(probabilities(p,masks[w]))
        grown[w] = home.price(y,q)
        hashes[w] = [sha(row,"<u2") for row in q.T]
    return dict(grown=grown,grown_hashes=hashes,grown_resets=masks.sum(axis=2),
                switches=np.sum(masks[:,1:]!=masks[:,:-1],axis=2))


def history(extras,arrays):
    # Columns are four growing histories, private, never and solo best schedule.
    costs = arrays["costs"][0,:,1]
    visits = np.concatenate((extras["grown"],costs[:,[22,7,37]]),axis=1)/[25,100,200]
    means = visits.mean(axis=2)
    gains = -np.diff(means[:,:4],axis=1)
    omit = (gains.sum(axis=0)-gains)/8
    return dict(prefixes=visits.mean(axis=0).tolist(), homes=means.tolist(),
                means=means.mean(axis=0).tolist(), adjacent=gains.mean(axis=0).tolist(),
                resets=extras["grown_resets"].sum(axis=0).tolist(),
                switches=extras["switches"].sum(axis=0).tolist(),
                omit_min=omit.min(axis=0).tolist(),omit_max=omit.max(axis=0).tolist())


if __name__=="__main__":
    home.run(sys.modules[__name__])
