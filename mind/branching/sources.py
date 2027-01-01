"""Matched regrouping of the same historical segments, no additional fitting."""
import json
from pathlib import Path
import signal
import time

import numpy as np

from branching.chronology import trace
from branching.screen import DEST,OFFSETS
from branching.verify import verify
from compare import cpu,digest,lock
from hiring.controls import check
from hiring.run import interrupt
from innovation.report import HOMES
from predictive.screen import streams
from renewal.report import write

RECEIPT = DEST/"sources.json"
FILES = ("branching/SOURCES.md","branching/sources.py","branching/chronology.py",
         "branching/results/paths.npz","branching/results/summary.json")
LABELS = ("Mixed mean","Separate mean","Mixed chosen","Separate chosen",
          "Mixed hindsight","Separate hindsight","Historical local","Support fit")
PAIRS = ((1,0),(3,2),(5,4),(3,1),(2,0),(3,5),(2,4),(5,6),(3,6),(3,7))


def programs(a,w):
    # Fixed ordering. Only the two diagnostic programs used destination data.
    return np.vstack((a["programs"][:8,w,0,10],np.delete(a["programs"][0,:,0,12],w,axis=0),
                      a["programs"][0,w,0,[12,7]]))


def evaluate(a):
    streams9 = streams()
    rows,lookups = [],0
    for w,stream in enumerate(streams9):
        tree = programs(a,w)
        costs = np.empty((2,18,3))
        hashes = []
        for j,offset in enumerate(OFFSETS):
            fragment = stream[offset:offset+200]
            observed = []
            for i,row in enumerate(tree):
                h,c,_,_,n = trace(fragment,row.tobytes())
                lookups += n
                observed.append(h.decode())
                costs[j,i] = c
            hashes.append(observed)
        rows.append(dict(costs=costs.tolist(),hashes=hashes))
    return rows,lookups


def summarize(rows,a):
    check(len(rows)==9,"Missing destination")
    values,settings,unique,hits = [],[],[],[]
    for w,row in enumerate(rows):
        c = np.array(row["costs"])
        h = np.array(row["hashes"],dtype="S64")
        tree = programs(a,w)
        check(c.shape==(2,18,3) and h.shape==(2,18) and
              np.all(np.diff(c,axis=-1,prepend=0)>0),"Invalid replay")
        for j in range(2):
            for i in (*range(8),16,17):
                seed,col = (i,17) if i<8 else (0,19 if i==16 else 14)
                check(np.array_equal(c[j,i],a["costs"][seed,w,j,col]) and
                      h[j,i]==a["hashes"][seed,w,j,col],"Repeated trajectory changed")
            same = {}
            for i,t in enumerate(tree):
                key = t.tobytes()
                check(same.setdefault(key,h[j,i])==h[j,i],"Same tree changed forecast")
        means = c[1,:16].reshape(2,8,3).mean(axis=1)
        choices = c[:,:16,-1].reshape(2,2,8).argmin(axis=2)+[0,8]
        chosen,oracle = choices
        hits.append(c[1,chosen,-1]==c[1,oracle,-1])
        settings.append(choices.tolist())
        unique.append([[len(np.unique(tree[k:k+8],axis=0)),len(set(h[1,k:k+8]))] for k in (0,8)])
        values.append(np.vstack((means,c[1,chosen],c[1,oracle],c[1,16:])))
    values = np.stack(values)
    windows = np.diff(values,axis=-1,prepend=0)/[25,75,100]
    endpoint = values[:,:,-1]/200
    records = []
    for x,y in PAIRS:
        diff = endpoint[:,y]-endpoint[:,x]
        omit = (diff.sum()-diff)/8
        records.append(dict(a=x,b=y,saving=float(diff.mean()),wins=int((diff>0).sum()),
                            ties=int((diff==0).sum()),lo=float(omit.min()),hi=float(omit.max())))
    return dict(choices=settings,distinct=unique,endpoint=endpoint.tolist(),
                mean=endpoint.mean(axis=0).tolist(),windows=windows.mean(axis=0).tolist(),
                hits=np.array(hits).sum(axis=0).tolist(),contrasts=records,
                criterion=bool(records[1]["saving"]>=.1 and records[1]["wins"]>=6))


def render(doc):
    z = doc["summary"]
    out = ["# Keep eight donors separate or pool them?","",
           "Exploratory [regrouping](../SOURCES.md) using identical historical data and no new fitting. Each menu used 64 source segments in eight equal training sets. Choices use only preceding support unless marked hindsight. Local diagnostics are outside both menus. Each result is a raw loss in bits per byte. Lower is better.","",
           "| Menu | First 25 | Next 75 | Final 100 | Full 200 |",
           "| --- | ---: | ---: | ---: | ---: |"]
    for label,windows,mean in zip(LABELS,z["windows"],z["mean"],strict=True):
        out.append(f"| {label} | "+" | ".join(f"{x:.5f}" for x in windows+[mean])+" |")
    out.extend(["","## Savings at 200 bytes","","Positive values favor the first menu. The omission range drops one destination at a time. The same nine inputs and programs are reused. These are descriptive sensitivity checks.","",
                "| Comparison | Savings | Wins | Ties | Drop one home |","| --- | ---: | ---: | ---: | ---: |"])
    for r in z["contrasts"]:
        out.append(f"| {LABELS[r['a']]} vs {LABELS[r['b']]} | {r['saving']:+.6f} | {r['wins']} | {r['ties']} | [{r['lo']:+.6f}, {r['hi']:+.6f}] |")
    out.extend(["","## Earlier choices","","Each pair counts distinct programs and distinct query forecasts out of eight. Panels use zero-based indexing. Local losses and all individual costs are in the [receipt](sources.json).","",
                "| Destination | Mixed panel | Separate home | Mixed diversity | Separate diversity | Mixed chosen | Separate chosen | Best mixed | Best separate |",
                "| --- | ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: |"])
    for w,(choices,unique,row) in enumerate(zip(z["choices"],z["distinct"],z["endpoint"],strict=True)):
        panel,k = choices[0]
        src = [v for i,v in enumerate(HOMES) if i!=w][k-8]
        pairs = " | ".join(f"{a} / {b}" for a,b in unique)
        out.append(f"| {HOMES[w]} | {panel} | {src} | {pairs} | "+" | ".join(f"{x:.5f}" for x in row[2:6])+" |")
    out.extend(["",f"Support found a cheapest query program in {z['hits'][0]} of nine mixed menus and {z['hits'][1]} of nine separate menus. The descriptive criterion of 0.10 bits per byte and six wins was {'met' if z['criterion'] else 'missed'}. No eligibility decision depends on this result.","",
                f"The chronological audit replayed {doc['predictions']:,} predictions and {doc['lookups']:,} lag tests in {doc['cpu_s']:.2f} CPU seconds and {doc['elapsed_s']:.2f} elapsed seconds."])
    return "\n".join(out)+"\n"


def main():
    with lock():
        signal.signal(signal.SIGTERM,interrupt)
        t,used = time.monotonic(),cpu()
        verify()
        files = {p:digest(Path(p)) for p in FILES}
        with np.load(DEST/"paths.npz",allow_pickle=False) as f:
            a = dict(f)
        if RECEIPT.exists():
            d = json.loads(RECEIPT.read_text())
            check(d["files"]==files and d["summary"]==summarize(d["rows"],a) and
                  d["predictions"]==518400 and 0<d["lookups"]<=4*d["predictions"],"Changed receipt")
        else:
            rows,lookups = evaluate(a)
            d = dict(files=files,rows=rows,summary=summarize(rows,a),predictions=9*18*2*1600,
                     lookups=lookups,cpu_s=cpu()-used,elapsed_s=time.monotonic()-t)
            check(files=={p:digest(Path(p)) for p in FILES},"Sources changed")
            tmp = RECEIPT.with_suffix(".tmp")
            tmp.write_text(json.dumps(d,indent=2,allow_nan=False)+"\n")
            tmp.replace(RECEIPT)
        write(DEST/"SOURCES.md",render(d))
        print("Source regrouping verified",d["summary"]["contrasts"][1])


if __name__=="__main__":
    main()
