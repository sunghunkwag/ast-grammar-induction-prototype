"""Enumerate every omission of two query destinations without refitting."""
from itertools import combinations
import json
from pathlib import Path

import numpy as np

from compare import digest
from hiring.controls import check
from innovation.report import HOMES
from regimes.carryover import ARCHIVE,CONTRASTS,DEST,RECEIPT,effects
from renewal.report import write

NAMES = ("Read","Keep","Both","Interaction","vs Allow","vs Private","vs Local")


def contrasts():
    receipt = json.loads(RECEIPT.read_text())
    check(receipt["files"]=={p:digest(Path(p)) for p in receipt["files"]}
          and digest(ARCHIVE)==receipt["sha256"],"Changed inputs")
    with np.load(ARCHIVE,allow_pickle=False) as f:
        values = effects(f["prices"])
    with np.load(DEST/"paths.npz",allow_pickle=False) as f:
        c = f["costs"][:,:,1]
    summary = json.loads((DEST/"summary.json").read_text())
    table = []
    for name in CONTRASTS[:4]:
        table.append((values[name][:,:,2],receipt["analysis"][name][2]["omit"]))
    for label,col in zip(("allow","private_regime","local_regime"),(91,95,98),strict=True):
        gap = c[:,:,col]-c[:,:,96]
        table.append(((gap[:,:,2]-gap[:,:,1])/100,summary["windows"][label][2]["omit"]))
    for v,observed in table:
        omit = [np.delete(v,w,axis=1).mean() for w in range(9)]
        expected = omit if len(observed)==9 else [min(omit),max(omit)]
        check(np.allclose(expected,observed,rtol=0,atol=1e-12),"Single omissions disagree")
    return np.stack([v.mean(axis=0) for v,_ in table],axis=1)


def pairs(values):
    check(values.shape==(9,len(NAMES)) and np.isfinite(values).all(),"Wrong inventory")
    return {(i,j):np.delete(values,(i,j),axis=0).mean(axis=0) for i,j in combinations(range(9),2)}


def render(values):
    rows = pairs(values)
    out = ["# Does the result depend on a pair of destinations?","",
           "This [exploratory check](../OMISSIONS.md) followed inspection of individual results. "
           "All columns show last-window savings in bits per byte. Only scoring changes. Each "
           "row averages the same 16 paired seeds across seven destinations. Rows overlap and "
           "provide no independent replication.","",
           "Read compares the foreign rule to denial with counts retained. Keep measures the "
           "effect of keeping counts with reads denied. Both compares foreign reads plus retained "
           "counts to denial with erasure. Interaction measures how retention changes the effect "
           "of reads. The last three columns compare foreign reads to allowing both, private "
           "online mixing and fitting the rule on local history. Positive favors the intervention.","",
           "| Omitted | "+" | ".join(NAMES)+" |","| --- |"+" ---: |"*len(NAMES)]
    data = np.stack(list(rows.values()))
    def add(label,x):
        out.append(f"| {label} | "+" | ".join(f"{v:+.6f}" for v in x)+" |")
    add("None",values.mean(axis=0))
    out.append("| Strictly positive / 36 | "+" | ".join(map(str,(data>0).sum(axis=0)))+" |")
    add("Minimum",data.min(axis=0))
    add("Maximum",data.max(axis=0))
    for (i,j),r in rows.items():
        add(HOMES[i]+" and "+HOMES[j],r)
    out.extend(["","The calculation uses four archived contrasts and three primary comparisons, "
                "checks all single-omission values or ranges and computes 252 paired omission "
                "means. No search, training or new observations. [Generator](../omissions.py)"])
    return "\n".join(out)+"\n"


if __name__=="__main__":
    write(DEST/"OMISSIONS.md",render(contrasts()))
