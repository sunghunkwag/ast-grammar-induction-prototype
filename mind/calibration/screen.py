"""Compare conditional confidence estimates without changing native execution."""
import csv
from hashlib import sha256
import json
import multiprocessing
from pathlib import Path
import signal
import time

import numpy as np

from calibration.score import choose,summarize
from compare import cpu,digest,lock
from hiring.controls import check
from hiring.run import interrupt,worker_start
from hiring.stats import SEEDS
from innovation.filters import bank,switches
from innovation.screen import sha
from judge.calibration import LABELS,paths
from judge.coupled import CoupledSession
from judge.cycle import LOSS
from judge.specialize import _price,_score,observe,wake
from predictive.screen import restore,streams
from specialize.score import NATIVE

DEST=Path("calibration/results")
FILES=("calibration/SCREEN.md","calibration/screen.py","calibration/score.py",
       "judge/calibration.py","judge/specialize.py","judge/coupled.py","judge/referee.py",
       "judge/cycle.py","specialize/score.py","predictive/screen.py","hiring/stats.py",
       "innovation/filters.py","innovation/score.py","innovation/screen.py",
       "innovation/results/paths.npz","innovation/results/summary.json",
       "tests/test_calibration.py","tests/test_calibration_judge.py",
       "worlds/manifest.tsv","coupled/results/states.csv","build/coupled")


def fragment(seed,state,data,weights):
    meta,packets,y=observe(seed,state,data)
    with CoupledSession(seed,arm="local") as worker:
        fresh=_score(worker,data)
        check(worker.prior==bytes(256) and not worker.replay,"Unexpected private prior")
    private,local,raw=_price(fresh,data)
    check(np.array_equal(raw,y),"Fragment drift")
    native=np.column_stack((packets[:,[0,14,7,8]],local[:,[0,14]]))
    signs=np.array([switches(data,v) for v in weights])
    q=paths(native,signs,y)
    check(q.shape==(1600,462) and np.all((q>0)&(q<65536)) and
          np.array_equal(native,q[:,:6]),"Invalid calibration path")
    # Stable prefix sums, checked independently on every original trajectory.
    costs=LOSS[np.where(y[:,None],q,65536-q)].cumsum(axis=0)[[199,799,1599]].T.copy()
    for j,k in enumerate((*NATIVE,"pool","ada_delay")):
        check(abs(costs[j,2]-(meta if j<4 else private)[k])<1e-8,"Native price drift")
    # Hash full decoded paths, never the observations.
    ids=[sha256(row.tobytes()).digest() for row in q.T.astype("<u2")]
    record=dict(steps=meta["steps"]+fresh["steps"],trace=meta["trace"],state=meta["state"],
                fresh=fresh["all_sha256"],decoded=sha256(b"".join(ids)).hexdigest(),
                distinct=len(set(ids)))
    return record,costs,ids


def measure(seed):
    state,_=restore(seed)
    data=streams()
    with np.load("innovation/results/paths.npz",allow_pickle=False) as f:
        expected=f["filters"][seed-1]
    rows=[]
    for w,stream in enumerate(data):
        filters=bank(data,w,seed)
        check([sha(v,"<i8") for v in filters]==[v.decode() for v in expected[w]],
              "Source coefficients changed")
        earlier,support,_=fragment(seed,state,stream[5625:5825],filters)
        meta,query,hashes=fragment(seed,state,stream[5825:6025],filters)
        row=dict(seed=seed,world=w,**meta,**{"support_"+k:v for k,v in earlier.items()})
        rows.append((choose(row,support,query,hashes),np.stack([support[:,2],query[:,2]])))
    print("Verified seed",seed,flush=True)
    return rows


def main():
    with lock():
        signal.signal(signal.SIGTERM,interrupt)
        start,used=time.monotonic(),cpu()
        check(not (DEST/"summary.json").exists(),"Results already exist")
        files={k:digest(Path(k)) for k in FILES}
        expected=json.loads(Path("innovation/results/summary.json").read_text())
        check(files["innovation/results/paths.npz"]==expected["evidence"]["paths.npz"] and
              files["innovation/filters.py"]==expected["files"]["innovation/filters.py"],
              "Earlier filters do not match")
        check(len(LABELS)==len(set(LABELS))==462,"Unexpected paths")
        with multiprocessing.get_context("fork").Pool(4,initializer=worker_start) as workers:
            jobs=sum(workers.map(measure,SEEDS,chunksize=1),[])
            workers.close()
            workers.join()
        rows,totals=zip(*jobs)
        doc=summarize(rows)
        sample=rows[15*9]
        info=dict(trace=sample["support_trace"],state=sample["support_state"])
        restart=wake(16,restore(16)[0],streams()[0][5625:5825],info)
        check(files=={k:digest(Path(k)) for k in FILES},"Source drift")
        DEST.mkdir(exist_ok=True)
        with (DEST/"visits.csv").open("w",newline="") as f:
            writer=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator="\n")
            writer.writeheader()
            writer.writerows(rows)
        np.savez_compressed(DEST/"prices.npz",endpoints=np.array(totals,dtype="<f8"))
        doc.update(files=files,labels=list(LABELS),numpy=np.__version__,wake=restart,
                   evidence={k:digest(DEST/k) for k in ("prices.npz","visits.csv")},
                   steps_with_wake=sum(r["steps"]+r["support_steps"] for r in rows)+restart["steps"],
                   fits=288,fit_rows=288*7680,signs=288*1600*10,
                   counter_visits=288*1600*152,corrected_forecasts=288*1600*456,
                   elapsed_s=time.monotonic()-start,cpu_s=cpu()-used)
        tmp=DEST/"summary.tmp"
        tmp.write_text(json.dumps(doc,indent=2,allow_nan=False)+"\n")
        tmp.replace(DEST/"summary.json")
        print(doc["decision"],doc["pooled"]["opportunity_pct"],flush=True)


if __name__=="__main__":
    main()
