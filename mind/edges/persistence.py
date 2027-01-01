"""Frozen-width transfer of graph decisions, reconstructed from exact price tables."""
from fractions import Fraction
from pathlib import Path

import numpy as np

from hiring.controls import check
from innovation.report import HOMES
from pooling.tables import _UNIT
from renewal.report import write

DEST = Path("edges/results")
GROUPS = ("Unseen","Tied","Unique")


def compare(s,q,policies):
    """All fitted choices here depend on support prices or the historical rules."""
    s,q = s.astype(object),q.astype(object)
    check(s.shape==q.shape==(48,5) and policies.shape==(9,48),"Malformed tables")
    check(np.all((s>0)==(s[:,:1]>0)) and np.all((q>0)==(q[:,:1]>0)),"Invalid occupancy")
    constant = s.sum(axis=0).argmin()
    best = s.argmin(axis=1)
    ties = s==s.min(axis=1,keepdims=True)
    cells = np.arange(48)
    savings = q[:,constant]-q[cells,best]
    regret = q[cells,best]-q.min(axis=1)
    unavoidable = np.array([min(row[keep])-min(row) for row,keep in zip(q,ties,strict=True)],dtype=object)
    masks = [s[:,0]==0,(s[:,0]>0)&(ties.sum(axis=1)>1),ties.sum(axis=1)==1]
    check(np.all(np.sum(masks,axis=0)==1) and np.all((0<=unavoidable)&(unavoidable<=regret)),"Bad tie cost")
    breakdown = [[int(np.count_nonzero(mask & (q[:,0]>0))),
                  *[int(a[mask].sum()) for a in (savings,regret,unavoidable)]] for mask in masks]
    fit = int(sum(s[:,constant]-s[cells,best]))
    future = int(sum(savings))
    optimum = int(sum(q[:,constant]-q.min(axis=1)))
    check(sum(r[1] for r in breakdown)==future and
          future+sum(r[2] for r in breakdown)==optimum,"Incomplete regret")
    values = [int(sum(q[:,constant]-q[cells,p])) for p in policies]
    return dict(constant=int(constant),fit=fit,future=future,optimum=optimum,
                local=values[-1],foreign=values[:-1],groups=breakdown)


def records(prices,rules):
    selected,average = [],[]
    for w,(support,query) in enumerate(prices):
        width = int(support.astype(object).sum(axis=1).min(axis=1).argmin())
        policies = np.vstack((rules[:8,w,0,0],rules[0,w,0,2]))
        rows = [compare(s,q,policies) for s,q in zip(support,query,strict=True)]
        selected.append(dict(width=width+2,**rows[width]))
        average.append({k:Fraction(sum(r[k] for r in rows),32) for k in ("fit","future","optimum")})
    return selected,average


def result(rows,indices):
    return [sum(Fraction(rows[w][k]) for w in indices) for k in ("fit","future","optimum")]


def views(rows,indices):
    totals = result(rows,indices)
    local = sum(rows[w]["local"] for w in indices)
    panels = [sum(rows[w]["foreign"][i] for w in indices) for i in range(8)]
    foreign = Fraction(sum(panels),8)
    return [*totals,foreign,local,foreign-local],panels


def bpb(value,n=9):
    return float(Fraction(value)/(n*200*_UNIT))


def render(a):
    rows,average = records(a["prices"],a["rules"])
    splits = [list(range(9))]+[[k for k in range(9) if k!=w] for w in range(9)]
    all_stats = [views(rows,index) for index in splits]
    all_widths = [result(average,index) for index in splits]
    persists = all(vals[0]>0 and 2*vals[1]>=vals[0] for vals,_ in all_stats)
    transfer = all(vals[3]>0 and vals[5]>0 for vals,_ in all_stats)
    wide = all(v[0]>0 and 2*v[1]>=v[0] for v in all_widths)
    def verdict(ok):
        return "Pass" if ok else "Fail"
    def paid(index):
        return sum(Fraction(float(x)) for x in a["costs"][:,index,1,0,2].flat)+len(index)*16*(5504+Fraction(51200,65536))
    def pct(v,index):
        return float(1600*Fraction(v)/(_UNIT*paid(index)))
    out = ["# Which edge decisions persist on the next fragment?", "",
           "The [secondary check](../PERSISTENCE.md) freezes the width and constant action that minimize the "
           "first 200 bytes. At this width, fit a separate decision in each cell on the same support and carry "
           "it forward unchanged. Compare against retaining the constant on the next 200 bytes. A positive number "
           "is a saving. The original registration and decision remain unchanged.","",
           "| Criterion across all nine homes and each omission | Result |",
           "| --- | --- |",f"| Retain at least half of a positive support gain | {verdict(persists)} |",
           f"| Foreign rule beats both the constant and historical local rule | {verdict(transfer)} |",
           f"| Retain half with all widths weighted equally | {verdict(wide)} |","",
           "## Fixed-width comparison", "",
           "All rows use the same frozen constant within a home. Query optimum uses future labels. "
           "The foreign average uses eight donor panels. The local rule trains on the same volume of destination "
           "history. The charged percentages use the original query denominator even for scaling support changes.", "",
           "| Saving | Bits per byte | Charged percent | Drop one home, bits per byte | Drop one home, percent |",
           "| --- | ---: | ---: | ---: | ---: |"]
    names = ("Fit on support","Support rule on query","Query optimum","Foreign","Local","Foreign over local")
    for j,name in enumerate((*names,"All widths fit","All widths forward","All widths optimum")):
        values = [v[j] for v,_ in all_stats] if j<6 else [v[j-6] for v in all_widths]
        rates = [bpb(v,len(index)) for v,index in zip(values,splits,strict=True)]
        charged = [pct(v,index) for v,index in zip(values,splits,strict=True)]
        out.append(f"| {name} | {rates[0]:+.6f} | {charged[0]:+.6f}% | "
                   f"[{min(rates[1:]):+.6f}, {max(rates[1:]):+.6f}] | "
                   f"[{min(charged[1:]):+.6f}, {max(charged[1:]):+.6f}] |")
    out.extend(["","## Costs of resolving support ties","",
                "Query-active cells at the selected widths. Regret is excess loss over the query optimum. "
                "The last column gives the regret left even if a selector sees the query to resolve ties among "
                "support minimizers. All contributions use the same nine-home denominator in bits per byte.", "",
                "| Support cell | Active | Forward saving | Regret | Regret with ideal ties |",
                "| --- | ---: | ---: | ---: | ---: |"])
    groups = np.array([r["groups"] for r in rows],dtype=object).sum(axis=0)
    for name,row in zip((*GROUPS,"All"),[*groups,groups.sum(axis=0)],strict=True):
        out.append(f"| {name} | {row[0]} | "+" | ".join(f"{bpb(v):+.6f}" for v in row[1:])+" |")
    out.extend(["","## Each home and each omission","",
                "Rates are raw savings in bits per byte. Action is the constant selected on support. "
                "The five actions in order are marginal, winner, runner-up, nearest, and half blend.","",
                "| Home | Width | Action | Fit | Forward | Optimum | Foreign | Local | Foreign over local |",
                "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |"])
    for j,(name,row) in enumerate(zip(HOMES,rows,strict=True)):
        label = ("Marginal","Winner","Runner-up","Nearest","Half")[row["constant"]]
        out.append(f"| {name} | {row['width']} | {label} | "+" | ".join(f"{bpb(v,1):+.6f}" for v in views(rows,[j])[0])+" |")
    out.extend(["","| Omit | Fit | Forward | Optimum | Foreign | Local | Foreign over local |",
                "| --- | ---: | ---: | ---: | ---: | ---: | ---: |"])
    for name,(vals,_) in zip(HOMES,all_stats[1:],strict=True):
        out.append(f"| {name} | "+" | ".join(f"{bpb(v,8):+.6f}" for v in vals)+" |")
    out.extend(["","## Foreign training panels","",
                "| Panel | Paired seeds | Foreign over constant, bits per byte | Charged percent | Foreign over local, bits per byte |",
                "| ---: | --- | ---: | ---: | ---: |"])
    for i,v in enumerate(all_stats[0][1],1):
        out.append(f"| {i} | {i}, {i+8} | {bpb(v):+.6f} | {pct(v,splits[0]):+.6f}% | {bpb(v-all_stats[0][0][4]):+.6f} |")
    out.extend(["","The all-width sensitivity uses each width's own best support constant. Repeated seeds and widths "
                "supply no additional independent homes. The exercise operates on 288 paired width tables of 48 cells "
                "and five actions each. No new worker calls, fitting on raw streams or additional predictions.", "",
                "[Calculation](../persistence.py) · [Price archive](paths.npz) · [Primary result](RESULTS.md)", ""])
    return "\n".join(out)


if __name__=="__main__":
    from edges.verify import verify
    verify()
    with np.load(DEST/"paths.npz",allow_pickle=False) as f:
        write(DEST/"PERSISTENCE.md",render(dict(f)))
