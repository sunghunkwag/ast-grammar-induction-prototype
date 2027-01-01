"""Price all dormant profile read rules in the external judge, never in a native worker."""
from math import fsum
import multiprocessing
from pathlib import Path
import sys

import numpy as np

from hiring.controls import check
from hiring.run import worker_start
from innovation.screen import sha
from interleave import mix
from judge import regimes,extended,home
from judge.cycle import LOSS
from regimes import controls
from merging.screen import best,growth,POLICIES
from regimes.score import LABELS,summarize
from pooling.tables import _PRICES,_UNIT

ROOT = Path("local/regimes")
DEST = Path("regimes/results")
OFFSETS = (12025,12225)
FIELDS = ("costs","hashes","states","masks")
FILES = ("regimes/SCREEN.md","regimes/screen.py","regimes/controls.py","regimes/score.py",
         "judge/regimes.py","tests/test_regimes_screen.py","tests/test_regimes_bank.py",
         "tests/test_regimes_controls.py","tests/test_regimes_score.py",*extended.SOURCES,*controls.FILES)


def work():
    t,v = 72*1024,18*1600
    return dict(native_visits=864,compared_packets=288*1600,training_segments=72,
                recipient_segments=18,width_ticks=(t+v)*32,bank_codes=(t+v)*32*6,
                train_terms=t*256*32,recipient_terms=v*256*32,
                train_prices=t*256,grid_prices=v*256,trace_prices=v*256,
                winner_checks=v,private_terms=v*256,fixed_terms=v*3*32,
                identity_terms=288*1600*32,change_ticks=(t+v)*32-90*560,
                fits=144*2+36,permutations=144,external_prices=288*1600*97,
                **controls.work())


def masks(training,w,seed):
    foreign = best(training[np.arange(9)!=w,(seed-1)%8])
    local = best(training[w])
    bits = POLICIES[foreign,:8].astype(np.uint8)
    shuffle = np.random.Generator(np.random.PCG64(seed)).permutation(bits)
    def ablate(ignore):
        return int(bits[np.arange(8)&~ignore] @ (1<<np.arange(8)))
    return np.array([foreign,int(shuffle @ (1<<np.arange(8))),local,
                     ablate(4),ablate(2),ablate(1)],dtype=np.uint8)


def access(row):
    """Number of times the pair of cells occurred at a complete change group."""
    n = len(row["cells"])
    result = np.zeros(81,dtype=np.int64)
    for i,s in enumerate(range(2,34)):
        a,b = row["cells"][s:n//s*s:s,i].T
        result += np.bincount(a*9+b,minlength=81)
    return result.reshape(9,9)


def member(row,mask,swap=False):
    c = row["cells"]
    recent = POLICIES[mask,c[...,0]].astype(np.int8)
    older = POLICIES[mask,c[...,1]].astype(np.int8)
    head = recent+2*older
    if swap:
        head = np.where(c[...,1]!=8,older+2*recent,head)
    return np.take_along_axis(row["codes"],head[...,None],axis=2)[...,0]


def paths(y,row):
    """Precompute the four group posteriors, then mix each policy over widths."""
    q,c = row["codes"],row["cells"]
    check(q.shape==(len(y),32,4) and q.dtype==np.int32 and np.all((q>0)&(q<65536))
          and c.shape==(len(y),32,2) and c.dtype==np.int8 and np.all((c>=0)&(c<=8))
          and not np.any((c[...,0]==8)&(c[...,1]!=8)),"Malformed bank")
    table = np.column_stack([mix.mixture(y,member(row,m)) for m in range(256)]).astype(np.int32)
    grid = _PRICES[np.where(y[:,None],table,65536-table)].sum(axis=0,dtype=np.uint64)
    tags = np.array([sha(p,"<u2") for p in table.T],dtype="S64")
    return table,grid,tags


def record(y,training=False):
    row = regimes.bank(y)
    table,grid,tags = paths(y,row)
    info = dict(stats=row["stats"],access=access(row))
    if training:
        return dict(**info,training=grid,unique=np.int64(len(set(tags))))
    trace = home.price(y,table)
    check(np.array_equal(trace[:,-1],grid.astype(float)/_UNIT),"Wire charge mismatch")
    winner = int(grid.argmin())
    assigned = [int(v) if bit else 65536-int(v) for bit,v in zip(y,table[:,winner],strict=True)]
    check(sum(int(_PRICES[x]) for x in assigned)==int(grid[winner]) and
          fsum(float(LOSS[x]) for x in assigned)==trace[winner,-1],"Winner repricing")
    private = mix.mixture(y,np.ascontiguousarray(table))
    fixed = np.column_stack([mix.mixture(y,np.ascontiguousarray(q)) for q in
                             (row["codes"][:,:,1],row["extra"][:,:,0],row["extra"][:,:,1])])
    old = controls.record(y)
    return dict(evidence=dict(**info,grid=grid,trace=trace,tags=tags),
                winner=winner,fixed=fixed,row=row,y=y,table=table,private=private,old=old)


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
    swapped = mix.mixture(y,member(row["row"],int(decisions[0]),swap=True))
    priors = controls.forecasts(row["old"],old)
    q = np.column_stack((priors,table[:,[0,255]],row["fixed"],row["private"],
                         table[:,decisions[:3]],swapped,table[:,decisions[3:]],table[:,row["winner"]]))
    check(q.shape==(len(y),len(LABELS)-7),"Control inventory")
    return q,dict(masks=decisions)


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
    refs = arrays["costs"][0,:,1][:,[90,91,95,98]]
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
    extended.run(sys.modules[__name__])
