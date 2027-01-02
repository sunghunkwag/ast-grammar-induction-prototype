"""Independent prefix replay and a hindsight bound on the fixed feature family."""
import argparse
from fractions import Fraction
import json
from math import isfinite
import multiprocessing
import os
from pathlib import Path
import signal
import time

import numpy as np

from carry.prior import judge_check
from compare import cpu,digest,lock
from hiring.controls import check
from hiring.run import interrupt,worker_start
from influence import dual,replay as sequential
from innovation.report import HOMES
from innovation.screen import arrays_digest,sha
from judge import extended,home,influence
from merging.matching import load_cell
from merging.veto import fees
from pooling.tables import _UNIT
from renewal.report import write
from specialize.score import CHARGE

ROOT = Path("local/influence/diagnostic")
DEST = Path("influence/results")
ARCHIVE = DEST/"diagnostic.npz"
RECEIPT = DEST/"diagnostic.json"
FILES = ("influence/SCREEN.md","influence/diagnostic.py","influence/replay.py","influence/dual.py",
         "influence/verify.py","influence/screen.py","judge/influence.py","judge/home.py",
         "tests/test_influence_dual.py","tests/test_influence_replay.py","tests/test_influence_diagnostic.py",
         "carry/prior.py","merging/matching.py","merging/veto.py","pooling/tables.py",
         "innovation/report.py","influence/results/paths.npz","influence/results/summary.json")


def expected(a,w):
    return dict(matrices=a["matrices"][w],tags=a["tags"][w],trace=a["trace"][w],
                base=a["hashes"][0,w,1,125])


def replay(data,reference):
    y = np.unpackbits(np.frombuffer(data,dtype=np.uint8)).astype(np.int64)
    m = reference["matrices"]
    r = sequential.replay(y,m)
    f = influence.features(y)
    check(np.array_equal(r["components"],influence.components(y)) and
          all(np.array_equal(f[k],r[k]) for k in ("base","trace","D")),"Private features drift")
    q = r["codes"]
    check(sha(r["base"],"<u2").encode()==reference["base"] and
          np.array_equal(q,influence.paths(f,m)) and
          np.array_equal(reference["tags"],[sha(row,"<u2").encode() for row in q.T]) and
          np.array_equal(reference["trace"],home.price(y,q)),"Fitted trajectory drift")
    # All production hashes were fixed before using the disclosed query in this analysis.
    proof = dual.solve(y,r["base"],r["D"])
    values = dual.certify(y,r["base"],r["D"],proof["duals"])
    check(values==tuple(proof[k] for k in ("ideal","rounding","lower")),"Certificate drift")
    matrix = proof["matrix"]
    witness = influence.paths(f,matrix[None])
    price = fees(y,witness)[0]
    check(int(price)/_UNIT==home.price(y,witness)[0,2],"Witness price mismatch")
    return dict(bound=np.array(values,dtype=np.int64),ticks=price,
                dual_hash=np.bytes_(sha(proof["duals"],"<u4")),
                witness_hash=np.bytes_(sha(matrix,"<i2")),
                codes_hash=np.bytes_(sha(witness,"<u2")),
                feature_hash=np.bytes_(arrays_digest([r["base"],r["trace"],r["D"]])),
                norm_sq=np.int64(np.sum(matrix.astype(np.int64)**2)))


def validate(x,a):
    layout = dict(bound=((9,3),np.int64),ticks=((9,),np.uint64),norm_sq=((9,),np.int64))
    for k in ("dual_hash","witness_hash","codes_hash","feature_hash"):
        layout[k] = ((9,),"S64")
    check(set(x)==set(layout),"Changed fields")
    for k,(shape,dtype) in layout.items():
        check(x[k].shape==shape and x[k].dtype==dtype,"Changed layout")
        if dtype=="S64":
            check(all(len(v)==64 and len(bytes.fromhex(v.decode()))==32 for v in x[k]),"Bad digest")
    ideal,rounding,bound = x["bound"].T
    check((x["bound"]>=0).all() and (ideal<=25600*dual.MICRO).all() and
          np.array_equal(bound,np.maximum(0,ideal-rounding-dual.TARIFF)),"Invalid allowances")
    check(((x["norm_sq"]>=0)&(x["norm_sq"]<=(dual.RADIUS*dual.SCALE)**2)).all(),"Outside ball")
    fixed = a["costs"][:,:,1,:,2][:,:,[125,127,129,130,131,132,133,134,135]]
    for w in range(9):
        lower = Fraction(int(bound[w]),dual.MICRO)
        witness = Fraction(int(x["ticks"][w]),_UNIT)
        known = min(fixed[:,w].min(),a["trace"][w,:,2].min())
        check(0<witness<=25600 and lower<=min(witness,Fraction(float(known))),"Counterexample")


def ratios(a,x):
    """Percentages relative to the original paid denominator, even against the bare baseline."""
    totals = []
    for w in range(9):
        floor = Fraction(int(x["bound"][w,2]),dual.MICRO)
        witness = Fraction(int(x["ticks"][w]),_UNIT)
        def visit(row):
            refs = (Fraction(float(row[:129].min())),Fraction(float(row[125])))
            return [Fraction(float(row[0]))+Fraction(CHARGE),
                    *[max(0,ref-c) for ref in refs for c in (witness,floor)]]
        totals.append(list(map(sum,zip(*(visit(row) for row in a["costs"][:,w,1,:,2]),strict=True))))
    def percentages(group):
        paid,*saved = map(sum,zip(*group,strict=True))
        return [100*s/paid for s in saved]
    return (percentages(totals),[percentages(totals[:w]+totals[w+1:]) for w in range(9)],
            [percentages([t]) for t in totals])


def cell(job):
    w,version,data,expected = job
    key = [version,w]
    target = ROOT/f"{w:02}.npz"
    if target.exists():
        return *load_cell(target,key),True
    t,used = time.monotonic(),cpu()
    row = replay(data,expected)
    d = dict(key=key,sha256=arrays_digest(row.values()),elapsed_s=time.monotonic()-t,cpu_s=cpu()-used)
    tmp = target.with_suffix(".tmp")
    with tmp.open("wb") as f:
        np.savez_compressed(f,**row,receipt=json.dumps(d))
        f.flush()
        os.fsync(f.fileno())
    tmp.replace(target)
    return *load_cell(target,key),False


def files():
    return {k:digest(Path(k)) for k in FILES}


def run():
    from influence import screen,verify
    with lock():
        signal.signal(signal.SIGTERM,interrupt)
        start,used = time.monotonic(),cpu()
        check(not RECEIPT.exists(),"Completed diagnostic")
        ROOT.mkdir(exist_ok=True)
        pinned = files()
        version = home.version(pinned)
        verify.verify(True)
        with np.load(DEST/"paths.npz",allow_pickle=False) as f:
            a = dict(f)
        data = extended.supplied()
        offset = screen.OFFSETS[1]
        jobs = [(w,version,stream[offset:offset+200],expected(a,w))
                for w,stream in enumerate(data)]
        with multiprocessing.get_context("fork").Pool(4,initializer=worker_start) as pool:
            rows = pool.map(cell,jobs,chunksize=1)
            pool.close()
            pool.join()
        judge_check()
        x = home.stack([r for r,_,_ in rows])
        validate(x,a)
        check(pinned==files(),"Source drift")
        tmp = ARCHIVE.with_suffix(".tmp")
        with tmp.open("wb") as f:
            np.savez_compressed(f,**x)
        tmp.replace(ARCHIVE)
        d = dict(files=pinned,sha256=digest(ARCHIVE),bytes=ARCHIVE.stat().st_size,numpy=np.__version__,
                 work=[info for _,info,_ in rows],reused=[w for w,(_,_,r) in enumerate(rows) if r],
                 elapsed_s=time.monotonic()-start,cpu_s=cpu()-used+sum(i["cpu_s"] for _,i,r in rows if r))
        tmp = RECEIPT.with_suffix(".tmp")
        tmp.write_text(json.dumps(d,indent=2,allow_nan=False)+"\n")
        tmp.replace(RECEIPT)


def audit(private=False):
    from influence import verify
    verify.verify(private)
    with np.load(DEST/"paths.npz",allow_pickle=False) as f:
        a = dict(f)
    d = json.loads(RECEIPT.read_text())
    check(d["files"]==files() and digest(ARCHIVE)==d["sha256"] and
          ARCHIVE.stat().st_size==d["bytes"] and len(d["work"])==9
          and d["reused"]==sorted(set(d["reused"])&set(range(9))),"Changed evidence")
    with np.load(ARCHIVE,allow_pickle=False) as f:
        x = dict(f)
    validate(x,a)
    if private:
        from influence import screen
        data = extended.supplied()
        offset = screen.OFFSETS[1]
    for w,receipt in enumerate(d["work"]):
        key = [home.version(d["files"]),w]
        check(receipt["key"]==key and receipt["sha256"]==arrays_digest(r[w] for r in x.values()),
              "Receipt mismatch")
        if private:
            _,r = load_cell(ROOT/f"{w:02}.npz",key)
            check(r==receipt,"Private receipt drift")
            fresh = replay(data[w][offset:offset+200],expected(a,w))
            check(all(np.array_equal(v,x[k][w]) for k,v in fresh.items()),"Private proof drift")
    check(all(isfinite(info[k]) and info[k]>0 for info in [d,*d["work"]]
              for k in ("cpu_s","elapsed_s")),"Invalid timing")
    return d,a,x


def render(d,a,x):
    total,omissions,homes = ratios(a,x)
    def fmt(values):
        return " | ".join(f"{float(v):.6f}%" for v in values)
    lines = ["# How much could better fitting save?", "",
             "This diagnostic grants a different real matrix to each complete query, even with knowledge "
             "of its answers. It keeps the private baseline, error trace, features and radius six fixed. "
             "The witness is an achievable hindsight fit on the output grid. The cap bounds the savings "
             "of any fixed matrix with these inputs. Both can fall back to the reference for free. "
             "Only the original historical fit counts for [eligibility](../SCREEN.md).", "",
             "## Savings as a fraction of the original charged total", "",
             "Base gives the cheapest of the 129 preceding paths on each query. The bare baseline "
             "uses only the private phase mixture. Both denominators retain the pool and original charges.", "",
             "| Included homes | Witness vs Base | Cap vs Base | Witness vs bare | Cap vs bare |",
             "| --- | ---: | ---: | ---: | ---: |", f"| All | {fmt(total)} |"]
    for k,row in zip(HOMES,omissions,strict=True):
        lines.append(f"| Omit {k} | {fmt(row)} |")
    lines += ["", "## Bits per 200-byte query", "",
              "The final column uses all 16 seed-specific Base prices in that home. The prefix replay "
              "recomputed all 129 private count paths from scratch and applied each of the 136 matrices "
              "with integer dot products. All prefix charges, path hashes, copied states after 81 bytes "
              "and subsequent forecasts matched.", "",
              "| Home | Mean Base | Bare | Witness | Ideal floor | Rounding allowance | Priced floor | Cap vs Base |",
              "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |"]
    for w,name in enumerate(HOMES):
        prices = a["costs"][:,w,1,:,2]
        values = (prices[:,:129].min(axis=1).mean(),prices[0,125],int(x["ticks"][w])/_UNIT,
                  *(x["bound"][w]/dual.MICRO))
        lines.append(f"| {name} | "+" | ".join(f"{v:.5f}" for v in values)+f" | {float(homes[w][1]):.6f}% |")
    lines += ["","## Certificate", "",
              "Let p be the baseline, D the exact feature design, y the disclosed bits and q any vector of "
              "probabilities. Bernoulli entropy H in nats gives the lower bound", "",
              "    [sum(H(q) + (q − y) logit(p)) − 6 ‖Dᵀ(q − y)‖₂] / ln(2)", "",
              "This follows by lower bounding each softplus with its affine support at q, then minimizing "
              "the linear term on the radius-six ball. We used 256 accelerated projected gradient steps "
              "per home to find a good q. Convergence is unnecessary for validity. The packed witness "
              "is a separate feasible point. The calculation uses 28 fractional bits for q, exact "
              "integer products and outward bounds at 50 decimal digits.", "",
              "For assigned baseline code a, the reciprocal of the assigned ideal probability is at most "
              "r = 1 + (65536 − a) exp(6 ‖Dᵢ‖₂) / a. Subtract the sum of log₂(1 + r / 65536) "
              "for up to one code of rounding per forecast, then 0.001 bit for the entire wire tariff. "
              "All 65,535 tariff entries were checked within 10⁻¹² bit. Floors round down to microbits. "
              "The bound excludes changing the trace, changing features and online changes to the matrix.", "",
              f"Diagnostic production used {d['cpu_s']:.2f} CPU seconds in {d['elapsed_s']:.2f} elapsed seconds. "
              "The public [archive](diagnostic.npz) contains aggregate prices, bounds, squared norms and "
              "digests. Recomputing the per-bit proof requires the private observations.", ""]
    return "\n".join(lines)


if __name__=="__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    flags = cli.add_mutually_exclusive_group()
    flags.add_argument("--run",action="store_true")
    flags.add_argument("--private",action="store_true")
    args = cli.parse_args()
    if args.run:
        run()
    else:
        result = audit(args.private)
        write(DEST/"DIAGNOSTIC.md",render(*result))
        print("Verified fixed-matrix bounds and prices",list(map(float,ratios(*result[1:])[0])))
