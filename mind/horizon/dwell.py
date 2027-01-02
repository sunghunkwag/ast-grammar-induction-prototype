"""Post hoc bounds for changing historical projection at arbitrary stopping times."""
import argparse
from fractions import Fraction as F
import json
from pathlib import Path
import signal
import time

import numpy as np

from compare import cpu,digest,lock
from hiring.controls import check
from hiring.run import interrupt
from horizon import boundaries,capacity,screen,verify
from judge import extended,home
from judge.cycle import LOSS
from renewal.report import write

OUT = screen.DEST/"dwell.json"
FILES = ("horizon/DWELL.md","horizon/dwell.py","horizon/boundaries.py",
         "horizon/screen.py","horizon/capacity.py","horizon/verify.py",
         "horizon/results/summary.json","horizon/results/paths.npz",
         "tests/test_horizon_boundaries.py","tests/test_horizon_dwell.py",
         "judge/horizon.py","judge/cycle.py","judge/extended.py","metastep/screen.py",
         "compare.py","influence/screen.py","renewal/report.py")
SPACING = (*range(1,17),32,64,128,256,512,1024,1600)
UNIT = 1<<40
EPS = F(1,10**6)


def ends(price,d):
    """Internal runs must mature before a switch. Edges may be arbitrarily short."""
    n,k = price.shape
    check(price.dtype==np.int64 and 1<=d<=n<=1600 and 1<=k<=135
          and price.min()>=0 and price.max()<=7*UNIT,"Invalid dwell problem")
    best = np.zeros(n+1,np.int64)
    eligible = np.zeros(k,np.int64)
    final = np.zeros(k,np.int64)
    block = np.zeros(k,np.int64)
    for t,row in enumerate(price,1):
        # Start the terminal run anywhere after an eligible prefix, or extend it.
        final = np.minimum(final,best[t-1])+row
        eligible += row
        block += row
        if t>d:
            block -= price[t-d-1]
            # Extend an already eligible span, or complete exactly d steps.
            # A repeated label at the join merges to a valid longer span.
            np.minimum(eligible,best[t-d]+block,out=eligible)
        best[t] = eligible.min()
    return int(final.min())


def frontier(price):
    row = []
    for d in SPACING:
        x = ends(price,d)
        check(x==boundaries.solve(price,d),"Boundary disagreement")
        row.append(x)
    fixed = int(price.reshape(100,16,135).sum(axis=1).min(axis=1).sum())
    single = int(price.sum(axis=0).min())
    check(row[0]==price.min(axis=1).sum() and row[15]<=fixed and row[-1]<=single
          and np.all(np.diff(row)>=0),"Inconsistent frontier")
    return [*row,fixed,single]


def measure(y,maps,tags,bounds):
    q = screen.issue(y,screen.engine.members(y,maps[:135]),False)
    verify.same(screen.tags(q),tags[:135],"forecast digest")
    verify.same(capacity.measure(y,q),bounds,"reference envelopes")
    prices = LOSS[np.where(y[:,None],q,65536-q)]*UNIT
    return dict(price=np.stack([frontier(fn(prices).astype(np.int64)) for fn in (np.floor,np.ceil)]))


def scores(price,a):
    check(price.shape==(9,2,len(SPACING)+2) and price.dtype==np.int64 and
          (price>0).all() and (price<=11200*UNIT).all(),"Invalid price bounds")
    delta = price[:,1]-price[:,0]
    check((delta>=0).all() and (delta<=1600).all() and
          (np.diff(price[:,:,:-2],axis=2)>=0).all() and
          (price[:,:,15]<=price[:,:,-2]).all() and (price[:,:,-2]<=price[:,:,-1]).all() and
          (price[:,:,-3]<=price[:,:,-1]).all(),"Inconsistent price intervals")
    check(np.all(np.abs(price[:,0,[-1,-2,0]]/UNIT-1e-6-a["bounds"][:,:3])<2e-9),
          "Different envelope")
    q = a["costs"][:,:,1,:325,2]
    pool = [sum(map(F,col))+16*(5504+F(51200,65536)) for col in q[:,:,0].T]
    prior = [list(map(F,col)) for col in q.min(axis=2).T]
    def summarize(bounds,margin):
        gain = np.array([[sum(max(0,b-F(int(c),UNIT)-margin) for b in p) for c in row]
                         for p,row in zip(prior,bounds,strict=True)],dtype=object)
        rates,passed = [],[]
        for omit in (-1,*range(9)):
            keep = [w for w in range(9) if w!=omit]
            paid = sum(pool[w] for w in keep)
            gains = gain[keep].sum(axis=0)
            rates.append([float(100*F(v)/paid) for v in gains])
            passed.append([bool(50*v>=paid) for v in gains])
        return dict(rates=rates,passed=passed)
    lo = summarize(price[:,1],EPS)
    hi = summarize(price[:,0],-EPS)
    check((np.array(lo["rates"])<=np.array(hi["rates"])).all(),"Inverted savings")
    return dict(lower=lo,upper=hi)


def files():
    return {p:digest(Path(p)) for p in FILES}


def run():
    with lock():
        signal.signal(signal.SIGTERM,interrupt)
        check(not OUT.exists(),"Completed dwell receipt")
        start,used = time.monotonic(),cpu()
        pins = files()
        _,a = verify.audit()
        data,_ = extended.verify_inputs(screen.OFFSETS)
        cells = []
        for w,buf in enumerate(data):
            y = np.unpackbits(np.frombuffer(buf[18225:18425],dtype=np.uint8),bitorder="big")
            maps,_ = screen.fits(a["training"],w)
            key = [home.version(pins),w,screen.sha(y,"u1"),screen.sha(maps,"<i8")]
            cells.append(screen.checkpoint(screen.ROOT/f"dwell-{w}.npz",key,
                         lambda:measure(y,maps,a["tags"][w],a["bounds"][w])))
            print("Verified timing bounds",w+1,flush=True)
        p = home.stack(cells)["price"]
        doc = dict(files=pins,price=p.tolist(),analysis=scores(p,a),cpu_s=cpu()-used,
                   elapsed_s=time.monotonic()-start)
        check(files()==pins,"Changed timing inputs")
        tmp = OUT.with_suffix(".tmp")
        tmp.write_text(json.dumps(doc,separators=(",",":"),allow_nan=False)+"\n")
        tmp.replace(OUT)
        return doc


def audit():
    d = json.loads(OUT.read_text())
    _,a = verify.audit()
    check(d["files"]==files() and d["analysis"]==scores(np.array(d["price"]),a) and
          all(0<d[k]<np.inf for k in ("cpu_s","elapsed_s")),"Edited timing receipt")
    return d


def render(d):
    lo,hi = [d["analysis"][s] for s in ("lower","upper")]
    lower,upper = [np.array(z["rates"]) for z in (lo,hi)]
    def edge(test,i):
        return max([v for v,ok in zip(SPACING,test["passed"][i][:len(SPACING)],strict=True)
                    if ok],default=0)
    def label(i):
        return ("reaches" if lo["passed"][0][i] else
                "below" if not hi["passed"][0][i] else "uncertain")
    text = ["# How much does free switch timing buy?","",
            "This [post hoc calculation](../DWELL.md) gives the judge all answers and allows "
            "switches between any of the 135 original foreign forecasts. Each expert keeps its "
            "own history. The first and last spans may be short. Only the spacing between "
            "switches is constrained. Even 1,600 permits a single change.","",
            f"With switches at least eight ticks apart the upper bound is **{upper[0,7]:.7f}%** "
            f"of the original charge. With spacing 16 it is **{upper[0,15]:.7f}%**, compared "
            f"with {upper[0,-2]:.7f}% when the boundaries are also fixed. The largest tested "
            f"spacing reaching 2% lies between {edge(lo,0)} and {edge(hi,0)} ticks. "
            "No routing cost is charged. This is an upper limit for choosing one of these "
            "issued codes at a time. New codes, mixtures and changes to memory are outside "
            "the comparison. Timing chosen with answers is unavailable to a learner.","",
            "## Charged savings with free whole-query fallback","",
            "Both limits enclose the optimum with answer access. Omission ranges show "
            "the upper limits with one destination removed from scoring. The nine queries "
            "repeat across all 16 seeds. The last two rows reproduce [fixed envelopes](CAPACITY.md).","",
            "| Minimum spacing | Lower % | Upper % | Omit one home % | 2% with answers |",
            "|---|---:|---:|---:|---|"]
    for i,name in enumerate((*SPACING,"Fixed 16","Never switch")):
        x = upper[1:,i]
        text.append(f"| {name} | {lower[0,i]:.9f} | {upper[0,i]:.9f} | "
                    f"[{x.min():.7f}, {x.max():.7f}] | {label(i)} |")
    text.extend(["","## Sensitivity to destination","",
                 "Largest tested spacing in ticks at which the oracle can still recover 2%. "
                 "A zero means none. The [receipt](dwell.json) includes the full curves.","",
                 "| Omitted home | Lower | Upper |","|---|---:|---:|"])
    for i,n in enumerate(("None",*capacity.HOMES)):
        text.append(f"| {n} | {edge(lo,i)} | {edge(hi,i)} |")
    text.extend(["","## Verification","",
                 "The first calculation tracks the least price of each possible ending "
                 "trajectory eligible for a switch. The second considers every allowed start "
                 "using the running minimum of prefix differences. The terminal span is unrestricted. "
                 "Adjacent uses of one trajectory can always be merged. Both calculations agreed "
                 "on all 414 integer optima across 23 spacings, nine queries and both directions "
                 "of rounding. The bounds use units of 2⁻⁴⁰ bit with an additional millionth "
                 "of a bit per query in each direction. Exact fractions decide the comparisons.","",
                 "The replay checked 1,944,000 forecasts against the original digests and "
                 f"recomputed the four envelopes. This took {d['cpu_s']:.3f} CPU seconds over "
                 f"{d['elapsed_s']:.3f} elapsed seconds including both calculations. Public replay "
                 "checks the archived prices against the original controls and recomputes every "
                 "charged interval. Repeating the optimization needs private data.",""])
    return "\n".join(text)


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run",action="store_true")
    receipt = run() if parser.parse_args().run else audit()
    write(screen.DEST/"DWELL.md",render(receipt))
    print("Upper limits",receipt["analysis"]["upper"]["rates"][0])
