"""Exact likelihood ratio bounds on transferring only the initial distribution."""
from decimal import Decimal, localcontext
from fractions import Fraction
import json
from math import log2, prod
import multiprocessing
from pathlib import Path
import signal
import time

import numpy as np

from carry import reduce, screen as recurrence, verify as check_recurrence
from compare import cpu, digest, lock
from hiring.controls import check
from hiring.run import interrupt, worker_start
from innovation.report import HOMES
from innovation.screen import sha
from interleave import mix, screen as switching, verify as check_switch
from judge import home
from judge.cycle import LOSS
from predictive.screen import streams
from renewal.report import write

DEST = recurrence.DEST
OUTPUT = DEST/"prior.json"
FILES = ("carry/PRIOR.md","carry/prior.py","tests/test_carry_prior.py",
         "carry/screen.py","carry/reduce.py","carry/verify.py","judge/carry.py",
         "interleave/screen.py","interleave/mix.py","interleave/verify.py",
         "judge/interleave.py","judge/home.py","judge/referee.py","judge/cycle.py",
         "predictive/screen.py","innovation/screen.py","worlds/manifest.tsv",
         "interleave/results/summary.json","interleave/results/paths.npz",
         "carry/results/summary.json","carry/results/paths.npz")
N = 1600
BANKS = ("Switch","Recurrence")
# Raw wire charge margin for a difference of two 1,600-term sums, in bits.
MARGIN = Fraction(1,1000)


def ceil_bits(num,den):
    """Least signed integer k with num/den <= 2**k. No logarithm rounding."""
    num,den = int(num),int(den)
    check(num>0 and den>0,"Nonpositive likelihood")
    k = num.bit_length()-den.bit_length()
    return k + int((num<<max(0,-k)) > (den<<max(0,k)))


def floors(ticks,step):
    check(1<=ticks<=N and step in (1,2),"Bad horizon or spacing")
    return [32768//(t//step+1) for t in range(ticks)]


def universal(ticks,step,members):
    m = floors(ticks,step)
    return ceil_bits(members*prod(v+1 for v in m)**2,prod(m)**2)


def integer_weights(row):
    ratios = [float(x).as_integer_ratio() for x in row]
    scale = max(d for _,d in ratios)
    return [n*(scale//d) for n,d in ratios]


def certify(y,q,priors,outputs):
    """Validate actual outputs, then bound any one-unit implementation per query."""
    y,q,w,o = map(np.asarray,(y,q,priors,outputs))
    check(q.ndim==2 and w.ndim==2 and q.shape[1]==w.shape[1]>0 and len(w)>0 and
          0<len(q)<=N and y.shape==(len(q),) and o.shape==(len(q),len(w)),"Bad shapes")
    check(np.all((y==0)|(y==1)),"Bad outcomes")
    for a in (q,o):
        check(a.dtype.kind in "iu" and np.all((1<=a)&(a<65536)),"Bad wire codes")
    check(np.isfinite(w).all() and np.all(w>=0) and (w.sum(axis=1)>0).all() and
          (w[0]==w[0,0]).all(),"Bad initial mass")
    check(np.all((q.min(axis=1)<=o[:,0])&(o[:,0]<=q.max(axis=1))),"Private outside range")
    bank,paths = [np.where(y[:,None],a,65536-a).tolist() for a in
                  (q.astype(np.int64),o.astype(np.int64))]
    for k,row in enumerate(w):
        mass = integer_weights(row)
        total = sum(mass)
        for t,assigned in enumerate(bank):
            mass = [a*p for a,p in zip(mass,assigned,strict=True)]
            after = sum(mass)
            # The common 65536 denominator cancels between consecutive totals.
            check(abs(after-paths[t][k]*total)<=total,
                  f"Posterior mismatch in panel {k}, tick {t}")
            total = after
        if k==0:
            best = max(mass)//integer_weights(row)[0]
    minimum = list(map(min,bank))
    return ceil_bits(best*prod(p+1 for p in minimum),prod(r[0] for r in paths)*prod(minimum))


def judge_check():
    """Check the complete binary64 wire tariff against high-precision natural logs."""
    with localcontext() as ctx:
        ctx.prec = 40
        ln2 = Decimal(2).ln()
        for i in range(1,65536):
            loss = 16-Decimal(i).ln()/ln2
            check(abs(Decimal.from_float(float(LOSS[i]))-loss)<Decimal("1e-12"),"Tariff drift")


def verify_paths(y,paths,cols,tags,costs):
    codes = np.array([sha(q,"<u2").encode() for q in paths.T])
    price = home.price(y,paths)
    check(np.all(codes==tags[:,cols]),"Member digest drift")
    check(np.all(price==costs[:,cols]),"Member prefix price drift")


def replay_one(job):
    kind,data,w,tags,costs,program = job
    stream = np.frombuffer(data,dtype=np.uint8)
    y = np.unpackbits(stream).astype(np.int64)
    if kind==0:
        q = switching.heads(y,False)[-1]
        verify_paths(y,q,list(range(35,85,2)),tags,costs)
        private,adapt = 19,21
    else:
        q,_,totals = reduce.collapse(y,recurrence.raw_bank(y,False))
        check(np.array_equal(totals,program),"Program costs changed")
        private,adapt = 33,34
    minimum = np.asarray(floors(N,1+kind))[:,None]
    check(np.all((q>=minimum)&(q<=65536-minimum)),"Member floor violated")
    check(np.array_equal(w[:8],w[8:]),"Unpaired panel")
    weights = np.vstack((np.full(q.shape[1],1/q.shape[1]),w[:8]))
    emitted = np.column_stack([mix.mixture(y,q)]+[mix.mixture(y,q,p) for p in w[:8]])
    verify_paths(y,emitted[:,:1],[private],tags,costs)
    for panel in range(8):
        verify_paths(y,emitted[:,1+panel:2+panel],[adapt],tags[panel::8],costs[panel::8])
    return certify(y,q,weights,emitted)


def replay():
    jobs = []
    data = streams()
    for k,study in enumerate((switching,recurrence)):
        start = study.OFFSETS[1]
        with np.load(study.DEST/"paths.npz",allow_pickle=False) as f:
            a = dict(f)
        for j,source in enumerate(data):
            jobs.append((k,source[start:start+200],a["weights"][:,j,1,0],a["hashes"][:,j,1],
                         a["costs"][:,j,1],a["program"][j,1] if k else None))
    with multiprocessing.get_context("fork").Pool(4,initializer=worker_start) as pool:
        bounds = pool.map(replay_one,jobs,chunksize=1)
        pool.close()
        pool.join()
    return [bounds[:9],bounds[9:]]


def charge(bits,prices):
    """Keep the original charge for every query. Clip negative caps for free fallback."""
    bound = [max(Fraction(),b+MARGIN) for b in bits]
    def pct(indices):
        return 100*sum(bound[j]*16 for j in indices)/sum(prices[j] for j in indices)
    omissions = [pct([i for i in range(9) if i!=j]) for j in range(9)]
    pooled = pct(range(9))
    return dict(mean=float(sum(bound)/9),pct=float(pooled),program=float(100*sum(bound)/(9*5504)),
                omit=[float(min(omissions)),float(max(omissions))],excludes=pooled<2)


def analyze(bounds):
    check(len(bounds)==2,"Bank missing")
    out = []
    for k,(study,count,home_bounds) in enumerate(zip((switching,recurrence),(25,256),bounds,strict=True)):
        with np.load(study.DEST/"paths.npz",allow_pickle=False) as f:
            c = f["costs"][:,:,1,:,-1]
        prices = [sum(map(Fraction,row.tolist()))+16*(5504+Fraction(51200,65536)) for row in c[:,:,0].T]
        u = universal(N,k+1,count)
        check(len(home_bounds)==9 and all(type(b) is int for b in home_bounds),"Invalid certificates")
        # The best individual trajectory is available as a point prior. Check
        # public prices against both sides of the private product calculation.
        diff = c[0,:,33]-c[0,:,43] if k else c[0,:,19]-c[0,:,35:85:2].min(axis=1)
        m = floors(N,k+1)
        max_rounding = ceil_bits(prod(v+1 for v in m),prod(m))
        for d,b in zip(diff,home_bounds,strict=True):
            check(d-.001<=b<=u and b-1<d+max_rounding+.001,"Certificate inconsistent with archive")
        out.append(dict(members=count,ideal=log2(count),ceiling=u,universal=charge([u]*9,prices),
                        actual=charge(home_bounds,prices),point_gain=diff.tolist()))
    return out


def render(doc):
    out = ["# How far can changing the prior go?", "",
           "The [secondary test](../PRIOR.md) holds each bank fixed. It grants the best starting distribution "
           "for each query, even one chosen after disclosure. Both calculations compare standalone online mixtures "
           "against the same paths updated from equal weights. They exclude frozen averages, delayed blending, new "
           "paths, changing update rules and selecting a different distribution midstream.", "",
           "## Bounds before and after final rounding", "",
           "The ideal column uses exact probabilities for the final mixture. All other limits allow one code unit "
           "of error from the exact posterior mean on each tick. The universal column uses only the count floor "
           "and assumes the uniform implementation meets the same tolerance and stays in the member range. "
           "The replay column uses the observed member forecasts and the actual Private output. "
           "It requires no accuracy assumption about Private. Each comparison gives free fallback.", "",
           "| Bank | Members | Ideal bits per query | Universal integer cap | Mean replay cap in bits with margin |",
           "| --- | ---: | ---: | ---: | ---: |"]
    for name,r in zip(BANKS,doc["results"],strict=True):
        out.append(f"| {name} | {r['members']} | {r['ideal']:.6f} | {r['ceiling']} | {r['actual']['mean']:.6f} |")
    out.extend(["","Percentages apply the judge margin to both caps before dividing. The original denominator "
                "includes the pooled loss and fixed charges. The program column uses only the 5,504 program bits "
                "per visit. Omission ranges drop one home and all its charges at a time.", "",
                "| Bank | Calculation | Original charge | Program only | Omit one home | Excludes 2% on this panel |",
                "| --- | --- | ---: | ---: | ---: | --- |"])
    for name,r in zip(BANKS,doc["results"],strict=True):
        for label,key in (("Universal","universal"),("Replay","actual")):
            z = r[key]
            lo,hi = z["omit"]
            out.append(f"| {name} | {label} | {z['pct']:.6f}% | {z['program']:.6f}% | "
                       f"[{lo:.6f}, {hi:.6f}]% | {'Yes' if z['excludes'] else 'No'} |")
    out.extend(["","## Checks on the nine observed queries in each bank", "",
                "Point gain is the measured Private loss less the price of the best individual member in hindsight. "
                "The signed integer cap bounds any starting distribution before the judge margin. A negative point gain "
                "means the mixture beat every individual member. Units are bits per 200 bytes. The two studies use "
                "different fragments. Seeds repeat each private trajectory 16 times.", "",
                "| Home | Switch point gain | Switch cap | Recurrence point gain | Recurrence cap |",
                "| --- | ---: | ---: | ---: | ---: |"])
    for j,name in enumerate(HOMES):
        parts = [f"{r['point_gain'][j]:+.6f} | {b[j]}" for r,b in zip(doc["results"],doc["bounds"],strict=True)]
        out.append(f"| {name} | {parts[0]} | {parts[1]} |")
    out.extend(["","## Derivation", "",
        "For each member j let Pⱼ be the product of its assigned probabilities on a query. With exact Bayesian "
        "updates the sequence probability is the sum of πⱼ Pⱼ. This follows by cancellation of consecutive "
        "normalizers. Any starting distribution gives at most max Pⱼ. Uniform gives at least max Pⱼ / K "
        "for K members, so even hindsight gains at most log₂ K bits before final rounding.", "",
        "Use probability units of 1/65,536. At tick t the symmetric half-count estimate gives each outcome at "
        "least m = floor(32768 / (1 + t)) units for switching. In a recurrence the same position has been visited "
        "at most floor(t/2) times, so use that in place of t. Convex averages and rounding to the nearest integer "
        "preserve the floor. The replay verifies it on both outcomes for every member.", "",
        "Let μ and c be the exact posterior mean and emitted code for the observed outcome. If |c−μ| ≤ 1 then "
        "c/μ ≤ 1+1/m. For uniform Private, μ/c ≤ 1+1/m when c also respects the floor. The universal ratio "
        "is therefore at most K times the product of (1+1/m)². For replay use the actual minimum assigned code "
        "among members at each tick for m. Multiply max Pⱼ by the product of (1+1/m) and divide by the recorded "
        "Private sequence probability. This uses only one rounding factor. Both integer bit caps use exact "
        "products and a ceiling on their base-two logarithm.", "",
        "All 65,535 wire tariffs agreed within 10⁻¹² bit with a 40-digit decimal calculation. The judge uses "
        "binary64 fsum over at most 1,600 terms per trajectory. An additional 0.001 bit per query covers "
        "both tariff and summation errors with ample slack. Denominators use exact fractions of the recorded prices.",
        "", "## Verification and cost", "",
        "All uniform and eight distinct panel positions per query passed the one-unit check. The check converts "
        "binary64 masses to integers with a common denominator. It multiplies by assigned codes after disclosure "
        "and compares each emitted code with the exact ratio of successive mass totals. All Private and Adapt "
        "digests and three prefix prices matched across 16 seeds. All 225 switching member trajectories matched "
        "their archived digests and prefix prices. All 2,304 recurrence member costs matched the exact price grid.", "",
        f"The verification and replay used {doc['cpu_s']:.3f} CPU seconds and {doc['elapsed_s']:.3f} elapsed seconds. "
        "The switch replay generated 3,225,600 channel forecasts and 360,000 switching forecasts. The recurrence "
        "replay generated 117,964,800 width forecasts. The two banks together used 36,417,600 weighted member "
        "terms for the final online predictions and as many integer mass updates across 259,200 output checks. "
        "No training, native steps or new observations entered. The [receipt](prior.json) preserves the integer "
        "caps. The public audit recomputes the universal bound and checks consistency with archived prices. "
        "Exact reconstruction of the replay products requires private inputs.", "",
        "[Code](../prior.py) · [Synthetic tests](../../tests/test_carry_prior.py) · [Reproduction](../../interleave/REPRODUCE.md)", ""])
    return "\n".join(out)


def main():
    start,used = time.monotonic(),cpu()
    hashes = {k:digest(Path(k)) for k in FILES}
    check_switch.verify()
    check_recurrence.verify()
    judge_check()
    if OUTPUT.exists():
        doc = json.loads(OUTPUT.read_text())
        check(doc["files"]==hashes and analyze(doc["bounds"])==doc["results"],"Changed prior certificate")
    else:
        with lock():
            signal.signal(signal.SIGTERM,interrupt)
            check(not OUTPUT.exists(),"Already complete")
            bounds = replay()
            results = analyze(bounds)
            check(hashes=={k:digest(Path(k)) for k in FILES},"Input drift")
            doc = dict(files=hashes,bounds=bounds,results=results,cpu_s=cpu()-used,
                       elapsed_s=time.monotonic()-start)
            tmp = OUTPUT.with_suffix(".tmp")
            tmp.write_text(json.dumps(doc,separators=(",",":"),allow_nan=False)+"\n")
            tmp.replace(OUTPUT)
    write(DEST/"PRIOR.md",render(doc))
    for name,r in zip(BANKS,doc["results"],strict=True):
        print(name,r["universal"],r["actual"])


if __name__=="__main__":
    main()
