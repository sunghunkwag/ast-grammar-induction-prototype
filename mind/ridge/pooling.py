"""Cross historical source and position pooling on an existing aggregate price grid."""
import argparse
import json
from pathlib import Path
import signal
import time

import numpy as np

from compare import cpu,digest,lock
from hiring.controls import check
from hiring.run import interrupt
from innovation.report import HOMES
from judge import ridge
from ridge import capacity,diagnostic,verify

DEST = Path("ridge/results")
RECEIPT,REPORT = DEST/"pooling.json",DEST/"POOLING.md"
FILES = (*diagnostic.FILES,"ridge/POOLING.md","ridge/pooling.py","tests/test_ridge_pooling.py",
         "ridge/results/diagnostic.npz","ridge/results/diagnostic.json")
WIDTHS = np.arange(2,18)
STARTS = np.cumsum(WIDTHS)-WIDTHS
MODES = ("All widths","Support width")
SIZES = (25,75,100,200)
WINDOWS = ("1–25","26–100","101–200","Overall")
EFFECTS = ("Foreign pooling","Local pooling","Foreign with pooling",
           "Foreign without pooling","Interaction")


def fit(training,w):
    """Recover (domain source, position pooling) fits from historical prices alone."""
    foreign = np.delete(training,w,axis=0).sum(axis=0)
    local = training[w].sum(axis=0)
    one = np.broadcast_to(local,foreign.shape)
    sets = np.stack([foreign,one])
    fees = sets+(np.arange(17)!=0)*(1<<20)
    separate = fees.argmin(axis=3)
    pooled = np.repeat(np.add.reduceat(fees,STARTS,axis=2).argmin(axis=3),WIDTHS,axis=2)
    # The local shared rule is the one missing cell. Independently sum across
    # positions within each segment, then across the destination's segments.
    grouped = np.add.reduceat(training[w],STARTS,axis=1).sum(axis=0)
    grouped[:,1:] += WIDTHS[:,None]*(1<<20)
    check(np.array_equal(np.repeat(grouped.argmin(axis=1),WIDTHS),pooled[1,0]) and
          np.array_equal(ridge.normalize(local,omit="position"),pooled[1,0]),
          "Local pooled fit mismatch")
    return np.stack((separate[0],pooled[0],separate[1],pooled[1]),axis=1).astype(np.uint8)


def prices(a,x):
    out = []
    for w in range(9):
        actions = fit(a["training"],w)
        fitted = verify.refits(a,w)
        check(np.array_equal(actions[:,0],fitted[:8]) and np.array_equal(actions[:,1],fitted[140:148])
              and (actions[:,2]==fitted[135]).all(),"Archived rule drift")
        grid = x["grid"][w].transpose(0,2,1)
        fees = grid[np.arange(152),actions]
        by_width = np.add.reduceat(fees,STARTS,axis=2)
        selected = by_width[np.arange(8),:,x["widths"][w]-2,:]
        check(np.allclose(selected[:,:3].sum(axis=-1)/capacity.S,
                          x["width_price"][w][:,[4,10,2]],rtol=0,atol=1e-7),
              "Mismatched width prices")
        out.append(np.stack((by_width.sum(axis=2),selected)))
    return np.stack(out,axis=1)


def effects(units):
    check(units.shape==(2,9,8,4,3) and units.dtype==np.int64 and (units>0).all() and
          (units<=np.array([16,1])[:,None,None,None,None]*np.array(SIZES[:3])*8*7*capacity.S).all(),
          "Invalid aggregate costs")
    full = np.concatenate((units,units.sum(axis=-1,keepdims=True)),axis=-1)
    f,g,l,p = full.transpose(3,0,1,2,4)
    interaction = (f-g)-(l-p)
    check(np.array_equal(interaction,(p-g)-(l-f)),"Interaction identity")
    return np.stack((f-g,l-p,p-g,l-f,interaction),axis=-1)


def criterion(diff):
    focus = diff[:,:,:,2:,[2,4]].astype(object)
    by_home = focus.sum(axis=2)
    total = by_home.sum(axis=1,keepdims=True)
    return bool((total>0).all() and (total-by_home>0).all())


def statistics(v):
    homes,panels = v.mean(axis=1),v.mean(axis=0)
    def interval(means,t):
        center = means.mean()
        gap = t*means.std(ddof=1)/np.sqrt(len(means))
        return f"[{center-gap:+.6f}, {center+gap:+.6f}]"
    return [f"{v.mean():+.6f}",interval(homes,2.306004135204166),interval(panels,2.3646242515927844)]


def row(*values):
    return "| "+" | ".join(map(str,values))+" |"


def render(d):
    diff = effects(np.asarray(d["units"],dtype=np.int64))
    ok = criterion(diff)
    check(d["passed"] is ok,"Criterion drift")
    changes = diff.astype(float)/capacity.S/np.array([16,1])[:,None,None,None,None]/np.array(SIZES)[:,None]
    verdict = "met" if ok else "missed"
    out = ["# Does pooling depend on where the evidence came from?", "",
           f"The comparison **{verdict} the post hoc criterion** for a special role of foreign history. "
           "The [analysis plan](../POOLING.md) followed the primary results. These are the same "
           "nine queries. No new private forecasts were generated.","",
           "Use one 128-byte segment from each of eight donors or eight from the destination. "
           "Compare fitting a precision setting at each position with pooling the same evidence over "
           "positions in a width. The fourth cell, pooling local history, uses the same total penalty "
           "as pooling donor history. The first three settings and their prices reproduce the "
           "[earlier replay](EVENTS.md) at the support-selected widths.","",
           "All values are bits saved per byte, including incomplete words. A positive pooling result "
           "means that fitting fewer settings helped. A positive foreign result means donor history "
           "beat local history. Interaction subtracts the local pooling benefit from the foreign "
           "pooling benefit. The criterion requires positive interaction and positive foreign benefit "
           "with pooling over both the full query and the last 100 bytes, including all omissions, "
           "under both width conventions.","",
           "Each width is scored separately. Average equally over all widths, then repeat at the "
           "single width chosen by Ridge on support. That choice may favor the separate foreign rule. "
           "Descriptive paired 95% Student intervals average over either nine homes or eight donor "
           "panels. Panels share queries and donors overlap across folds. No adjustment for searches.",""]
    for label,m in zip(MODES,changes,strict=True):
        out += [f"## {label}","",row("Bytes","Saving","Mean","Home 95%","Panel 95%","Drop one home"),
                "| --- | --- |"+" ---: |"*4]
        for j,window in enumerate(WINDOWS):
            for k,name in enumerate(EFFECTS):
                v = m[:,:,j,k]
                omit = (v.sum()-v.sum(axis=1))/64
                out.append(row(window,name,*statistics(v),f"[{omit.min():+.6f}, {omit.max():+.6f}]"))
        out += [""]
    for label,m in zip(MODES,changes,strict=True):
        out += [f"## {label} by home and panel","",
                "The final entry in each row drops the named home from the overall mean for this effect.",""]
        for j,window in enumerate(WINDOWS):
            out += [f"### Bytes {window}" if j<3 else "### Overall","",
                    row("Effect","Home",*range(1,9),"Omit"),"| --- | --- |"+" ---: |"*9]
            for k,name in enumerate(EFFECTS):
                v = m[:,:,j,k]
                for h,home in enumerate(HOMES):
                    out.append(row(name,home,*(f"{n:+.6f}" for n in v[h]),
                                   f"{np.delete(v,h,axis=0).mean():+.6f}"))
            out += [""]
    out += ["## Accounting","",
            "The grid lookup used 72 home and panel pairs × 4 cells × 152 positions × 3 windows. "
            "All original fitting and scoring costs remain in the [study accounting](../REPRODUCE.md). "
            f"The extra calculation used {d['cpu_s']:.3f} CPU seconds and {d['elapsed_s']:.3f} elapsed "
            "seconds including the public diagnostic audit. Separate report rendering and repeat checks "
            "are outside this timing.","","[Aggregate prices](pooling.json) · [Calculation](../pooling.py)",""]
    return "\n".join(out)


def calculate():
    t,used = time.monotonic(),cpu()
    files = {p:digest(Path(p)) for p in FILES}
    _,a,x = diagnostic.audit()
    units = prices(a,x)
    passed = criterion(effects(units))
    check(files=={p:digest(Path(p)) for p in FILES},"Input drift")
    return dict(units=units.tolist(),passed=passed,files=files,cpu_s=cpu()-used,elapsed_s=time.monotonic()-t)


def run():
    with lock():
        signal.signal(signal.SIGTERM,interrupt)
        check(not RECEIPT.exists() and not REPORT.exists(),"Pooling result exists")
        d = calculate()
        text = render(d)
        tmp = RECEIPT.with_suffix(".tmp")
        tmp.write_text(json.dumps(d,indent=2,allow_nan=False)+"\n")
        tmp.replace(RECEIPT)
        write_report(text)
        return d


def write_report(text):
    tmp = REPORT.with_suffix(".tmp")
    tmp.write_text(text)
    tmp.replace(REPORT)


def audit():
    d = json.loads(RECEIPT.read_text())
    fresh = calculate()
    check(all(d[k]==fresh[k] for k in ("units","passed","files")) and
          all(0<d[k]<float("inf") for k in ("cpu_s","elapsed_s")),"Changed receipt")
    text = render(d)
    if not REPORT.exists():
        write_report(text)
    check(REPORT.read_text()==text,"Pooling report drift")
    return d


if __name__=="__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--run",action="store_true")
    doc = run() if cli.parse_args().run else audit()
    print("Foreign interaction and benefit",doc["passed"])
