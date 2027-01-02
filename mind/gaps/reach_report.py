"""Summarize the registered first-appearance diagnostic from aggregate receipts."""
from math import sqrt

import numpy as np

from innovation.report import HOMES

METHODS = ("XOR", "Addition", "Union")
ANCHORS = ("Latest", "Displaced")
WINDOWS = ("Full", "1–25", "26–200")
# Two-sided 95% intervals with 1 through 8 degrees of freedom.
T = (None, 12.706204736432095, 4.302652729696142, 3.182446305284263,
     2.7764451051977987, 2.570581835636305, 2.4469118511449692,
     2.3646242515927844, 2.306004135204166)


def divide(a, b):
    return np.divide(a, b, out=np.full(np.broadcast_shapes(a.shape,b.shape), np.nan), where=b>0)


def mean(x):
    """Average nonempty strata on the first axis and keep missing results undefined."""
    return divide(np.nansum(x, axis=0), np.isfinite(x).sum(axis=0))


def summarize(rows):
    x = np.asarray(rows, dtype=np.float64)
    if x.shape != (9,8,2,2,3,6) or not np.isfinite(x).all() or (x<0).any():
        raise ValueError("Invalid reach inventory")
    for field in (0,4):
        if not np.array_equal(x[...,field], np.broadcast_to(x[...,:1,:1,field], x.shape[:-1])):
            raise ValueError("Inconsistent first-appearance denominators")
    if ((x[...,1:4] > x[...,0:1]+1e-10).any() or (x[...,5] > x[...,4]+1e-10).any()
            or (x[...,:2] != np.floor(x[...,:2])).any()):
        raise ValueError("Invalid first-appearance totals")
    windows = {}
    for name,z in zip(WINDOWS,(x.sum(axis=2), x[:,:,0], x[:,:,1]),strict=True):
        n,h,neutral,uniform,bits,covered = np.moveaxis(z,-1,0)
        # Form all rates and paired contrasts before reducing across panels.
        excess = divide(h-neutral,n)
        rates = np.stack([divide(h,n), divide(neutral,n), divide(uniform,n),
                          excess, divide(covered,bits)],axis=-1)
        paired = np.stack([excess[:,:,0], excess[:,:,1], excess[:,:,0]-excess[:,:,1]],axis=-1)
        valid = np.stack([(n[:,:,0,0]>0).sum(axis=1), (bits[:,:,0,0]>0).sum(axis=1)],axis=1)
        home = mean(paired.swapaxes(0,1))
        windows[name] = dict(counts=z.sum(axis=1), valid=valid,
                             rates=mean(rates.swapaxes(0,1)), contrasts=home,
                             omit=np.stack([mean(np.delete(home,i,axis=0)) for i in range(9)]))
    return windows


def positional(windows):
    """The first and third columns are latest excess and its advantage over displacement."""
    return all((v[...,2,[0,2]]>0).all() for name in ("Full","26–200")
               for v in (mean(windows[name]["contrasts"]), windows[name]["omit"]))


def pct(v, signed=False):
    if not np.isfinite(v):
        return "—"
    return f"{100*v:+.5f}" if signed else f"{100*v:.5f}"


def interval(values):
    values = values[np.isfinite(values)]
    n = len(values)
    if n < 2:
        return "—"
    center = values.mean()
    radius = T[n-1]*values.std(ddof=1)/sqrt(n)
    return f"[{pct(center-radius,True)}, {pct(center+radius,True)}]"


def row(*cells):
    return "| "+" | ".join(map(str,cells))+" |"


def render(doc):
    windows = summarize(doc["rows"])
    widths = np.asarray(doc["widths"])
    if (widths.shape != (9,8) or (widths<2).any() or (widths>17).any()
            or (widths!=np.floor(widths)).any()
            or doc["unique_widths"]!=sum(len(set(r)) for r in widths)):
        raise ValueError("Invalid support width inventory")
    result = "met" if positional(windows) else "missed"
    lines = ["# Can earlier changes propose a value on its first appearance?", "",
             f"The union **{result} the positional structure criterion**. The rule requires positive "
             "excess coverage with the latest anchor and a positive advantage over the displaced "
             "anchor for the full query and after byte 25, overall and after dropping each home. "
             "An undefined comparison fails the requirement. The early window is descriptive.", "",
             "The [protocol](../REACH.md) uses at most 128 earlier transitions. Apply each change by "
             "XOR or modular addition to the latest word or its predecessor. Remove known words and "
             "duplicates before disclosure. Score only first appearances of complete words, assigning "
             "them to query bytes by their last bit. Full combines both windows before division.", "",
             "## Excess coverage in percentage points", "",
             "Excess is hit rate minus the Neutral probability assigned to the proposed set among unseen "
             "words. Advantage subtracts displaced excess from latest excess. For every rate, average "
             "the available panels within each home, then give each contributing home equal weight. "
             "Brackets show descriptive 95% Student intervals across home means. The same queries "
             "recur across panels. These intervals do not measure generalization to new domains.", "",
             row("Bytes","Set","Homes","Latest","95%","Displaced","95%","Advantage","95%"),
             "| --- | --- |"+" ---: |"*7]
    for name,d in windows.items():
        for k,method in enumerate(METHODS):
            v = d["contrasts"][:,k]
            cells = [item for a in v.T for item in (pct(mean(a),True),interval(a))]
            lines.append(row(name,method,np.isfinite(v[:,0]).sum(),*cells))

    lines += ["", "## Coverage and concentration of identity loss", "",
              "Rates use equal home and panel weights. Excess is in percentage points. Uniform uses a "
              "random subset of unseen words of the same size. Loss share is the fraction of actual "
              "Neutral identity bits at reachable first appearances. It gives no credit for predicting "
              "novelty or choosing among candidates. Pooled counts and bits sum all 72 panel visits, "
              "including repeated widths. The pooled loss share weights each bit equally.", "",
              row("Bytes","Set","Anchor","Hit %","Neutral %","Uniform %","Excess (pp)","Loss share %",
                  "Firsts","Hits","Neutral expected","Uniform expected","Identity bits","Bits at hits","Pooled share %"),
              "| --- | --- | --- |"+" ---: |"*12]
    for name,d in windows.items():
        totals = d["counts"].sum(axis=0)
        for k,method in enumerate(METHODS):
            for a,anchor in enumerate(ANCHORS):
                n,h,q,u,b,c = totals[a,k]
                figures = [pct(v,i==3) for i,v in enumerate(mean(d["rates"][:,a,k]))]
                lines.append(row(name,method,anchor,*figures,f"{n:,.0f}",f"{h:,.0f}",f"{q:,.4f}",f"{u:,.4f}",
                                 f"{b:,.4f}",f"{c:,.4f}",pct(c/b) if b else "—"))

    lines += ["","## Single-home exclusions in percentage points","",
              "Each row drops one home from scoring. The three entries for each set are latest excess, "
              "displaced excess and advantage, in that order.","",
              row("Bytes","Omit",*(m+" "+k for m in METHODS for k in ("latest","displaced","advantage"))),
              "| --- | --- |"+" ---: |"*9]
    for name,d in windows.items():
        for home,values in zip(HOMES,d["omit"],strict=True):
            lines.append(row(name,home,*(pct(v,True) for v in values.flat)))

    lines += ["","## First appearances by home","",
              "Empty panels are excluded separately for coverage and identity shares. A home with no "
              "eligible panel is excluded from that mean. Dashes indicate an undefined estimate. "
              "Each count of empty panels is out of eight. Widths follow the historical panel order.","",
              row("Home","Widths","Bytes","Firsts","Empty for coverage","Empty for loss"),
              "| --- | --- | --- | ---: | ---: | ---: |"]
    for i,home in enumerate(HOMES):
        for name,d in windows.items():
            width = ", ".join(map(str,widths[i].astype(int))) if name=="Full" else ""
            lines.append(row(home,width,name,f"{d['counts'][i,0,0,0]:,.0f}",*(8-d["valid"][i])))
    lines += ["","The counts of hits sum across panels. Rates average over nonempty panels.","",
              row("Home","Bytes","Set","Anchor","Hits","Hit %","Neutral %","Uniform %","Excess (pp)","Loss share %"),
              "| --- | --- | --- | --- |"+" ---: |"*6]
    for i,home in enumerate(HOMES):
        for name,d in windows.items():
            for k,method in enumerate(METHODS):
                for a,anchor in enumerate(ANCHORS):
                    values = d["rates"][i,a,k]
                    lines.append(row(home,name,method,anchor,f"{d['counts'][i,a,k,1]:,.0f}",
                                     *(pct(v,j==3) for j,v in enumerate(values))))
    lines += ["","## Scope and cost","",
              f"Replayed {doc['unique_widths']} distinct home and width pairs using widths chosen on "
              f"preceding support. The calculation used {doc['cpu_s']:.3f} CPU seconds and "
              f"{doc['elapsed_s']:.3f} elapsed seconds. This exploratory diagnostic authorizes no "
              "learner. It measures candidate coverage without a forecast or a charged saving.","",
              "[Receipt](reach.json) · [Computation](../reach.py) · [Report](../reach_report.py)",""]
    return "\n".join(lines)
