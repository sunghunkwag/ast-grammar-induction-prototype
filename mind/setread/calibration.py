"""An answer-aware upper estimate for order-preserving probability corrections."""
import argparse
from decimal import Decimal,localcontext
from fractions import Fraction
import json
from math import nextafter,prod
from pathlib import Path
import signal
import time

import numpy as np

from compare import cpu,digest,lock
from hiring.controls import check
from hiring.run import interrupt
from innovation.report import HOMES
from judge import extended,home
from renewal.report import write
from setread import direct,screen
from setread.calibration_check import certify

DEST = screen.DEST
OUT = DEST/"calibration.json"
FILES = ("setread/CALIBRATION.md","setread/SCREEN.md","setread/calibration.py",
         "setread/calibration_check.py","tests/test_setread_calibration.py",
         "tests/test_setread_calibration_check.py","setread/direct.py","setread/screen.py",
         "judge/extended.py","judge/home.py","judge/cycle.py","metastep/screen.py",
         "interleave/mix.py","innovation/report.py","renewal/report.py","compare.py",
         "setread/results/paths.npz","setread/results/summary.json")


def optimum(y,q):
    """Merge ties first and pool inversions until block probabilities strictly increase."""
    levels,index,n = np.unique(q,return_inverse=True,return_counts=True)
    counts = np.bincount(index,weights=y).astype(int)
    blocks = []
    for top,total,yes in zip(levels.tolist(),n.tolist(),counts.tolist(),strict=True):
        while blocks and blocks[-1][2]*total>=yes*blocks[-1][1]:
            _,size,hits = blocks.pop()
            total += size
            yes += hits
        blocks.append((top,total,yes))
    check(certify(y,q,blocks),"Uncertified optimum")
    return blocks


def lower(blocks):
    """Conservative binary64 floor of empirical block entropy summed over ticks."""
    num = prod(n**n for _,n,_ in blocks)
    den = prod(u**u*(n-u)**(n-u) for _,n,u in blocks)
    check(0<den<=num and num.bit_length()<18000,"Out of range likelihood")
    if num%den==0:
        ratio = num//den
        if ratio&(ratio-1)==0:
            return float(ratio.bit_length()-1)
    with localcontext() as ctx:
        # Integer conversion is exact. Each correctly rounded logarithm has
        # absolute error below 1e-55 here. Allow >1e9 times that for all operations.
        ctx.prec = 60
        v = (Decimal(num).ln()-Decimal(den).ln())/Decimal(2).ln()-Decimal("1e-45")
        f = float(v)
        return nextafter(f,0.) if Decimal(f)>v else f


def calibrate(y,q):
    counts = []
    for path in q.T:
        blocks = optimum(y,path)
        counts.append((lower(blocks),len(blocks),len(np.unique(path))))
    return np.array(counts)


def reference(a):
    query = a["costs"][:,:,1,:,-1]
    x = np.column_stack((query[:8,:,291].T,query[0,:,[284,287]].T))
    return query,x


def savings(query,cost,omit=None):
    """Use exact fractions for fallback against the original complete paths."""
    paired = free = paid = Fraction()
    for s,w in np.ndindex(16,9):
        if w==omit:
            continue
        row = query[s,w]
        paid += Fraction(float(row[0]))+5504+Fraction(51200,65536)
        best = Fraction(float(row[:291].min()))
        paired += max(0,best-Fraction(float(cost[w,s%8])))
        free += max(0,best-Fraction(float(cost[w,:8].min())))
    return [100*paired/paid,100*free/paid]


def analyze(a,records):
    query,raw = reference(a)
    check(records.shape==(9,10,3) and np.isfinite(records).all(),"Calibration inventory")
    cost,nblocks,ncodes = records.transpose(2,0,1)
    check(np.all((0<=cost)&(cost<=1600)&(cost<=raw+1e-9)) and
          np.all((1<=nblocks)&(nblocks<=ncodes)&(ncodes<=1600)) and
          np.all(records[:,:,1:]==np.floor(records[:,:,1:])),"Calibration ranges")
    gains = [savings(query,cost,w) for w in (None,*range(9))]
    return dict(bounds=[[float(x) for x in row] for row in gains],
                below=bool(gains[0][1]<2),all_below=all(row[1]<2 for row in gains))


def files():
    return {k:digest(Path(k)) for k in FILES}


def load(pins):
    src = json.loads((DEST/"summary.json").read_text())
    check(src["evidence"]["paths.npz"]==pins["setread/results/paths.npz"] and
          all(src["files"][k]==pins[k] for k in pins if k in src["files"]),"Primary evidence mismatch")
    with np.load(DEST/"paths.npz",allow_pickle=False) as f:
        return {k:f[k] for k in ("training","hashes","costs")}


def measure(a):
    data,_ = extended.verify_inputs(screen.OFFSETS)
    result = []
    for w,buf in enumerate(data):
        y = screen.bits(buf[18225:18425])
        laws = screen.all_fits(a["training"],w)[[*range(8),135]]
        bank = np.concatenate((direct.members(y,laws),direct.baselines(y)[:,:1]),axis=1)
        q = screen.mixed(y,bank)
        tags = np.r_[a["hashes"][:8,w,1,291],a["hashes"][0,w,1,[284,287]]]
        check(np.array_equal(screen.tags(q),tags),"Changed calibration path")
        result.append(calibrate(y,q))
    return np.array(result)


def run():
    with lock():
        signal.signal(signal.SIGTERM,interrupt)
        check(not OUT.exists(),"Already measured calibration")
        start,used = time.monotonic(),cpu()
        pins = files()
        a = load(pins)
        records = measure(a)
        doc = dict(files=pins,records=records.tolist(),analysis=analyze(a,records),
                   cpu_s=cpu()-used,elapsed_s=time.monotonic()-start)
        check(files()==pins,"Changed inputs")
        tmp = OUT.with_suffix(".tmp")
        tmp.write_text(json.dumps(doc,indent=2,allow_nan=False)+"\n")
        tmp.replace(OUT)
        return doc,a


def verify():
    doc = json.loads(OUT.read_text())
    pins = files()
    a = load(pins)
    check(doc["files"]==pins and doc["analysis"]==analyze(a,np.array(doc["records"])) and
          all(0<doc[k]<np.inf for k in ("cpu_s","elapsed_s")),"Calibration audit failed")
    return doc,a


def band(x):
    homes,panels = x.mean(axis=1),x.mean(axis=0)
    omit = (homes.sum()-homes)/8
    def interval(z,t):
        rad = z.std(ddof=1)*t/np.sqrt(len(z))
        return f"[{x.mean()-rad:+.7f}, {x.mean()+rad:+.7f}]"
    return (f"{x.mean():+.7f} | {interval(homes,2.306004135204166)} | "
            f"{interval(panels,2.3646242515927844)} | [{omit.min():+.7f}, {omit.max():+.7f}]")


def render(doc,a):
    d = doc["analysis"]
    records = np.array(doc["records"])
    _,raw = reference(a)
    calibrated = records[:,:,0]
    upper = d["bounds"][0][1]
    verdict = ("Omit fixed nondecreasing calibration of these forecasts." if d["below"] else
               "The bound is inconclusive. It cannot authorize implementation.")
    out = ["# Could perfect confidence correction close the gap?","",
           f"**{verdict}** Even with free panel selection, the upper estimate is {upper:.7f}% "
           "of the original charge. The [question](../CALIBRATION.md) followed inspection of "
           "the primary results. Every corrected score here uses the answers for fitting and testing. "
           "It is deliberately optimistic.","",
           "## Whole-query bounds","",
           "The oracle can remap every distinct forecast to any probability in [0,1], provided "
           "larger codes never receive smaller probabilities and ties stay together. Costs of "
           "the original 291 baseline paths remain unchanged. Each visit receives the cheaper "
           "of the best complete baseline and the corrected Set trajectory. Free choice also "
           "takes the best corrected panel. Omissions exclude one destination from scoring.","",
           "| Omit | Paired | Free choice |","| --- | ---: | ---: |"]
    for home,(p,q) in zip(("None",*HOMES),d["bounds"],strict=True):
        out.append(f"| {home} | {p:.7f}% | {q:.7f}% |")
    out += ["","## How much ordering information remained?","",
            "Loss in bits per byte. Set and its fitted block count average eight panel means. "
            "Local and Kernel use one path per home. A block gives a common probability to "
            "one or more distinct codes.","",
            "| Domain | Set | Corrected | Blocks | Local | Corrected | Blocks | Kernel | Corrected | Blocks |",
            "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |"]
    for i,name in enumerate((*HOMES,"Mean")):
        fields = []
        for cols in (slice(0,8),slice(8,9),slice(9,10)):
            k = i if i<9 else slice(None)
            fields.extend([f"{raw[k,cols].mean()/200:.6f}",f"{calibrated[k,cols].mean()/200:.6f}",
                           f"{records[k,cols,1].mean():.2f}"])
        out.append(f"| {name} | "+" | ".join(fields)+" |")
    out += ["","Positive savings favor Set. Intervals are descriptive 95% Student intervals on "
            "the two axes of variation. These axes share observations.","",
            "| Comparison | Saving | Homes | Panels | Omission range |","| --- | ---: | ---: | ---: | ---: |"]
    for label,x in (("Raw",raw),("Both corrected",calibrated)):
        for k,name in enumerate(("Local","Kernel"),8):
            out.append(f"| {label} vs {name} | {band((x[:,k,None]-x[:,:8])/200)} |")
    out += ["","## Why this bounds the fixed trajectories","",
            "Sort by issued code, pool ties, then merge adjacent blocks with nonincreasing "
            "empirical success rates. The block rate minimizes its binary log loss. An independent "
            "[certificate](../calibration_check.py) checks every prefix using integer arithmetic. "
            "Within a block every prefix has at least the block rate. A feasible split can only "
            "assign the prefix a lower or equal probability than the suffix. The loss derivative "
            "therefore cannot favor any such split at the fitted value. Convexity makes the "
            "result globally optimal. Pure blocks already have zero loss.","",
            "For a block of n bits and u ones the likelihood denominator is nⁿ and the numerator "
            "is uᵘ (n−u)ⁿ⁻ᵘ, with empty factors set to one. Multiply exactly before taking logarithms. "
            "Use conservative lower price endpoints and exact rational arithmetic for fallback "
            "and threshold comparison. Percentages above are rounded for display.","",
            "The calculation rebuilt and checked all 90 input paths against primary digests, "
            "including 144,000 mixed codes and 2,764,800 width predictions counting two discarded "
            "baseline banks. The [receipt](calibration.json) retains only price floors and counts. "
            f"It took {doc['cpu_s']:.3f} CPU seconds and {doc['elapsed_s']:.3f} elapsed seconds. "
            "There were no new native steps or training fragments. Reusing labels favors flexible "
            "corrections. Remaining differences can depend on ties, ordering and sample size. "
            "The result leaves context-dependent corrections and changed learning dynamics open.",""]
    return "\n".join(out)


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run",action="store_true")
    doc,a = run() if parser.parse_args().run else verify()
    write(DEST/"CALIBRATION.md",render(doc,a))
    print("Free choice charged upper estimate",doc["analysis"]["bounds"][0][1])
