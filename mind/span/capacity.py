"""Ideal group likelihood envelope for any fixed quartile transition matrix."""
from fractions import Fraction
import json
from math import fsum, log2, prod
from pathlib import Path
import signal
import time

import numpy as np

from carry.prior import ceil_bits
from compare import cpu,digest,lock
from hiring.controls import check
from hiring.run import interrupt
from innovation.report import HOMES
from innovation.screen import sha
from interleave import mix
from judge import span
from predictive.screen import streams
from renewal.report import write
from span import density, group, screen, verify

OUTPUT = screen.DEST/"capacity.json"
D = 1<<24
SCALE = 1<<40
FILES = ("span/CAPACITY.md","span/capacity.py","span/group.py","tests/test_span_group.py",
         "tests/test_span_capacity.py","span/verify.py","span/SCREEN.md","span/screen.py",
         "span/results/summary.json","span/results/paths.npz","span/density.py","judge/span.py",
         "interleave/mix.py","carry/prior.py","predictive/screen.py","judge/home.py",
         "judge/referee.py","judge/cycle.py","worlds/manifest.tsv")


def candidate(coeff):
    """Only the proposal uses floating-point optimization. The proof can use any fit."""
    a = np.asarray(coeff,dtype=np.float64).reshape(-1,16)
    check(len(a)>0 and np.all((a>=0)&np.isfinite(a)) and np.all(a.sum(axis=1)>0),"Bad likelihood")
    a /= a.sum(axis=1,keepdims=True)
    m = np.full((4,4),.25)
    for _ in range(256):
        prob = a@m.ravel()
        grad = (a.T@(1/prob)).reshape(4,4)
        update = m*grad
        normal = update.sum(axis=1,keepdims=True)
        np.divide(update,normal,out=m,where=normal>0)
    check(np.isfinite(m).all() and (m>=0).all(),"Optimization failed")
    scaled = m*(D-4)
    weights = np.floor(scaled).astype(int)+1
    order = np.argsort(-(scaled-np.floor(scaled)),axis=1,kind="stable")
    for i,b in enumerate(D-weights.sum(axis=1)):
        check(0<=b<=4,"Unstable normalization")
        weights[i,order[i,:b]] += 1
    return weights.tolist()


def bound(coeff,matrix):
    """Exact candidate and AM-GM upper ratios relative to uniform, no emissions rounded."""
    check(len(matrix)==4 and all(len(r)==4 and sum(r)==D and
          all(type(v) is int and v>0 for v in r) for r in matrix),"Not a positive stochastic matrix")
    n = len(coeff)
    flat = sum(matrix,[])
    gradient = [0]*16
    num = den = 1
    check(n>0,"Empty observations")
    for a in coeff:
        check(len(a)==16 and all(type(v) is int and v>=0 for v in a) and sum(a)>0,"Bad coefficients")
        q = sum(x*y for x,y in zip(flat,a,strict=True))
        num *= 4*q
        den *= D*sum(a)
        for i,x in enumerate(a):
            gradient[i] += (SCALE*D*x+q-1)//q
    upper = sum(max(gradient[i:i+4]) for i in range(0,16,4))
    check(upper>=n*SCALE,"Invalid tangent bound")
    high = num*upper**n
    low = den*(n*SCALE)**n
    check(high>=low,"Uniform exceeds the certificate")
    return max(num,den),den,high,low


def measure(rows):
    # The first group is uniform even in hindsight. Constants common to the
    # numerator and denominator of the remaining group ratios cancel exactly.
    coeff = [[int(x)*int(y) for x in prev for y in emission] for prev,emission,_ in rows[1:]]
    static = Fraction(prod(int(sum(e)) for _,e,_ in rows),prod(4*int(d) for _,_,d in rows))
    fit = candidate(coeff)
    num,den,upper,lower = bound(coeff,fit)
    return static,dict(ideal=log2(static.denominator)-log2(static.numerator),
                       fit=log2(num)-log2(den),upper=log2(upper)-log2(lower),cap=ceil_bits(upper,lower))


def replay(archive):
    records = []
    start = screen.OFFSETS[1]
    for w,raw in enumerate(streams()):
        y = np.unpackbits(np.frombuffer(raw[start:start+200],dtype=np.uint8)).astype(np.int64)
        _,previous,likelihood,_ = span.bank(y,"adaptive")
        fixed = density.wire(likelihood,np.full(4,.25))
        _,grid = density.best(y,[fixed])
        check(np.all(grid==archive["grid"][:,w,1,0]),"Adaptive width price drift")
        check(np.all(archive["hashes"][:,w,1,44]==sha(mix.mixture(y,fixed),"<u2").encode()),
              "Uniform path changed")
        widths = []
        probabilities = []
        for i,s in enumerate(range(2,34)):
            rows = group.groups(y,s)
            group.verify(y,s,rows,previous[:,i],likelihood[:,i])
            static,record = measure(rows)
            widths.append(record)
            probabilities.append(static)
        records.append(dict(widths=widths,static=2+probabilities.index(max(probabilities))))
    return records


def mix_loss(bits):
    best = min(bits)
    return best-log2(fsum(2**(best-b) for b in bits)/len(bits))


def analyze(records,archive):
    prices = archive["costs"][:,:,1,0,2]
    paid = [sum(Fraction(float(x)) for x in row)/16+5504+Fraction(51200,65536) for row in prices.T]
    check(len(records)==9,"Missing home")
    summary = []
    for w,home in enumerate(records):
        rows = home["widths"]
        check(len(rows)==32 and 2<=home["static"]<=33,"Invalid width record")
        for row in rows:
            check(type(row["cap"]) is int and 0<=row["cap"] and
                  0<=row["fit"]<=row["upper"]+1e-8 and row["cap"]-1-1e-8<row["upper"]<=row["cap"]+1e-8,
                  "Inconsistent upper or achieved gain")
        caps = [row["cap"] for row in rows]
        bits = [row["ideal"] for row in rows]
        uniform = mix_loss(bits)
        fitted = mix_loss([r["ideal"]-r["fit"] for r in rows])
        bound_mix = mix_loss([r["ideal"]-r["upper"] for r in rows])
        check(bits[home["static"]-2]<=min(bits)+1e-8 and
              -1e-8<=uniform-fitted<=uniform-bound_mix+1e-8<=max(caps)+2e-8,"Mixture order")
        rounded = float(archive["costs"][0,w,1,44,2])
        summary.append(dict(cap=max(caps),worst=2+caps.index(max(caps)),ideal=uniform,
                            rounding=rounded-uniform,gain=uniform-fitted,limit=uniform-bound_mix))
    def totals(ids):
        n = sum(summary[i]["cap"] for i in ids)
        d = sum(paid[i] for i in ids)
        return dict(bits=n/len(ids),charged=float(100*n/d),program=100*n/(5504*len(ids)),below=50*n<d)
    return dict(homes=summary,pooled=totals(range(9)),omit=[totals([i for i in range(9) if i!=k]) for k in range(9)])


def work():
    n = 9*sum((1600+s-1)//s for s in range(2,34))
    return dict(groups=n,terms=n-288,updates=288*256,group_evaluations=(n-288)*256,
                width_prices=9*32*1600,width_terms=9*32*1600,
                likelihood_terms=9*sum(((1600+s-1)//s*s)*(s+1)*8 for s in range(2,34)))


def render(doc):
    results = doc["results"]
    p = results["pooled"]
    homes = results["homes"]
    out = ["# How much could a better transition matrix save?", "",
           f"The mean integer upper bound is **{p['bits']:.3f} bits per 200 bytes**, or **{p['charged']:.6f}%** "
           f"of the original charge. This {'excludes' if p['below'] else 'does not exclude'} a 2% saving on these "
           "queries under ideal width averaging against uniform quartiles. This [secondary calculation](../CAPACITY.md) "
           "holds the adaptive ranks, histogram and within-group probabilities fixed. It permits any transition law "
           "in the registered four by four family, even a different one for every width and query chosen after disclosure. "
           "It uses unrounded probabilities. The [primary decision](RESULTS.md) has a different reference and retains wire rounding.", "",
           "## Ideal mixture over widths","",
           "The uniform column is loss in bits for the whole query. Wire minus ideal measures the actual Static rounding "
           "difference, including the width mixture. The fitted gain uses a matrix optimized for each width separately, "
           "with fallback to uniform. The numerical limit averages the individual probability upper bounds before converting "
           "to bits. The conservative integer limit takes the largest individual ceiling. Positive gains mean savings.", "",
           "| Home | Uniform | Wire minus ideal | Fitted gain | Numerical limit | Integer limit |",
           "| --- | ---: | ---: | ---: | ---: | ---: |"]
    def summary(name,values):
        return f"| {name} | "+" | ".join(f"{v:.6f}" for v in values)+" |"
    cols = ("ideal","rounding","gain","limit","cap")
    for name,r in zip(HOMES,homes,strict=True):
        out.append(summary(name,[r[k] for k in cols]))
    out.append(summary("Mean",[fsum(r[k] for r in homes)/9 for k in cols]))
    out.extend(["","## Relative to the same original charges","",
                "Each home has one query repeated 16 times. The original charge includes pooled loss, program bits and "
                "step costs on the retained homes. The last column divides only by 5,504 program bits per visit.", "",
                "| Omit | Mean ceiling in bits | Original charge | Program only |",
                "| --- | ---: | ---: | ---: |"])
    for name,row in zip(("None",*HOMES),[p,*results["omit"]],strict=True):
        out.append(f"| {name} | {row['bits']:.6f} | {row['charged']:.6f}% | {row['program']:.6f}% |")
    out.extend(["","## Single-width sensitivity", "",
                "Choose by largest integer ceiling or smallest ideal uniform loss, with smaller widths first. "
                "Gap is the numerical upper estimate less the achieved gain in bits. Both selections use answers.", "",
                "| Choice | Home | Width | Achieved | Numerical upper | Gap | Ceiling |",
                "| --- | --- | ---: | ---: | ---: | ---: | ---: |"])
    for label in ("Largest ceiling","Best static"):
        for name,r,record in zip(HOMES,homes,doc["records"],strict=True):
            w = r["worst"] if label=="Largest ceiling" else record["static"]
            z = record["widths"][w-2]
            out.append(f"| {label} | {name} | {w} | {z['fit']:.6f} | {z['upper']:.6f} | "
                       f"{z['upper']-z['fit']:.6f} | {z['cap']} |")
    out.extend(["","## Why the integer limit holds","",
                "The first group is fixed. For a later group, multiply the last span's quartile membership by the "
                "four probabilities of the observed current prefix. Their outer product A gives a likelihood proportional "
                "to ⟨A,M⟩ for a transition matrix M. Clear the common denominator. The [integer reconstruction](../group.py) "
                "checks chronology, memberships and each observed group likelihood against the primary implementation.", "",
                "Let C be any strictly positive fitted matrix. Write N for the number of later groups. The likelihood ratio "
                "of M to C is a product of N ratios ⟨A,M⟩/⟨A,C⟩. By the arithmetic–geometric mean inequality the product "
                "is at most their mean raised to N. To maximize that mean, sum A/⟨A,C⟩ over groups, take the largest "
                "entry of each row, sum those four maxima and divide by N. Rounding each coefficient up on a 2⁻⁴⁰ "
                "grid preserves the inequality. Multiply by C's exact likelihood ratio to uniform and compare integer "
                "products with powers of two. The ceiling applies even when the numerical optimizer has not converged.", "",
                "The mixture likelihood ratio is a weighted average of the individual ratios, weighted by the uniform "
                "model's likelihood at each width. The maximum single-width ratio therefore bounds the mixture. "
                "This does not constrain changes to rank order, observation probabilities or the number of states. "
                "The observed rounding difference at uniform is a sensitivity check only.", "",
                "## Independent replay", ""])
    w = doc["work"]
    out.extend([f"Reconstructed {w['groups']:,} groups including partial groups. The 288 optimizations used "
                f"{w['updates']:,} matrix updates with {w['group_evaluations']:,} group likelihood evaluations. "
                f"The replay checked {w['width_prices']:,} width predictions through exact cumulative totals, "
                f"{w['likelihood_terms']:,} joint likelihood terms and all 144 Static query digests. No new training data, "
                f"worker steps or support choices. Including primary verification this took {doc['cpu_s']:.3f} CPU seconds "
                f"and {doc['elapsed_s']:.3f} elapsed seconds.", "",
                "The [aggregate receipt](capacity.json) permits an offline arithmetic check and report regeneration. "
                "Recreating the integer products needs the verified home streams. [Calculation](../capacity.py) · "
                "[Tests](../../tests/test_span_capacity.py)", ""])
    return "\n".join(out)


def main():
    start,used = time.monotonic(),cpu()
    hashes = {k:digest(Path(k)) for k in FILES}
    verify.verify()
    with np.load(screen.DEST/"paths.npz",allow_pickle=False) as archive:
        a = dict(archive)
    if OUTPUT.exists():
        doc = json.loads(OUTPUT.read_text())
        check(doc["files"]==hashes and doc["work"]==work() and
              doc["results"]==analyze(doc["records"],a),"Capacity certificate changed")
    else:
        with lock():
            signal.signal(signal.SIGTERM,interrupt)
            check(not OUTPUT.exists(),"Already complete")
            records = replay(a)
            result = analyze(records,a)
            check(hashes=={k:digest(Path(k)) for k in FILES},"Changed inputs")
            doc = dict(records=records,results=result,files=hashes,work=work(),
                       cpu_s=cpu()-used,elapsed_s=time.monotonic()-start)
            tmp = OUTPUT.with_suffix(".tmp")
            tmp.write_text(json.dumps(doc,separators=(",",":"),allow_nan=False)+"\n")
            tmp.replace(OUTPUT)
    write(screen.DEST/"CAPACITY.md",render(doc))
    print(doc["results"]["pooled"])


if __name__=="__main__":
    main()
