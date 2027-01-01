"""Price all common merge policies in the external judge, never in a native worker."""
from math import fsum
import multiprocessing
from pathlib import Path
import sys

import numpy as np

from hiring.controls import check
from hiring.run import worker_start
from innovation.screen import sha
from interleave import mix
from judge import home,merging
from judge.cycle import LOSS
from merging import controls
from merging.score import LABELS,summarize
from pooling.tables import _PRICES,_UNIT

ROOT = Path("local/merging")
DEST = Path("merging/results")
OFFSETS = (11225,11425)
FIELDS = ("costs","hashes","states","masks","changed")
FILES = ("merging/SCREEN.md","merging/screen.py","merging/controls.py","merging/score.py",
         "judge/merging.py","tests/test_merging_screen.py","tests/test_merging_bank.py",
         "tests/test_merging_controls.py","tests/test_merging_score.py",*controls.FILES)
BITS = np.arange(8)
POLICIES = ((np.arange(256)[:,None]>>np.arange(9))&1).astype(bool)


def work():
    t,v = 72*1024,18*1600
    return dict(native_visits=864,compared_packets=288*1600,training_segments=72,
                recipient_segments=18,width_ticks=(t+v)*32,bank_codes=(t+v)*32*5,
                train_terms=t*256*32,recipient_terms=v*256*32,
                train_prices=t*256,grid_prices=v*256,trace_prices=v*256,
                winner_checks=v,private_terms=v*3*32,random_terms=288*1600*32,
                fits=144*2+36,permutations=144,external_prices=288*1600*70,
                **controls.work())


def best(rows):
    """All individual prices fit uint64, their aggregate need not."""
    check(rows.dtype==np.uint64 and rows.shape[1:]==(256,) and 1<=len(rows)<=64,"Price inventory")
    return int(rows.astype(object).sum(axis=0).argmin())


def masks(training,w,seed):
    foreign = best(training[np.arange(9)!=w,(seed-1)%8])
    local = best(training[w])
    bits = POLICIES[foreign,:8].astype(np.uint8)
    shuffle = np.random.default_rng(seed).permutation(bits)
    def pack(values):
        return int(values @ (1<<BITS))
    return np.array([foreign,pack(shuffle),local,pack(bits[BITS&6]),pack(bits[BITS&5])],dtype=np.uint8)


def growth(training,w):
    rows = training[np.arange(9)!=w]
    return np.array([best(rows[:,:2*g].reshape(-1,256)) for g in range(1,5)],dtype=np.uint8)


def paths(y,row):
    """Assemble causal trajectories, then separately sum the complete prices."""
    n = len(y)
    q,cells = row["codes"],row["cells"]
    check(q.shape==(n,32,5) and q.dtype==np.int32 and np.all((q>0)&(q<65536)) and
          cells.shape==(n,32) and cells.dtype==np.int8 and np.all((cells>=0)&(cells<=8)),"Bank")
    # A contiguous width axis fixes the order of the floating point reduction.
    table = np.empty((n,256),dtype=np.int32,order="F")
    for i,rule in enumerate(POLICIES):
        selected = np.where(rule[cells],q[:,:,4],q[:,:,3])
        table[:,i] = mix.mixture(y,np.ascontiguousarray(selected))
    costs = _PRICES[np.where(y[:,None],table,65536-table)].sum(axis=0,dtype=np.uint64)
    tags = np.array([sha(p,"<u2") for p in table.T],dtype="S64")
    return table,costs,tags


def record(y,training=False):
    row = merging.bank(y)
    table,grid,tags = paths(y,row)
    info = {k:row[k] for k in ("work","stats","gains")}
    if training:
        return dict(**info,training=grid,unique=np.int64(len(set(tags))))
    trace = home.price(y,table)
    check(np.array_equal(trace[:,-1],grid.astype(float)/_UNIT),"Wire charge mismatch")
    winner = int(grid.argmin())
    assigned = [int(v) if bit else 65536-int(v) for bit,v in zip(y,table[:,winner],strict=True)]
    check(sum(int(_PRICES[x]) for x in assigned)==int(grid[winner]) and
          fsum(float(LOSS[x]) for x in assigned)==trace[winner,-1],"Winner repricing")
    baseline = np.column_stack([mix.mixture(y,np.ascontiguousarray(q))
                                for q in row["codes"][:,:,:3].transpose(2,0,1)])
    old = controls.record(y)
    check(np.array_equal(baseline[:,1],old["baseline"][:,0]),"Phase control drift")
    return dict(evidence=dict(**info,grid=grid,trace=trace,tags=tags),winner=winner,
                row=row,y=y,table=table,baseline=baseline,old=old)


def build(data):
    def bits(a,n):
        return np.unpackbits(np.frombuffer(data[a:a+n],dtype=np.uint8)).astype(np.int64)
    training = home.stack([record(bits(i,128),True) for i in range(0,1024,128)])
    return training,[record(bits(a,200)) for a in OFFSETS]


def prepare(data):
    old = controls.archived()
    with multiprocessing.get_context("fork").Pool(4,initializer=worker_start) as pool:
        # Only the initial history and the registered pair are read by build().
        rows = pool.map(build,data,chunksize=1)
        pool.close()
        pool.join()
    train,visits = zip(*rows,strict=True)
    return home.stack(train),visits,old


def fit(prepared,w,seed):
    train,_,old = prepared
    return masks(train["training"],w,seed),controls.fit(old,w,seed)


def forecasts(row,rules):
    decisions,old = rules
    y,table = row["y"],row["table"]
    raw,count = merging.random(y,row["row"],int(decisions[0]))
    control = mix.mixture(y,np.ascontiguousarray(raw))
    priors = controls.forecasts(row["old"],old)
    q = np.column_stack((priors,row["baseline"],table[:,[0,255,170,204]],
                         table[:,decisions[:3]],control,table[:,decisions[3:]],table[:,row["winner"]]))
    return q,dict(masks=decisions,changed=np.int64(count))


def probe(prepared,rules,w,j,seed,y,native):
    row = prepared[1][w][j]
    check(np.array_equal(row["y"],y),"Unexpected stream")
    return forecasts(row,rules)


def diagnostics(prepared):
    train,visits,_ = prepared
    combined = home.stack([home.stack([r["evidence"] for r in pair]) for pair in visits])
    for k,x in train.items():
        combined[k if k=="training" else "train_"+k] = x
    rules = np.stack([growth(train["training"],w) for w in range(9)])
    q = np.stack([pair[1]["table"][:,rules[w]] for w,pair in enumerate(visits)])
    return dict(**combined,grown_masks=rules,changes=np.count_nonzero(q[:,:,1:]!=q[:,:,:-1],axis=1))


def history(extras,arrays):
    rules = extras["grown_masks"]
    forward = extras["trace"][np.arange(9)[:,None],1,rules]
    refs = arrays["costs"][0,:,1][:,[66,67,68,69,72]]
    values = np.concatenate((forward,refs),axis=1)/[25,100,200]
    means = values.mean(axis=2)
    gains = -np.diff(means[:,:4],axis=1)
    omit = (gains.sum(axis=0)-gains)/8
    bits = POLICIES[rules,:8]
    return dict(prefixes=values.mean(axis=0).tolist(),homes=means.tolist(),means=means.mean(axis=0).tolist(),
                adjacent=gains.mean(axis=0).tolist(),switches=(bits[:,1:]!=bits[:,:-1]).sum(axis=(0,2)).tolist(),
                rule_changes=(rules[:,1:]!=rules[:,:-1]).sum(axis=0).tolist(),
                changes=extras["changes"].sum(axis=0).tolist(),omit_min=omit.min(axis=0).tolist(),
                omit_max=omit.max(axis=0).tolist())


if __name__=="__main__":
    home.run(sys.modules[__name__])
