"""Post hoc decomposition and a boundary-constrained switching bound."""
from collections import Counter
from fractions import Fraction
from pathlib import Path
import json

import numpy as np

from branching_memory.verify import LABELS
from compare import digest
from hiring.controls import check
from hiring.stats import _interval
from innovation.report import HOMES
from innovation.score import group
from renewal.report import write
from specialize.score import CHARGE

DEST = Path("branching_memory/results")
LABEL = ("Transfer gap","Selection loss","Remaining gap")
BANK = ("Pruning paths","All paths")


def visit(c,grid,identities):
    """Exact archived binary fractions, with original first ties."""
    c = [[Fraction(float(v)) for v in row] for row in c]
    members = [[Fraction(float(v)) for v in row] for row in grid]
    check(len(c)==126 and len(members)==16 and len(identities)==141,"Changed comparison")
    best = min(m[2] for m in members)
    check(c[125][2]==best and c[118] in members,"Changed full paths")
    old = min(range(114),key=lambda i:c[i][2])
    base = min(v[2] for v in c[:118])
    gap = c[118][2]-c[old][2]
    selection = c[118][2]-best
    remaining = best-c[old][2]
    check(gap==selection+remaining and selection>=0,"Inconsistent loss budget")
    out = [gap,selection,remaining,c[0][2]+Fraction(CHARGE),base]
    for start in (125,0):
        paths = (c[:125]+members)[start:]
        def window(p,j):
            return p[j]-(p[j-1] if j else 0)
        check(all(window(p,j)>0 for p in paths for j in range(3)),"Nonpositive window loss")
        indices = [min(range(len(paths)),key=lambda i:window(paths[i],j)) for j in range(3)]
        values = [window(paths[i],j) for j,i in enumerate(indices)]
        changes = sum(identities[start+i]!=identities[start+j] for i,j in zip(indices,indices[1:]))
        loss = sum(values)
        check(loss<=best and (start or loss<=base),"Unexpected switched loss")
        out.extend([loss,max(0,base-loss),changes,*values])
    return old,out


def analyze(a):
    data,ids = [],[]
    for i in range(16):
        rows,who = [],[]
        for w in range(9):
            old,values = visit(a["costs"][i,w,1],a["trace"][w,1],
                             [*a["hashes"][i,w,1,:125],*a["tags"][w,1]])
            rows.append(values)
            who.append(old)
        data.append(rows)
        ids.append(who)
    return np.array(data,dtype=object),np.array(ids)


def ci(v):
    seed = _interval([float(x) for x in v])
    panel = group(seed["pairs"])
    def fmt(c):
        return f"[{c['lower']:+.6f}, {c['upper']:+.6f}]"
    return f"{fmt(seed)} | {fmt(panel)}"


def span(vals):
    return f"[{float(min(vals)):+.6f}, {float(max(vals)):+.6f}]"


def render(x,ids):
    rows = x.sum(axis=(0,1))
    n = x.shape[0]*x.shape[1]
    omit = [rows-x[:,w].sum(axis=0) for w in range(9)]
    share = f"{float(100*rows[1]/rows[0]):.3f}%" if rows[0]>0 else "undefined"
    out = ["# Was the wrong rule chosen?", "",
           "This [post hoc diagnosis](../BOTTLENECK.md) reuses the same nine familiar queries. "
           f"Perfect selection of a complete pruning rule would remove **{share}** of the total "
           "loss gap between transfer and the strongest previous path on each visit. Selection "
           "loss compares the foreign choice with the cheapest of all 16 rules. Remaining gap "
           "compares that member with the cheapest earlier whole path in columns 0–113. "
           "All figures in this section use bits per 200-byte visit. Positive means excess loss.", "",
           "| Quantity | Mean | Seed 95% | Panel 95% | Drop one home |",
           "| --- | ---: | ---: | ---: | ---: |"]
    for i,name in enumerate(LABEL):
        out.append(f"| {name} | {float(rows[i]/n):+.6f} | {ci(x[:,:,i].sum(axis=1)/9)} | "
                   f"{span([row[i]/128 for row in omit])} |")
    out.extend(["","The paired t intervals summarize variation across seeds and eight historical "
                "panels. No query is independent of other visits to the same home. Ties retain "
                "the first column. The final column below lists winners with their visit counts.","",
                "| Home | Transfer gap | Selection loss | Remaining gap | Best previous |",
                "| --- | ---: | ---: | ---: | --- |"])
    def describe(name,triplet):
        return f"| {name} | "+" | ".join(f"{float(v):+.6f}" for v in triplet)+" |"
    for w,name in enumerate(HOMES):
        hist = ", ".join(f"{LABELS[i].replace('_',' ')} ({v})" for i,v in sorted(Counter(ids[:,w]).items()))
        out.append(describe(name,x[:,w,:3].sum(axis=0)/16)+f" {hist} |")
    out.extend(["","| Seed | Transfer gap | Selection loss | Remaining gap |",
                "| --- | ---: | ---: | ---: |"])
    for i,row in enumerate(x):
        out.append(describe(i+1,row[:,:3].sum(axis=0)/9))
    relation = "below" if 50*rows[12]<rows[3] else "at or above"
    out.extend(["","## Could switching at the two evaluation boundaries suffice?","",
                f"The all-path saving is **{relation} 2%** before rounding. Allow the best "
                "unchanged trajectory for each of three windows after disclosure. All paths "
                "includes columns 0–124 and all 16 branch paths. No switched history feeds back "
                "into later states. Changes count switches of full forecast digests at two "
                "boundaries per visit. Window rates are bits per byte before fallback.","",
                f"The best complete Base cost {float(rows[4]):,.5f} bits over 144 visits. "
                f"All savings use the unchanged {float(rows[3]):,.5f} bit denominator and "
                "free fallback to Base. The first loss column excludes fallback.","",
                "| Paths | Loss | Loss with fallback | First 25 | Next 75 | Last 100 | Changes / 288 | Charged saving | Drop one home, % |",
                "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |"])
    for name,k in zip(BANK,(5,11),strict=True):
        rates = " | ".join(f"{float(rows[k+3+j]/(n*v)):.6f}" for j,v in enumerate((25,75,100)))
        vals = [100*r[k+1]/r[3] for r in omit]
        out.append(f"| {name} | {float(rows[k]):,.5f} | {float(rows[4]-rows[k+1]):,.5f} | {rates} | "
                   f"{rows[k+2]} | {float(100*rows[k+1]/rows[3]):.6f}% | {span(vals)} |")
    out.extend(["","This bounds hard switches on these two boundaries alone. It leaves open "
                "new predictions based on interactions or evidence inside each window. Choices "
                "use future information and never enter training. The analysis compares 157 "
                "path entries per window and visit across two banks, including aliases. No new "
                "observations, native steps or fitting.","","[Code](../bottleneck.py) · "
                "[Aggregate prices](paths.npz) · [Original result](RESULTS.md)"])
    return "\n".join(out)+"\n"


def synthetic():
    # Distinct best paths in the first, middle and last windows.
    c = np.tile([10.,20.,30.],(126,1))
    bank = np.tile([12.,24.,36.],(16,1))
    bank[0] = [1,19,35]
    bank[1] = [15,17,37]
    bank[2] = [18,31,34]
    c[118],c[125] = bank[1],bank[2]
    c[124] = [9,10,30]
    winner,row = visit(c,bank,list(range(141)))
    check(winner==0 and row[:3]==[7,3,4] and row[5:11]==[6,24,2,1,2,3]
          and row[11:]==[5,25,2,1,1,3],"Wrong identity or price")
    _,row = visit(c,bank,[0]*141)
    check(row[7]==row[13]==0,"Alias counted as a change")


if __name__=="__main__":
    synthetic()
    doc = json.loads((DEST/"summary.json").read_text())
    archive = DEST/"paths.npz"
    check(doc["evidence"][archive.name]==digest(archive) and list(LABELS)==doc["labels"],
          "Source evidence changed")
    with np.load(archive,allow_pickle=False) as f:
        data,ids = analyze(dict(f))
    check(float(data[:,:,3].sum())==doc["pooled"]["paid_bits"]
          and float(data[:,:,4].sum())==doc["pooled"]["ref_bits"],"Reference drift")
    write(DEST/"BOTTLENECK.md",render(data,ids))
