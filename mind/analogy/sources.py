"""Registered donor-subset intervention on the same analogy observations."""
import argparse
from fractions import Fraction
import json
import multiprocessing
import os
from pathlib import Path
import signal
import time

import numpy as np

from analogy import screen,source_report,verify
from compare import cpu,digest,lock
from hiring.controls import check
from hiring.run import interrupt,worker_start
from innovation.screen import arrays_digest,sha
from interleave.mix import mixture
from judge import analogy,extended,home
from merging.matching import load_cell
from renewal.report import write

ROOT = screen.ROOT/"sources"
DEST = screen.DEST
ARCHIVE = DEST/"sources.npz"
RECEIPT = DEST/"sources.json"
FILES = ("analogy/SOURCES.md","analogy/SCREEN.md","analogy/sources.py","analogy/source_report.py",
         "analogy/verify.py","analogy/screen.py","judge/analogy.py","judge/extended.py",
         "judge/novelty.py","judge/home.py","judge/referee.py","interleave/mix.py",
         "merging/matching.py","tests/test_analogy_sources.py","tests/test_analogy_source_report.py",
         "analogy/results/paths.npz","analogy/results/summary.json")
MASKS = range(1,256)


def pin():
    return {f:digest(Path(f)) for f in FILES}


def fit(data):
    """data has eight remaining donors, each already summed over eight segments."""
    check(data.shape==(8,16,109,2) and data.dtype==np.uint64,"Wrong donor inventory")
    select = (np.arange(1,256)[:,None]>>np.arange(8))&1
    sums = (select.astype(np.uint64)@data.reshape(8,-1)).reshape(255,16,109,2)
    size = select.sum(axis=1)
    tables = np.empty((255,16,109),dtype=np.uint16)
    for n in range(1,9):
        tables[size==n] = analogy.normalize(sums[size==n],volume=n)
    return tables


def price(y,laws):
    f = analogy.features(y)
    paths = []
    for i in range(0,len(laws),85):
        members = analogy.members(f,laws[i:i+85])
        paths.extend(mixture(y,np.ascontiguousarray(row)) for row in members.transpose(1,0,2))
    q = np.column_stack(paths)
    return home.price(y,q),np.array([sha(row,"<u2") for row in paths],dtype="S64")


def sample(donors,support,query):
    laws = fit(donors)
    cost,tags = zip(*(price(y,laws) for y in (support,query)),strict=True)
    return dict(price=np.stack(cost,axis=1),tags=np.stack(tags,axis=1),
                policy=np.array([sha(row,"<u2") for row in laws],dtype="S64"))


def check_analysis(price,baseline):
    """Independently recompute choices, endpoints, balanced additions and tariff."""
    result = source_report.analyze(price,baseline)
    singles = [1<<k for k in range(8)]
    for w,values in enumerate(price):
        def choose(choices,j):
            return min(choices,key=lambda mask:(values[mask-1,j,2],mask))
        chosen = [choose(masks,j) for j in (0,1) for masks in (singles,MASKS)]
        check(np.array_equal(result["masks"][w],chosen),"Mask choice drift")
        grid = np.array([values[np.array(singles)-1].mean(axis=0),values[chosen[0]-1],
                         values[chosen[1]-1],values[-1],baseline[0,w,:,205],
                         values[chosen[2]-1],values[chosen[3]-1]])/[25,100,200]
        check(np.allclose(grid,result["rates"][w],rtol=0,atol=1e-11),"Prefix drift")
        for n in range(1,9):
            group = np.mean([values[m-1] for m in MASKS if m.bit_count()==n],axis=0)
            check(np.allclose(group/[25,100,200],result["sizes"][w,n-1],atol=1e-11,rtol=0),
                  "Size drift")
        for i,donor in enumerate(j for j in range(9) if j!=w):
            without = [m for m in MASKS if not (m>>i)&1]
            diffs = [np.mean([values[m-1,1,2]-values[m+(1<<i)-1,1,2]
                              for m in without if m.bit_count()==n]) for n in range(1,8)]
            check(abs(np.mean(diffs)/200-result["additions"][w,donor])<1e-11,"Addition drift")
    check(all(result["additions"][i,i]==0 for i in range(9)),"Self additions")
    passed = True
    for row,skip in enumerate([-1,*range(9)]):
        keep = [w for w in range(9) if w!=skip]
        gains = [[],[]]
        fee = best = benefit = Fraction()
        wins = 0
        for w in keep:
            chosen = result["masks"][w,1]-1
            ref = Fraction(float(price[w,chosen,1,2]))
            gains[0].append(Fraction(float(price[w,-1,1,2]))-ref)
            gains[1].append(Fraction(float(baseline[0,w,1,205,2]))-ref)
            for c in baseline[:,w,1,:,2]:
                fee += Fraction(float(c[0]))+5504+Fraction(51200,65536)
                loss = Fraction(float(c[:207].min()))
                delta = max(0,loss-Fraction(float(price[w,:,1,2].min())))
                best += loss
                benefit += delta
                wins += int(delta>0)
        expected = np.array([float(fee),float(best),float(benefit),float(100*benefit/fee),wins])
        check(np.allclose(result["fallback"][row],expected,atol=1e-8,rtol=0),"Tariff drift")
        passed &= all(sum(x)>=20*len(keep) for x in gains)
    check(bool(result["sufficient"])==passed,"Interference criterion drift")


def validate(x,a):
    check(set(x)=={"price","tags","policy"},"Source inventory")
    p,t,h = x["price"],x["tags"],x["policy"]
    check(p.dtype==np.float64 and p.shape==(9,255,2,3) and np.isfinite(p).all() and
          t.dtype==h.dtype==np.dtype("S64") and h.shape==(9,255) and t.shape==(9,255,2),
          "Bad shape or price")
    window = np.diff(p,axis=-1,prepend=0.)
    check(((window>0)&(window<=[3200,9600,12800])).all(),"Window drift")
    check(np.array_equal(p[:,-1,1],a["trace"][:,verify.ROUND[-1]]) and
          np.array_equal(t[:,-1,1],a["tags"][:,verify.ROUND[-1]]) and
          np.array_equal(h[:,-1],a["policy"][:,verify.ROUND[-1]]),"Final chronology drift")
    for w in range(9):
        policies = {}
        history = a["training"].sum(axis=1,dtype=np.uint64)
        donors = [src for src in range(9) if src!=w]
        for m in MASKS:
            subset = [d for i,d in enumerate(donors) if (m>>i)&1]
            table = verify.estimate(history[subset].sum(axis=0),len(subset))
            tag = h[w,m-1]
            check(sha(table,"<u2").encode()==tag,"Historical policy drift")
            path = t[w,m-1]
            check(np.array_equal(policies.setdefault(tag,path),path),"Equal fits differ")
        for j in range(2):
            seen = {}
            for key,row in zip(t[w,:,j],p[w,:,j],strict=True):
                check(len(bytes.fromhex(key.decode()))==32 and
                      np.array_equal(seen.setdefault(key,row),row),"Alias price drift")
    check_analysis(p,a["costs"])


def inputs():
    with np.load(DEST/"paths.npz",allow_pickle=False) as f:
        a = {k:f[k] for k in ("training","trace","policy","tags","costs")}
    receipt = json.loads((DEST/"summary.json").read_text())
    check(digest(DEST/"paths.npz")==receipt["evidence"]["paths.npz"],"Changed primary archive")
    return a


def jobs(a,files):
    data,info = extended.verify_inputs(screen.OFFSETS)
    check(json.loads(json.dumps(info))==json.loads((DEST/"summary.json").read_text())["continuation"],
          "Input drift")
    history = a["training"].sum(axis=1,dtype=np.uint64)
    i,j = screen.OFFSETS
    return [(w,home.version(files),np.delete(history,w,axis=0),screen.bits(buf[i:j]),screen.bits(buf[j:j+200]))
            for w,buf in enumerate(data)]


def cell(job):
    w,version,donors,support,query = job
    key = [version,w]
    path = ROOT/f"{w:02}.npz"
    if path.exists():
        return *load_cell(path,key),True
    start,used = time.monotonic(),cpu()
    result = sample(donors,support,query)
    info = dict(key=key,sha256=arrays_digest(result.values()),
                cpu_s=cpu()-used,elapsed_s=time.monotonic()-start)
    tmp = path.with_suffix(".tmp")
    with tmp.open("wb") as f:
        np.savez_compressed(f,**result,receipt=json.dumps(info))
        f.flush()
        os.fsync(f.fileno())
    tmp.replace(path)
    print("Verified donor subsets",w,flush=True)
    return *load_cell(path,key),False


def run():
    with lock():
        signal.signal(signal.SIGTERM,interrupt)
        start,used = time.monotonic(),cpu()
        check(not RECEIPT.exists(),"Completed source intervention")
        ROOT.mkdir(exist_ok=True)
        pinned = pin()
        a = inputs()
        work = jobs(a,pinned)
        with multiprocessing.get_context("fork").Pool(3,initializer=worker_start) as pool:
            records = pool.map(cell,work,chunksize=1)
            pool.close()
            pool.join()
        x = home.stack([row for row,_,_ in records])
        validate(x,a)
        check(pin()==pinned,"Changed sources")
        tmp = ARCHIVE.with_suffix(".tmp")
        with tmp.open("wb") as f:
            np.savez_compressed(f,**x)
        tmp.replace(ARCHIVE)
        doc = dict(files=pinned,sha256=digest(ARCHIVE),numpy=np.__version__,
                   work=[info for _,info,_ in records],reused=[w for w,(_,_,r) in enumerate(records) if r],
                   elapsed_s=time.monotonic()-start,cpu_s=cpu()-used+sum(i["cpu_s"] for _,i,r in records if r))
        tmp = RECEIPT.with_suffix(".tmp")
        tmp.write_text(json.dumps(doc,indent=2,allow_nan=False)+"\n")
        tmp.replace(RECEIPT)


def audit(private=False):
    a = inputs()
    d = json.loads(RECEIPT.read_text())
    check(d["files"]==pin() and digest(ARCHIVE)==d["sha256"] and len(d["work"])==9 and
          d["reused"]==sorted(set(d["reused"])&set(range(9))),"Changed input or receipt")
    with np.load(ARCHIVE,allow_pickle=False) as f:
        x = dict(f)
    validate(x,a)
    if private:
        work = jobs(a,d["files"])
        with multiprocessing.get_context("fork").Pool(3,initializer=worker_start) as pool:
            replayed = pool.starmap(sample,[entry[2:] for entry in work],chunksize=1)
            pool.close()
            pool.join()
    for w,receipt in enumerate(d["work"]):
        key = [home.version(d["files"]),w]
        check(receipt["key"]==key and receipt["sha256"]==arrays_digest(r[w] for r in x.values()),
              "Receipt mismatch")
        if private:
            _,r = load_cell(ROOT/f"{w:02}.npz",key)
            check(r==receipt,"Private receipt drift")
            fresh = replayed[w]
            check(all(np.array_equal(v,x[k][w]) for k,v in fresh.items()),"Reproduction drift")
    check(all(0<row[k]<float("inf") for row in [d,*d["work"]] for k in ("elapsed_s","cpu_s")),
          "Invalid timing")
    return d,a,x


if __name__=="__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    flags = cli.add_mutually_exclusive_group()
    flags.add_argument("--run",action="store_true")
    flags.add_argument("--private",action="store_true")
    args = cli.parse_args()
    if args.run:
        run()
    else:
        d,a,x = audit(args.private)
        text = source_report.render(d,x["price"],x["policy"],x["tags"],a["costs"])
        write(DEST/"SOURCES.md",text)
        print(text.splitlines()[2])
