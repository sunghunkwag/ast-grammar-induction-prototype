"""Price all two-history pruning rules in the external judge, never in a native worker."""
import json
from math import fsum
import os
import multiprocessing
from pathlib import Path
import sys

import numpy as np

from compare import cpu,digest
from hiring.controls import check
from hiring.run import worker_start
from innovation.screen import arrays_digest,sha
from interleave import mix
from judge import branching_memory,extended,home
from judge.cycle import LOSS
from branching_memory import controls
from judge import regimes
from branching_memory.score import LABELS,summarize
from pooling.tables import _PRICES,_UNIT

ROOT = Path("local/branching_memory")
DEST = Path("branching_memory/results")
OFFSETS = (12825,13025)
FIELDS = ("costs","hashes","states","masks")
FILES = ("branching_memory/SCREEN.md","branching_memory/screen.py","branching_memory/controls.py","branching_memory/score.py",
         "judge/branching_memory.py","tests/test_branching_memory_screen.py","tests/test_branching_memory_bank.py",
         "tests/test_branching_memory_controls.py","tests/test_branching_memory_score.py",*extended.SOURCES,*controls.FILES)


def work():
    t,v = 72*1024,18*1600
    return dict(native_visits=864,compared_packets=288*1600,training_segments=72,
                recipient_segments=18,width_ticks=(t+v)*32,bank_codes=(t+v)*32*16,
                train_terms=t*16*32,recipient_terms=v*16*32,
                train_prices=t*16,grid_prices=v*16,trace_prices=v*16,
                winner_checks=v,private_terms=v*16,
                change_ticks=(t+v)*32-90*560,scheduled_parent_ticks=((t+v)*32-90*560)*16*2,
                greedy_check_ticks=t*32,fit_prices=144*2*8*16+9*8*(2+4+6+8)*16,
                fits=144*2+36,permutations=144,external_prices=288*1600*119,
                **controls.work())


POLICIES = (np.arange(16)[:,None]>>np.arange(4))&1


def best(rows):
    check(rows.dtype==np.uint64 and rows.shape[1:]==(16,) and 1<=len(rows)<=64,"Price inventory")
    return int(rows.astype(object).sum(axis=0).argmin())


def growth(training,w):
    rows = training[np.arange(9)!=w]
    return np.array([best(rows[:,:k].reshape(-1,16)) for k in (2,4,6,8)],dtype=np.uint8)


def masks(training,w,seed):
    foreign = best(training[np.arange(9)!=w,(seed-1)%8])
    local = best(training[w])
    bits = POLICIES[foreign]
    ids = np.arange(4)
    def pack(b):
        return int(b @ (1<<ids))
    shuffle = np.random.Generator(np.random.PCG64(seed)).permutation(bits)
    return np.array([foreign,pack(shuffle),local,pack(bits[ids&1]),pack(bits[ids&2]),
                     pack(bits[ids^2]),pack(bits[ids^1])],dtype=np.uint8)


def paths(y,row):
    q = row["codes"]
    check(q.shape==(len(y),32,16) and q.dtype==np.int32 and np.all((q>0)&(q<65536)),"Bank")
    # Force a contiguous width axis to keep the reduction order deterministic.
    table = np.column_stack([mix.mixture(y,np.ascontiguousarray(q[:,:,m]))
                             for m in range(16)]).astype(np.int32)
    grid = _PRICES[np.where(y[:,None],table,65536-table)].sum(axis=0,dtype=np.uint64)
    tags = np.array([sha(p,"<u2") for p in table.T],dtype="S64")
    return table,grid,tags


def record(y,training=False):
    row = branching_memory.bank(y)
    table,grid,tags = paths(y,row)
    info = dict(stats=row["stats"],cells=row["cells"])
    if training:
        check(np.array_equal(row["codes"][:,:,0],regimes.bank(y)["codes"][:,:,3]),"Greedy training drift")
        return dict(**info,training=grid,unique=np.int64(len(set(tags))))
    trace = home.price(y,table)
    check(np.array_equal(trace[:,-1],grid.astype(float)/_UNIT),"Wire charge mismatch")
    winner = int(grid.argmin())
    assigned = [int(v) if bit else 65536-int(v) for bit,v in zip(y,table[:,winner],strict=True)]
    check(sum(int(_PRICES[x]) for x in assigned)==int(grid[winner]) and
          fsum(float(LOSS[x]) for x in assigned)==trace[winner,-1],"Winner repricing")
    private = mix.mixture(y,np.ascontiguousarray(table))
    old = controls.record(y)
    check(np.array_equal(row["codes"][:,:,0],old["old"]["row"]["codes"][:,:,3]),"Common assignment drift")
    return dict(evidence=dict(**info,grid=grid,trace=trace,tags=tags),
                winner=winner,y=y,table=table,private=private,old=old)


def source_id():
    return home.version({k:digest(Path(k)) for k in (*home.COMMON,*FILES)})


def train_receipt(path,key):
    with np.load(path,allow_pickle=False) as f:
        info = json.loads(f["info"].item())
        row = {k:f[k] for k in f.files if k!="info"}
    check(info["key"]==key and info["sha256"]==arrays_digest(row.values())
          and info["cpu_s"]>0,"Historical checkpoint drift")
    return row


def build(job):
    w,signature,data = job
    def bits(a,n):
        return np.unpackbits(np.frombuffer(data[a:a+n],dtype=np.uint8)).astype(np.int64)
    path = ROOT/f"train-{w:02}.npz"
    key = [signature,w]
    if not path.exists():
        used = cpu()
        training = home.stack([record(bits(i,128),True) for i in range(0,1024,128)])
        info = dict(key=key,sha256=arrays_digest(training.values()),cpu_s=cpu()-used)
        tmp = path.with_suffix(".tmp")
        with tmp.open("wb") as f:
            np.savez_compressed(f,**training,info=json.dumps(info))
            f.flush()
            os.fsync(f.fileno())
        tmp.replace(path)
    training = train_receipt(path,key)
    print("Verified historical home",w,flush=True)
    return training,[record(bits(a,200)) for a in OFFSETS]


def prepare(data):
    old = controls.archived()
    signature = source_id()
    with multiprocessing.get_context("fork").Pool(4,initializer=worker_start) as pool:
        # Only the initial history and the registered pair are read by build().
        rows = pool.map(build,[(w,signature,buf) for w,buf in enumerate(data)],chunksize=1)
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
    priors = controls.forecasts(row["old"],old)
    q = np.column_stack((priors,table[:,[0,15,12]],row["private"],table[:,decisions],
                         table[:,row["winner"]]))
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
    refs = arrays["costs"][0,:,1][:,[91,115,117,120]]
    values = np.concatenate((forward,refs),axis=1)/[25,100,200]
    means = values.mean(axis=2)
    gains = -np.diff(means[:,:4],axis=1)
    omit = (gains.sum(axis=0)-gains)/8
    bits = POLICIES[rules]
    return dict(prefixes=values.mean(axis=0).tolist(),homes=means.tolist(),means=means.mean(axis=0).tolist(),
                adjacent=gains.mean(axis=0).tolist(),switches=(bits[:,1:]!=bits[:,:-1]).sum(axis=(0,2)).tolist(),
                rule_changes=(rules[:,1:]!=rules[:,:-1]).sum(axis=0).tolist(),
                changes=extras["changes"].sum(axis=0).tolist(),omit_min=omit.min(axis=0).tolist(),
                omit_max=omit.max(axis=0).tolist())


if __name__=="__main__":
    extended.run(sys.modules[__name__])
