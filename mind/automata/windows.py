"""Archive-only disjoint windows with the same support-selected setting for both arms."""
import json
from pathlib import Path
import time

import numpy as np

from automata import score,verify
from compare import cpu,digest
from hiring.controls import check
from hiring.stats import _interval
from innovation.report import interval,HOMES
from innovation.score import group
from pooling import score as pooling_score,verify as pooling_verify
from renewal.report import write

DEST = Path("automata/results")
RECEIPT = DEST/"windows.json"
INPUTS = ("automata/WINDOWS.md","automata/windows.py","pooling/results/paths.npz",
          "automata/results/paths.npz")
LABELS = ("First 25","Next 75","Last 100","Full 200")


def compare(costs,foreign,control):
    a = costs[:,:,:,foreign,:]
    b = costs[:,:,:,control,:]
    chosen = (a[:,:,0,:,-1]+b[:,:,0,:,-1]).argmin(axis=2)
    s,w = np.indices(chosen.shape)
    delta = b[s,w,1,chosen]-a[s,w,1,chosen]
    parts = np.diff(delta,axis=-1,prepend=0.)
    check(np.allclose(parts.sum(axis=-1),delta[:,:,-1]),"Window reconstruction failed")
    values = np.concatenate((parts,delta[:,:,2:]),axis=2)/[25,75,100,200]
    results = []
    for x in values.transpose(2,0,1):
        seed = _interval(x.mean(axis=1).tolist())
        panel = group(seed["pairs"])
        homes = x.mean(axis=0)
        omit = (homes.sum()-homes)/8
        results.append(dict(seed=seed,panel=panel,homes=homes.tolist(),
                            omit=[float(omit.min()),float(omit.max())]))
    return dict(settings=chosen.tolist(),windows=results,
                early=bool(results[0]["seed"]["mean"]>=.1 and results[0]["panel"]["lower"]>0))


def analyze():
    result = {}
    for experiment,module,prefix in (("pooling",pooling_score,"solo_"),("automata",score,"")):
        with np.load(f"{experiment}/results/paths.npz",allow_pickle=False) as f:
            costs = f["costs"]
        options = module.MENUS
        result[experiment] = {k:compare(costs,list(options[prefix+"adapt"]),list(options[prefix+k]))
                              for k in module.GROUPS if k!="adapt"}
    return result


def render(doc):
    out = ["# Does transfer save early observations?","",
           "The [protocol](../WINDOWS.md) uses one common support-selected setting per pair. Positive numbers favor the foreign table or program prior. Units are raw bits saved per byte. The two experiments used different home fragments. Each row uses all 16 paired seeds and the same nine homes. Panel intervals combine seeds eight apart. No correction for these descriptive contrasts is applied.",""]
    for study,table in doc["results"].items():
        out.extend([f"## {study.capitalize()}","","| Control | Window | Savings | Seed 95% | Panel 95% | Drop one home | Seed wins |",
                    "| --- | --- | ---: | ---: | ---: | ---: | ---: |"])
        for label,row in table.items():
            for name,rec in zip(LABELS,row["windows"],strict=True):
                lo,hi = rec["omit"]
                s = rec["seed"]
                out.append(f"| {label} | {name} | {s['mean']:+.6f} | {interval(s)} | {interval(rec['panel'])} | [{lo:+.5f}, {hi:+.5f}] | {s['wins']} |")
        out.extend(["","### Savings over private adaptation","",
                    "| Destination | First 25 | Next 75 | Last 100 | Full 200 |",
                    "| --- | ---: | ---: | ---: | ---: |"])
        private = table["private"]
        for i,home in enumerate(HOMES):
            vals = " | ".join(f"{r['homes'][i]:+.6f}" for r in private["windows"])
            out.append(f"| {home} | {vals} |")
        out.extend(["",f"The early savings criterion was {'met' if private['early'] else 'missed'}. It requires 0.10 bits per byte and a positive panel lower bound.",""])
    out.append("[Paired settings and all seed values](windows.json)")
    return "\n".join(out)+"\n"


def main():
    t,used = time.monotonic(),cpu()
    pooling_verify.verify()
    verify.verify()
    files = {k:digest(Path(k)) for k in INPUTS}
    results = analyze()
    if RECEIPT.exists():
        doc = json.loads(RECEIPT.read_text())
        check(doc["files"]==files and doc["results"]==results,"Changed window analysis")
    else:
        doc = dict(files=files,results=results,elapsed_s=time.monotonic()-t,cpu_s=cpu()-used)
        tmp = RECEIPT.with_suffix(".tmp")
        tmp.write_text(json.dumps(doc,indent=2,allow_nan=False)+"\n")
        tmp.replace(RECEIPT)
    write(DEST/"WINDOWS.md",render(doc))
    for study,d in results.items():
        print(study,[v["seed"]["mean"] for v in d["private"]["windows"]])


if __name__=="__main__":
    main()
