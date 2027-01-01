"""Price counterfactual copy trajectories in the external judge only."""
from math import fsum

import numpy as np

from hiring.controls import check
from innovation.screen import sha
from judge.cursor import events, counts, private
from judge.cycle import LOSS

OFFSETS = (6425,6625)
PREFIX = np.array((25,100,200))
AGES = (0,1,2,4,8,16,32,64)


def bits(data):
    return np.unpackbits(np.frombuffer(data,dtype=np.uint8)).astype(np.int64)


def prepare(data):
    training = np.empty((9,8,2,96),dtype=np.int64)
    records = []
    for i,home in enumerate(data):
        check(len(home)>=6825, "Short home")
        for panel in range(8):
            y = bits(home[128*panel:128*(panel+1)])
            training[i,panel] = counts(*events(y),y)
        rows = []
        for start in OFFSETS:
            y = bits(home[start:start+200])
            cells, proposals = events(y)
            rows.append((y,cells,proposals,*private(cells,proposals,y)))
        records.append(rows)
    check(np.all(training[:,:,1].sum(axis=2) == sum(1023-a for a in AGES)), "Trial count")
    return training,records


def prior(training,w,panels):
    """One or more whole historical panels, explicitly excluding the destination."""
    other = np.delete(training,w,axis=0)
    hits,n = other[:,list(panels)].sum(axis=(0,1))
    return (hits+4)/(n+8)


def estimates(training,w,seed):
    other = prior(training,w,[(seed-1)%8])
    hits,n = training[w].sum(axis=0)
    return np.stack((other, other[np.random.default_rng(seed).permutation(96)], (hits+4)/(n+8)))


def choose(cells, proposals, reliability, mask):
    """Resolve ties by age. A low-confidence pointer casts a neutral forecast."""
    valid = (cells>=0) & mask
    table = np.where(valid, reliability, -1.)
    t = np.arange(len(cells))
    winner = table.argmax(axis=1)
    conf = np.maximum(.5,table[t,winner])
    probability = np.where(proposals[t,winner],conf,1-conf)
    carried = winner>0
    mismatch = (cells[t,winner]%3>0) & carried
    active = conf>.5
    return probability, np.array([carried.sum(), mismatch.sum(), active.sum(),
                                  (active&carried).sum(),(active&mismatch).sum()],dtype=np.int64)


def scenarios(record,bank):
    _,cells,proposals,h,n = record
    reset = np.arange(8)==0
    local = (h+4)/(n+8)
    fixed = bank[0][cells]
    adapt,shuffle,historical = [(h+32*p[cells])/(n+32) for p in bank]
    variants = ((local,reset),(local,cells%3==0),(local,True),(fixed,True),
                (adapt,True),(shuffle,True),(historical,True),(adapt,reset))
    predictions,stats = zip(*(choose(cells,proposals,a,b) for a,b in variants), strict=True)
    return np.stack(predictions,axis=1),np.stack(stats)


def wire(p):
    return np.clip(np.floor(65536*p+.5),1,65535).astype(np.int64)


def mixed(native, probabilities):
    check(native.shape==(1600,6) and probabilities.shape==(1600,8), "Unexpected forecast count")
    weight = np.array([.25,.5,.75])
    paths = [probabilities[:,:,None]]
    for i in (1,5):
        paths.append(probabilities[:,:,None]*weight+native[:,i,None,None]/65536*(1-weight))
    q = wire(np.concatenate(paths,axis=2).reshape(len(native),56))
    return np.column_stack((native,np.full(1600,32768),q))


def price(y,q):
    costs = LOSS[np.where(y[:,None],q,65536-q)].T
    return np.array([[fsum(row[:k].tolist()) for k in 8*PREFIX] for row in costs])


def growing(training,records):
    # Order is Adapt, Restart. Private prices come from the archived seed panel.
    costs = np.empty((9,4,2,3),dtype='<f8')
    hashes = np.empty((9,4,2),dtype='S64')
    scales = np.empty((9,4),dtype='S64')
    for w in range(9):
        y,cells,proposals,h,n = records[w][1]
        for g in range(4):
            p = prior(training,w,range(2*(g+1)))
            scales[w,g] = sha(p,'<f8')
            reliability = (h+32*p[cells])/(n+32)
            q = wire(np.stack([choose(cells,proposals,reliability,mask)[0]
                               for mask in (True,np.arange(8)==0)],axis=1))
            costs[w,g] = price(y,q)
            hashes[w,g] = [sha(row,'<u2') for row in q.T]
    return costs,hashes,scales


def history_summary(grown,costs):
    check(grown.shape==(9,4,2,3) and np.all(np.diff(grown,axis=-1,prepend=0.)>0),
          "Invalid growing path prices")
    controls = costs[:,:,1,21,:]
    check(np.all(controls==controls[:1]),"Private standalone seed drift")
    visits = np.concatenate((grown,np.repeat(controls[0,:,None,None],4,axis=1)),axis=2)/PREFIX
    means = visits.mean(axis=3)
    gains = -np.diff(means[:,:,0],axis=1)
    omit = (gains.sum(axis=0)-gains)/8
    return dict(prefixes=visits.mean(axis=0).tolist(), homes=means.tolist(),
                means=means.mean(axis=0).tolist(), adjacent=gains.mean(axis=0).tolist(),
                omit_min=omit.min(axis=0).tolist(),omit_max=omit.max(axis=0).tolist())
