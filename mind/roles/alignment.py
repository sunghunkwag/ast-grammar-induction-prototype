"""Hold the number of excluded lags fixed and separate three interventions."""
import json
import multiprocessing
import os
from pathlib import Path
import re
import signal
import time

import numpy as np

from compare import cpu,digest,lock
from hiring.controls import check
from hiring.run import worker_start,interrupt
from innovation.screen import sha
from judge import home,removal
from predictive.screen import streams
from renewal.report import write
from roles import tables,verify,contrasts
from roles.screen import DEST,OFFSETS

FILES = ("roles/ALIGNMENT.md","roles/alignment.py","roles/contrasts.py","judge/removal.py",
         "tests/test_roles_removal.py","tests/test_roles_contrasts.py","tests/test_roles_alignment.py",
         "roles/verify.py","phrases/verify.py","roles/results/summary.json","roles/results/paths.npz")
RECEIPT = DEST/"alignment.json"
ARCHIVE = DEST/"alignment.npz"


def work():
    ticks = 72*1024+9*1600
    past = 128*(72*sum(range(8))+9*sum(range(13)))
    return dict(native_steps=0,training_segments=72,queries=9,
                rank_scores=64*(72*8+9*13),rank_pairs=64*past,
                indexed=9*64*past,bank_codes=9*64*ticks,fit_prices=72*1024*9*64,
                tables=8*9*9,forecast_paths=8*9*25,prices=8*9*25*1600,
                original_paths=16*9*2,original_prefixes=16*9*2*3)


def build(job):
    train,query = job
    def bits(x):
        return np.unpackbits(np.frombuffer(x,dtype=np.uint8)).astype(np.int64)
    loss = []
    for x in train:
        y = bits(x)
        q,cells,_ = removal.bank(y)
        loss.append([tables.totals(tables.block_costs(y,b),c) for b,c in zip(q,cells,strict=True)])
    y = bits(query)
    return np.stack(loss),(y,*removal.bank(y))


def fit(training):
    check(training.shape==(9,8,9,16,64) and training.dtype==np.uint64,"Wrong table input")
    return np.stack([np.delete(training,w,axis=0).astype(object).sum(axis=0).argmin(axis=-1)
                     for w in range(9)],axis=1).astype(np.uint8)


def choose(rule,cells):
    """Three mask sequences for each knockout and one original sequence."""
    base = rule[0,cells[0]]
    positions = np.broadcast_to(base,cells[1:].shape)
    recell = rule[0,cells[1:]]
    refit = np.take_along_axis(rule[1:],cells[1:],axis=1)
    return base,np.stack((positions,recell,refit))


def forecasts(q,rule,cells):
    base,actions = choose(rule,cells)
    t = np.arange(q.shape[1])
    original = q[0,t,base[t//128]]
    candidates = q[np.arange(1,9)[None,:,None],t,actions[:,:,t//128]]
    return np.column_stack((original,candidates.reshape(24,len(t)).T))


def replay(a):
    k = OFFSETS[1]
    jobs = [([s[j:j+128] for j in range(0,1024,128)],s[k:k+200]) for s in streams()]
    with multiprocessing.get_context("fork").Pool(4,initializer=worker_start) as pool:
        results = pool.map(build,jobs,chunksize=1)
        pool.close()
        pool.join()
    training = np.stack([x for x,_ in results])
    check(np.array_equal(training[:,:,:2],a["training"][:,:,[0,3]]),"Historical replay drift")
    rules = fit(training)
    costs = np.empty((8,9,25,3))
    hashes = np.empty((8,9,25),dtype="S64")
    positions,categories = [],[]
    for w,(_,record) in enumerate(results):
        y,q,cells,lags = record
        positions.append(lags)
        categories.append(cells)
        for i in range(8):
            paths = forecasts(q,rules[i,w],cells)
            costs[i,w] = home.price(y,paths)
            hashes[i,w] = [sha(row,"<u2") for row in paths.T]
    return dict(costs=costs,hashes=hashes,rules=rules,
                training=np.array([sha(row,"<u8") for row in training.transpose(2,0,1,3,4)],dtype="S64"),
                lags=np.asarray(positions,dtype=np.uint8),cells=np.asarray(categories,dtype=np.uint8))


def analyze(a,r):
    fields = dict(costs=((8,9,25,3),"<f8"),hashes=((8,9,25),"S64"),rules=((8,9,9,16),"u1"),
                  training=((9,),"S64"),lags=((9,9,13,6),"u1"),cells=((9,9,13),"u1"))
    check(set(fields)==set(r),"Changed alignment inventory")
    for k,(shape,dtype) in fields.items():
        check(r[k].dtype==np.dtype(dtype) and r[k].shape==shape,"Changed "+k)
        if dtype=="S64":
            check(all(re.fullmatch(rb"[0-9a-f]{64}",x) for x in r[k].flat),"Bad hash")
    check((r["rules"]<64).all() and (r["cells"]<16).all(),"Bad actions")
    lags = r["lags"]
    check(np.all((lags>0)&(lags<=64)) and np.all(np.diff(np.sort(lags,axis=-1),axis=-1)>0)
          and np.all(lags[:,1:]%8!=np.arange(8)[None,:,None,None]),"Invalid knockout")
    for k in ("cells","lags"):
        check(np.array_equal(r[k][:,:2],a[k][:,1][:,[0,3]]),"Changed original "+k)
    both = np.arange(16)%8
    for j,(bank,rule,column,path) in enumerate(((0,2,35,0),(3,5,41,17))):
        check(sha(a["training"][:,:,bank],"<u8").encode()==r["training"][j],"Training changed")
        check(np.array_equal(r["rules"][both,:,j],a["rules"][:,:,1,rule]),"Refit changed")
        for key in ("costs","hashes"):
            check(np.array_equal(r[key][both,:,path],a[key][:,:,1,column]),"Original path drift")
    for w in range(9):
        known = {}
        for tag,row in zip(r["hashes"][:,w].flat,r["costs"][:,w].reshape(-1,3),strict=True):
            check(np.array_equal(known.setdefault(tag,row),row),"Duplicate costs disagree")
    c = r["costs"][both]
    return contrasts.analyze(c[:,:,1:].reshape(16,9,3,8,3),c[:,:,0])


def render(doc):
    w = doc["work"]
    return "\n".join(["# Excluding eight of the 64 lags","",
        "The [registered comparison](../ALIGNMENT.md) follows the [primary study](RESULTS.md). Each exclusion leaves 56 positions. Residue 0 removes positions 8, 16, …, 64. All conditions use exactly the same nine queries and eight historical panels. No support selection, native mixture or new data was involved.","",
        contrasts.render(doc["results"]),"","## Replication and work","",
        "We reconstructed the original dynamic and excluded conditions, including exact historical tables, lag orders, evidence cells, fitted actions, all 288 path checks and 864 prefix prices. Each distinct historical panel was evaluated once and reused for its identical paired seed. The same primary count and strength functions were used.","",
        f"The replay used {w['rank_scores']:,} strength scores on {w['rank_pairs']:,} prior pairs, {w['indexed']:,} past entries during reindexing and {w['bank_codes']:,} mask forecasts. It priced {w['fit_prices']:,} historical predictions to fit {w['tables']} tables. Evaluation priced {w['prices']:,} predictions across {w['forecast_paths']:,} paths. No extra native steps were taken. The run took {doc['cpu_s']:.3f} CPU seconds and {doc['elapsed_s']:.3f} elapsed seconds including the primary archive check.","",
        "These results describe relative lag spacing. They cannot identify whether a periodicity is due to encoding or the underlying process. This test provides no evidence from new kinds and makes no change to the opportunity gate.","",
        "[Receipt](alignment.json) · [Compact paths and digests](alignment.npz) · [Analysis](../contrasts.py)",""])


def main():
    t,used = time.monotonic(),cpu()
    verify.verify()
    files = {k:digest(Path(k)) for k in FILES}
    with np.load(DEST/"paths.npz",allow_pickle=False) as f:
        a = dict(f)
    if RECEIPT.exists():
        doc = json.loads(RECEIPT.read_text())
        check(doc["files"]==files and doc["work"]==work() and doc["archive"]==digest(ARCHIVE),
              "Changed alignment inputs")
        with np.load(ARCHIVE,allow_pickle=False) as f:
            check(doc["results"]==analyze(a,dict(f)),"Changed intervention results")
    else:
        with lock():
            signal.signal(signal.SIGTERM,interrupt)
            check(not RECEIPT.exists(),"Completed comparison")
            r = replay(a)
            result = analyze(a,r)
            check(files=={k:digest(Path(k)) for k in FILES},"Input drift during replay")
            tmp = ARCHIVE.with_suffix(".tmp")
            with tmp.open("wb") as f:
                np.savez_compressed(f,**r)
                f.flush()
                os.fsync(f.fileno())
            tmp.replace(ARCHIVE)
            doc = dict(files=files,archive=digest(ARCHIVE),work=work(),results=result,
                       cpu_s=cpu()-used,elapsed_s=time.monotonic()-t)
            tmp = RECEIPT.with_suffix(".tmp")
            tmp.write_text(json.dumps(doc,allow_nan=False,indent=2)+"\n")
            tmp.replace(RECEIPT)
    write(DEST/"ALIGNMENT.md",render(doc))
    print("Specific",doc["results"]["specific"])


if __name__=="__main__":
    main()
