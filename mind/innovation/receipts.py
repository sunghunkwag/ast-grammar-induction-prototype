"""Audit bounded per-seed checkpoints against the public path archive."""
from hashlib import sha256
import json
from math import isfinite

import numpy as np

from hiring.controls import check
from innovation.screen import DEST,FIELDS,ROOT,STEPS,arrays_digest,read_seed
from innovation.verify import verify


def audit(doc,values,private=False):
    version=sha256(json.dumps(doc["files"],sort_keys=True).encode()).hexdigest()
    check(len(doc["work"])==16 and set(doc["reused"])<=set(range(1,17)),"Bad work ledger")
    for i,receipt in enumerate(doc["work"],1):
        arrays=[values[k][i-1] for k in FIELDS]
        check(receipt["seed"]==i and receipt["version"]==version and receipt["steps"]==STEPS
              and receipt["sha256"]==arrays_digest(arrays) and
              all(isfinite(receipt[k]) and receipt[k]>0 for k in ("elapsed_s","cpu_s")),
              "Seed record differs from full archive")
        if private:
            paths,metadata=read_seed(ROOT/f"seed-{i:02}.npz",i,version)
            check(metadata==receipt and all(np.array_equal(a,b) for a,b in zip(paths,arrays,strict=True)),
                  "Local checkpoint drift")
    check(doc["fits"]==290 and doc["fit_rows"]==2227200 and doc["switches"]==4609600,
          "Filter work differs from procedure")
    check(doc["steps_with_wake"]==sum(r["steps"] for r in doc["work"])+
          doc["wake"]["steps"]+doc["transformed_wake"]["steps"],"Wrong step total")


def main(private=False):
    doc=verify()
    with np.load(DEST/"paths.npz",allow_pickle=False) as f:
        audit(doc,dict(f),private)
    print("Matched 16 seed receipts", "including local copies" if private else "from public evidence")


if __name__=="__main__":
    main()
