"""Held-home portability check on published scalar costs, without native learners."""
from collections import Counter
import csv
import json
from math import fsum
from pathlib import Path

import numpy as np

from compare import digest
from cycle.score import CHARGE, FULL, NAMES, REF, choice
from cycle.screen import DEST, verify
from hiring.stats import SEEDS, _interval


def pick(examples, options):
    return min(options,key=lambda j: fsum(x[j] for x in examples))


def evaluate(samples):
    rows=[]
    for seed in SEEDS:
        queries=[samples[seed,w,"query"] for w in range(9)]
        shared_ref=pick(queries,REF)
        shared_full=pick(queries,FULL)
        for w,q in enumerate(queries):
            support=[samples[seed,i,"support"] for i in range(9) if i!=w]
            ref=pick(support,REF)
            full=pick(support,FULL)
            local=choice(samples[seed,w,"support"],FULL)
            rows.append(dict(seed=seed,world=w,held_reference=NAMES[ref],held_full=NAMES[full],
                             local=NAMES[local],shared_reference=NAMES[shared_ref],
                             shared_full=NAMES[shared_full],paid=q[0]+CHARGE,
                             held_gain=q[ref]-q[full],vs_delay=q[2]-q[full],vs_local=q[local]-q[full],
                             hindsight_gain=q[shared_ref]-q[shared_full]))
    return rows


def stats(rows):
    def rate(records,field):
        return 100*fsum(r[field] for r in records)/fsum(r["paid"] for r in records)
    costs={}
    for k in ("held_gain","vs_delay","vs_local","hindsight_gain"):
        paired=_interval(rate([r for r in rows if r["seed"]==s],k) for s in SEEDS)
        costs[k]=dict(pooled_pct=rate(rows,k),paired_95=paired)
    counts={k:dict(Counter(r[k] for r in rows)) for k in
            ("held_reference","held_full","local","shared_reference","shared_full")}
    return dict(costs=costs,counts=counts,different=sum(r["held_reference"]!=r["held_full"] for r in rows),
                source_sha256=digest(DEST/"losses.npz"),plan_sha256=digest(Path("cycle/PORTABILITY.md")))


def calculate():
    verify()
    with (DEST/"visits.csv").open() as f, np.load(DEST/"losses.npz",allow_pickle=False) as a:
        samples={(int(r["seed"]),int(r["world"]),r["phase"]):v.tolist()
                 for r,v in zip(csv.DictReader(f),a["losses"],strict=True)}
    rows=evaluate(samples)
    return dict(summary=stats(rows),folds=rows)


if __name__=="__main__":
    doc=calculate()
    file=DEST/"portability.json"
    if file.exists():
        if doc!=json.loads(file.read_text()):
            raise ValueError("Portability result differs")
    else:
        file.write_text(json.dumps(doc,indent=2,allow_nan=False)+"\n")
    print(doc["summary"]["counts"],doc["summary"]["different"])
    for k,v in doc["summary"]["costs"].items():
        print(k,v["pooled_pct"],v["paired_95"]["lower"],v["paired_95"]["upper"])
