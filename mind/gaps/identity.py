"""Upper limits for discrimination within an exact count at Neutral.

Only the external calculation observes the realized class. The census runs
on the same unweighted private distribution for all three relaxations.
"""
import numpy as np

from hiring.controls import check
from innovation.report import HOMES
from spectrum.capacity import S, low, shifted, finish
from spectrum.replay import _bits, _Reader
from gaps.analysis import caps

LABELS = ("Multiple", "Singleton", "Unseen")


def measure(y,width):
    check(2 <= width <= 17, "Wrong width")
    reader = _Reader(width)
    strata = np.zeros((3,4),dtype=np.int64)
    exact = np.zeros((800,2),dtype=np.int64)
    price = [[0,0] for _ in LABELS]
    for bit in _bits(y):
        mass = reader.choices()[bit]
        r = reader.disclose(bit,mass)
        if r < 0:
            continue
        total = sum(reader.total)
        cls = reader.total[reader.ids.index(r)]
        word = sum(mass)
        check(0 < word <= cls <= total, "Invalid conditional mass")
        j = 2-min(2,r)
        # Every word has positive mass, so a strict inequality means
        # at least one alternative with the same previous count.
        exact[r] += [1,int(word < cls)]
        strata[j] += [1,int(word < cls),low(total,cls),low(cls,word)]
        for i,row in enumerate(price):
            realized = cls if i == j else word
            row[0] += low(total,realized)
            row[1] += shifted(total,realized)
    # The final partial group's probability is relaxed to one.
    return strata,np.array([finish(v) for v in price],dtype=np.int64),exact


def census(y):
    rows = [measure(y,w) for w in range(2,18)]
    return dict(zip(("strata","ident","exact"),map(np.stack,zip(*rows,strict=True)),strict=True))


def validate(x):
    s = x["strata"]
    check(np.array_equal(s[...,0].sum(axis=2),np.broadcast_to(1600//np.arange(2,18),(9,16)))
          and (s[...,1] <= s[...,0]).all() and np.all((s[...,3]>0)==(s[...,1]>0)),
          "Invalid identity census")
    exact = x["exact"]
    grouped = np.stack((exact[:,:,2:].sum(axis=2),exact[:,:,1],exact[:,:,0]),axis=2)
    check(np.array_equal(grouped,s[...,:2]) and (exact[...,1]<=exact[...,0]).all(),
          "Exact count census drift")
    # Low() loses < 6 units per term. finish() floors ideal totals to microbits.
    ideal = (s[...,2:].sum(axis=(2,3))[...,None]-s[...,3])//(S//10**6)
    check((np.abs(ideal-x["ident"][...,0])<=1).all() and
          (x["ident"][...,0]>=x["ident"][...,1]).all(),"Invalid identity floor")
    selected = s[np.arange(9)[:,None],x["widths"]-2]
    actual = selected.sum(axis=2)[...,2:]/S
    neutral = x["prices"][:,:,:,3,:2].sum(axis=2)
    check(np.allclose(actual,neutral,atol=1e-8,rtol=0),"Neutral factor price drift")
    counts = x["counts"].sum(axis=2)
    n,k,e,t = counts.transpose(2,0,1)
    check(np.array_equal(selected[...,0],np.stack([e,k-e,n-k],axis=-1)) and
          np.array_equal(selected[:,:,0,1],t),"Coverage drift")


def report(a,x):
    limits,omits = caps(a,{"bounds":x["ident"]})
    status = "below" if limits[0,1]<2 else "at or above"
    lines = ["# How much of the prediction problem is choosing among repeat values?", "",
             f"Even perfect choice among equally frequent values with two or more previous occurrences "
             f"has a conservative wire ceiling of **{limits[0,1]:.6f}%**, {status} the 2% gate.","",
             "Hold the Neutral probability of each exact previous count fixed. Within one class of "
             "counts at a time, give its entire probability to the true value. Multiple means a "
             "previous count of at least two, Singleton exactly one and Unseen zero. Elsewhere leave "
             "the distribution untouched. This [explanatory bound](../IDENTITY.md) cannot approve a "
             "learner. Gaps itself also changes count probabilities.","",
             "Each percentage is a ceiling with free Base fallback. Grant free choice of width per "
             "query except in rows fixing the width. Remove destinations from scoring alone. "
             "For an incomplete final word allow probability one. Wire limits include the "
             "[rounding allowance](../../copula/results/WIRE.md) conditional on the one-unit tolerances.","",
             "| Scope | Multiple ideal | Multiple wire | Singleton ideal | Singleton wire | Unseen ideal | Unseen wire |",
             "| --- |"+" ---: |"*6]
    def row(label,z):
        lines.append(f"| {label} | "+" | ".join(f"{v:.6f}%" for v in z.flat)+" |")
    row("All",limits)
    for name,z in zip(HOMES,omits,strict=True):
        row("Omit "+name,z)
    for k in range(16):
        row(f"Width {k+2}",caps(a,{"bounds":x["ident"][:,k:k+1]})[0])
    selected = x["strata"][np.arange(9)[:,None],x["widths"]-2]
    lines += ["","## Neutral at support-selected widths","",
              "The sums below reuse each query once for every historical panel. Count is the ideal "
              "cost of the realized count. Identity is the remaining cost of the true word given "
              "that count. Both are in bits. A tie means at least two candidates shared that count. "
              "Wide alphabets can make revealing an unseen identity equivalent to supplying almost "
              "the entire answer. None of the limits quantifies learnability.","",
              "| Home | Class | Complete | Ties | Count | Identity |",
              "| --- | --- | ---: | ---: | ---: | ---: |"]
    for name,block in zip(["All",*HOMES],[selected.sum(axis=(0,1)),*selected.sum(axis=1)],strict=True):
        for label,(n,t,c,i) in zip(LABELS,block,strict=True):
            lines.append(f"| {name} | {label} | {n:,} | {t:,} | {c/S:.4f} | {i/S:.4f} |")
    exact = x["exact"][np.arange(9)[:,None],x["widths"]-2].sum(axis=(0,1))
    lines += ["","## Realized values with an equal-count competitor","",
              "Pooled across the same 72 choices. Show every observed prior count.","",
              "| Previous count | Complete | Ties |","| ---: | ---: | ---: |"]
    for r,(n,t) in enumerate(exact):
        if n:
            lines.append(f"| {r} | {n:,} | {t:,} |")
    lines += ["","Exact count replay matched [Neutral and coverage](FACTORS.md) at all "
              "72 selected widths. [All widths](diagnostic.npz) · [Joint cost](diagnostic.json) "
              "· [Computation](../identity.py)",""]
    return "\n".join(lines)
