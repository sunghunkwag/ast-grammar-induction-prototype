"""Independent integer replay, and ideal likelihood floors for arbitrary rank copulas."""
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

from compare import cpu,digest,lock
from copula import replay as sequential,verify,bound
from hiring.controls import check
from hiring.run import interrupt,worker_start
from innovation.report import HOMES
from innovation.screen import arrays_digest,sha
from judge import extended,home
from merging.matching import load_cell
from renewal.report import write
from specialize.score import CHARGE

ROOT = Path("local/copula/diagnostic")
DEST = Path("copula/results")
ARCHIVE = DEST/"diagnostic.npz"
RECEIPT = DEST/"diagnostic.json"
FILES = ("copula/bound.py","tests/test_copula_bound.py","copula/SCREEN.md","copula/diagnostic.py","copula/replay.py",
         "copula/verify.py","copula/screen.py","judge/copula.py","judge/home.py",
         "tests/test_copula_diagnostic.py","tests/test_copula_replay.py",
         "merging/matching.py","innovation/report.py",
         "copula/results/paths.npz","copula/results/summary.json")
MICRO = 1_000_000
FITS = [*range(8),verify.ROUND[-1]]


def expected(a,w):
    return dict(tables=verify.refits(a,w)[FITS],tags=a["tags"][w,FITS],
                member_tags=a["member_tags"][w],trace=a["trace"][w,FITS])


def replay(data,reference):
    y = np.unpackbits(np.frombuffer(data,dtype=np.uint8)).astype(np.int64)
    r = sequential.replay(y,reference["tables"])
    q = r["codes"]
    tags = np.array([sha(col,"<u2") for col in q.T],dtype="S64")
    members = np.array([[sha(col,"<u2") for col in row.T] for row in r["members"].transpose(1,0,2)],
                       dtype="S64")
    check(np.array_equal(members,reference["member_tags"]) and
          np.array_equal(tags,reference["tags"]) and
          np.array_equal(home.price(y,q),reference["trace"]),"Independent forecast drift")
    check(np.array_equal(r["counts"],sequential.counts(y)),"Query histogram drift")
    # Hindsight is isolated from every forecast. The ideal proof uses full groups and the partial tail.
    proofs,hashes = [],[]
    for k,(a,b) in enumerate(r["groups"]):
        w = 2+k//2
        check(len(a)==(len(y)+w-1)//w,"Missing partial group")
        certificate,point = bound.solve(a,b,w)
        h,d = bound.factors(a,b,w)
        check(certificate==bound.certify(h,d,point),"Certificate drift")
        # Each realized historical member is feasible in the real-valued class.
        probabilities = h.reshape(len(h),64)@reference["tables"][:,k].reshape(9,64).T
        old = -np.log2(probabilities/(d[:,None]*16384)).sum(axis=0)
        check(old.min()+1e-8>=certificate[0]/MICRO,"Ideal lower bound contradicted")
        proofs.append(certificate)
        hashes.append(arrays_digest([a,b,point]))
    return dict(floor=np.array(proofs,dtype=np.int64),proof=np.array(hashes,dtype="S64"),
                tags=tags,members=members)


def validate(x,a):
    layout = dict(floor=((9,32,3),np.int64),proof=((9,32),"S64"),
                  tags=((9,9),"S64"),members=((9,9,32),"S64"))
    check(set(x)==set(layout),"Changed fields")
    for k,(shape,dtype) in layout.items():
        check(x[k].shape==shape and x[k].dtype==dtype,"Changed layout")
    check(np.array_equal(x["members"],a["member_tags"]) and
          np.array_equal(x["tags"],a["tags"][:,FITS]),"Changed forecasts")
    check(all(len(v)==64 and len(bytes.fromhex(v.decode()))==32 for v in x["proof"].flat),
          "Invalid proof digest")
    lower,upper,gap = x["floor"].transpose(2,0,1)
    check((lower>=0).all() and (lower<=upper).all() and (gap>=0).all() and
          np.all(upper-lower<=2+MICRO*gap/(bound.Q*np.log(2))),"Inconsistent ideal bracket")


def ratios(a,x):
    rows = []
    for w in range(9):
        floor = [Fraction(int(v),MICRO) for v in x["floor"][w,:,:2].min(axis=0)]
        def visit(row):
            ref = Fraction(float(row[:151].min()))
            return [Fraction(float(row[0]))+Fraction(CHARGE),*[max(0,ref-c) for c in floor]]
        rows.append(list(map(sum,zip(*(visit(row) for row in a["costs"][:,w,1,:,2]),strict=True))))
    def percentages(group):
        paid,*saved = map(sum,zip(*group,strict=True))
        return [100*s/paid for s in saved]
    return (percentages(rows),[percentages(rows[:w]+rows[w+1:]) for w in range(9)],
            [percentages([t]) for t in rows])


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
    from copula import screen,verify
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
        with multiprocessing.get_context("fork").Pool(3,initializer=worker_start) as pool:
            rows = pool.map(cell,jobs,chunksize=1)
            pool.close()
            pool.join()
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
    from copula import verify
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
        from copula import screen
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
    def fmt(row):
        return " | ".join(f"{float(v):.6f}%" for v in reversed(row))
    lines = ["# Can better dependence tables close the gap?", "",
             "Allow an analyst to choose a different fixed doubly stochastic table for every "
             "query and representation after seeing the answers. Preserve the exact private "
             "distribution, preceding rank shares and partial groups. For this idealized analysis "
             "only, the analyst can also pick the best width and order for the whole query. "
             "The floor on loss gives an upper bound on savings for any ideal Bayesian mixture "
             "of the representations. These bounds exclude wire rounding and within-query changes "
             "to the dependence table. They cannot change [eligibility](../SCREEN.md).","",
             "The witness is feasible with hindsight. Both columns give free fallback to the original "
             "Base trajectory on every visit and use the original charged denominator.", "",
             "| Included homes | Witness savings | Cap on savings |",
             "| --- | ---: | ---: |",f"| All | {fmt(total)} |"]
    for k,row in zip(HOMES,omissions,strict=True):
        lines.append(f"| Omit {k} | {fmt(row)} |")
    lines += ["","## Ideal losses in bits per 200-byte query","",
              "The width and order shown have the lowest certified floor. The witness column uses "
              "the lowest feasible loss across the same representations. High and low identify which "
              "end of the integer arrives first.", "",
              "| Home | Mean Base | Width | First | Floor | Witness | Cap |",
              "| --- | ---: | ---: | --- | ---: | ---: | ---: |"]
    for w,name in enumerate(HOMES):
        base = a["costs"][:,w,1,:151,2].min(axis=1).mean()
        k = int(x["floor"][w,:,0].argmin())
        lo,hi = x["floor"][w,:,:2].min(axis=0)/MICRO
        order = ("High","Low")[k%2]
        lines.append(f"| {name} | {base:.4f} | {2+k//2} | {order} | {lo:.5f} | "
                     f"{hi:.5f} | {float(homes[w][0]):.6f}% |")
    lines += ["","## Certificate","",
              "Let H be the outer product of the previous integer rank vector and the current "
              "observed group’s mass in each bin. For an unfinished group sum all compatible "
              "completions. The ideal group probability under table W is the inner product of "
              "H and W divided by 256 times one bin’s capacity. Conditional prefix probabilities "
              "telescope because the recipient distribution and preceding rank stay fixed during "
              "each group.","",
              "At a positive witness U the gradient G of the total natural log likelihood is the sum "
              "of H divided by its inner product with U. Concavity bounds any improvement by "
              "max ⟨G,W⟩ minus the number of groups. Doubly stochastic matrices are convex "
              "combinations of permutations, so the maximum is a linear assignment. The certificate "
              "rounds every gradient entry upward in units of 2⁻²⁴, solves the assignment by exact "
              "integer subset search and rounds the loss floor downward to microbits. Witness "
              "likelihoods use exact integer products and outward 48-digit decimal log bounds. "
              "The 128-step conditional gradient search only affects tightness. Ideal mixture "
              "likelihood cannot exceed that of its best member.","",
              "## Independent replay","",
              "The scalar implementation verified all 2,592 individual query digests for eight "
              "historical foreign fits and the final pooled fit at 32 representations in each home. "
              "All 81 mixture paths and their prefix charges matched. Copying state after bit 648 "
              "reproduced all remaining 952 forecasts and the final state. A separate native "
              "restart checked the first support fragment.","",
              f"Production took {d['cpu_s']:.2f} CPU seconds and {d['elapsed_s']:.2f} elapsed seconds. "
              "The [archive](diagnostic.npz) publishes prices, gaps and digests. The "
              "[private audit](../REPRODUCE.md) recomputes the per-group certificates.", ""]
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
        print("Verified replay and ideal floors",list(map(float,ratios(*result[1:])[0])))
