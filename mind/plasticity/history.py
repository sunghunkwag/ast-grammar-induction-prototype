"""Isolate the effect of growing donor histories on neutral private predictors."""
import json
from math import fsum
from pathlib import Path
import signal
import time

import numpy as np

from compare import cpu, digest, lock
from hiring.controls import check
from hiring.run import interrupt
from innovation.screen import sha
from judge.cycle import LOSS
from plasticity.neutral import neutral
from plasticity.scales import _products, _scales
from plasticity.screen import DEST, OFFSETS
from plasticity.verify import verify
from predictive.screen import streams

RECEIPT = DEST/"history.json"
FILES = ("plasticity/HISTORY.md", "plasticity/neutral.py", "plasticity/history.py",
         "plasticity/verify.py", "plasticity/results/summary.json", "plasticity/results/paths.npz")
SIZES = np.array([25, 100, 200])


def rates(data, w):
    # Accumulate raw evidence before normalizing. Shape is source × block × lag.
    src = b"".join(d[:1024] for i, d in enumerate(data) if i != w)
    pr = _products(np.unpackbits(np.frombuffer(src, dtype=np.uint8)), 512)
    totals = pr.reshape(8, 8, 64).sum(axis=0)
    return np.vstack((np.ones(64), _scales(totals), _scales(totals.cumsum(axis=0)[1::2])))


def replay():
    native = streams()
    with np.load(DEST/"paths.npz", allow_pickle=False) as archive:
        c, h, s = (archive[k] for k in ("costs", "hashes", "scales"))
    out = []
    for w, home in enumerate(native):
        r = rates(native, w)
        for i in range(16):
            check(sha(r[1+i%8], "<f8").encode() == s[i,w,0], "Donor panels differ")
        phases = []
        for j, start in enumerate(OFFSETS):
            y = np.unpackbits(np.frombuffer(home[start:start+200], dtype=np.uint8))
            q = neutral(y, r)
            prices = LOSS[np.where(y[:,None,None], q, 65536-q)].transpose(1,2,0)
            p = np.array([[[fsum(row[:k].tolist()) for k in 8*SIZES] for row in group]
                          for group in prices])
            paths = np.array([[sha(row, "<u2") for row in group]
                              for group in q.transpose(1,2,0)], dtype="S64")
            for i in range(16):
                for k, idx in ((0,23), (1+i%8,71)):
                    check(np.array_equal(paths[k], h[i,w,j,idx:idx+8]) and
                          np.array_equal(p[k], c[i,w,j,idx:idx+8]), "Neutral replay mismatch")
                check(np.array_equal(c[i,w,j,47:55], c[0,w,j,47:55]) and
                      np.array_equal(h[i,w,j,47:55], h[0,w,j,47:55]), "Private control mismatch")
            phases.append(dict(losses=p[9:].tolist(), digests=paths[9:].astype(str).tolist()))
        out.append(dict(rates=r[9:].tolist(), phases=phases))
    return out


def analyze(results):
    v = np.array([[phase["losses"] for phase in item["phases"]] for item in results])
    r = np.array([item["rates"] for item in results])
    check(r.shape == (9,4,64) and np.all(r >= .25) and np.allclose(r.sum(axis=2),64),
          "Bad scales")
    check(v.shape == (9,2,4,8,3) and np.all(np.diff(v, axis=-1, prepend=0.) > 0),
          "Invalid losses")
    with np.load(DEST/"paths.npz", allow_pickle=False) as archive:
        c = archive["costs"][0]
    p = np.concatenate((v, c[:,:,None,23:31], c[:,:,None,47:55]), axis=2)
    own = p[:,0,:,:,-1].argmin(axis=2)
    records = {}
    for label, idx in (("fixed",np.repeat(own[:,:1],6,axis=1)), ("selected", own)):
        part = p[np.arange(9)[:,None],1,np.arange(6),idx]/SIZES
        homes = part.mean(axis=2)
        mean = homes.mean(axis=0)
        contrasts = np.column_stack((-np.diff(homes[:,:4],axis=1),homes[:,4:]-homes[:,[3]]))
        omission = (contrasts.sum(axis=0)-contrasts)/8
        gain = contrasts.mean(axis=0)
        records[label] = dict(settings=idx.tolist(), switched=(np.diff(idx[:,:4],axis=1)!=0).sum(axis=0).tolist(),
                              prefixes=part.mean(axis=0).tolist(), means=mean.tolist(), homes=homes.tolist(),
                              gains=gain.tolist(), omit_min=omission.min(axis=0).tolist(),
                              omit_max=omission.max(axis=0).tolist(),
                              encouraging=bool(np.all(gain>0) and np.all(np.diff(gain[:3])>=0)))
    return dict(movement_l1=np.abs(np.diff(r,axis=1)).sum(axis=2).mean(axis=0).tolist(), **records)


def work():
    return dict(covariance_rows=9*8*8*2*448, predictions=9*2*13*8*1600,
                coordinate_updates=9*2*13*8*1600*65, archive_checks=9*2*16*2*8)


def main():
    with lock():
        signal.signal(signal.SIGTERM, interrupt)
        t, used = time.monotonic(), cpu()
        verify()
        files = {f:digest(Path(f)) for f in FILES}
        if RECEIPT.exists():
            d = json.loads(RECEIPT.read_text())
            check(files==d["files"] and d["summary"]==analyze(d["records"]) and
                  d["work"]==work(), "Diagnostic changed")
            print("History receipt verified")
            return
        rows = replay()
        summary = analyze(rows)
        check(files=={f:digest(Path(f)) for f in FILES}, "Input changed during replay")
        d = dict(files=files, records=rows, summary=summary, work=work(),
                 cpu_s=cpu()-used, elapsed_s=time.monotonic()-t)
        tmp = RECEIPT.with_suffix(".tmp")
        tmp.write_text(json.dumps(d,indent=2,allow_nan=False)+"\n")
        tmp.replace(RECEIPT)
        print("Replayed",work()["archive_checks"],"trajectories",summary["fixed"]["means"])


if __name__ == "__main__":
    main()
