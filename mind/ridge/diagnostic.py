"""Check the private regressions and bound possible revisions on the replayed pair."""
import argparse
import json
import multiprocessing
import os
from pathlib import Path
import signal
import time

import numpy as np
import scipy

from compare import cpu,digest,lock
from hiring.controls import check
from hiring.run import interrupt,worker_start
from innovation.screen import arrays_digest,sha
from interleave.mix import mixture
from judge import extended,home,ridge
from judge.cycle import LOSS
from merging.matching import load_cell
from ridge import capacity,direct,screen,verify
from renewal.report import write

ROOT = screen.ROOT/"diagnostic"
DEST = screen.DEST
ARCHIVE = DEST/"diagnostic.npz"
RECEIPT = DEST/"diagnostic.json"
FILES = ("ridge/SCREEN.md","ridge/REPLAY.md","partial/CAPACITY.md","spectrum/capacity.py",
         "ridge/diagnostic.py","ridge/capacity.py","ridge/direct.py","ridge/analysis.py",
         "ridge/screen.py","ridge/verify.py","judge/ridge.py","judge/home.py","judge/cycle.py",
         "judge/referee.py","judge/extended.py","interleave/mix.py","merging/matching.py",
         "tests/test_ridge_agreement.py","tests/test_ridge_diagnostic.py","tests/test_ridge_direct.py",
         "tests/test_ridge_capacity.py","ridge/results/paths.npz","ridge/results/summary.json")
FITS = [*range(8),verify.ROUND[-1]]


def pin():
    return {p:digest(Path(p)) for p in FILES}


def hashes(q):
    return np.array([sha(col,"<u2") for col in q.T],dtype="S64")


def attribution(y,w,bank):
    """Label complete words by last bit after prediction. Keep tail prices separate."""
    check(2<=w<=17 and bank.shape==(len(y),13) and bank.dtype.kind in "iu" and
          bank.min()>=512 and bank.max()<=65024,"Invalid event forecasts")
    prices = LOSS[np.where(y[:,None],bank,65536-bank)]
    seen = set()
    counts = np.zeros((2,2),dtype=np.int64)
    costs = np.zeros((2,2,13))
    stop = 0
    for end in range(w,len(y)+1,w):
        word = sum(int(v)<<j for j,v in enumerate(y[stop:end][::-1]))
        key = int(end>200),int(word in seen)
        counts[key] += 1
        costs[key] += prices[stop:end].sum(axis=0)
        seen.add(word)
        stop = end
    return counts,costs,prices[stop:].sum(axis=0)


def inner(y,q,uniform):
    """Check the position mixtures with exact unnormalized integer likelihoods."""
    check(q.shape==(len(y),16,17) and uniform.shape==(len(y),16) and
          all(c.dtype.kind in "iu" and c.min()>=512 and c.max()<=65024 for c in (q,uniform)),
          "Code range drift")
    for i,w in enumerate(range(2,18)):
        for j in range(w):
            mass = [1]*17
            rows = q[j::w,i].tolist()
            for bit,row,out in zip(y[j::w],rows,uniform[j::w,i].tolist(),strict=True):
                total = sum(mass)
                right = [v*x for v,x in zip(mass,row,strict=True)]
                check(abs(sum(right)-out*total)<=total,"Inner posterior drift")
                mass = right if bit else [(v<<16)-r for v,r in zip(mass,right,strict=True)]
    return uniform.size


def expected(a,w):
    laws = verify.refits(a,w)
    return dict(tables=laws[FITS],local=laws[135],panels=np.stack([screen.panel(laws,i) for i in range(8)]),
                final=laws[-1],final_tag=a["final_shared_tags"][w],final_price=a["final_shared"][w],
                support_tags=a["support_member_tags"][w],query_tags=a["member_tags"][w],
                tags=a["tags"][w,FITS],prices=a["trace"][w,FITS],
                hashes=a["hashes"][:8,w,:,229:],costs=a["costs"][:8,w,:,229:])


def independent(y,q,laws,member_hashes,tags,prices):
    r = direct.replay(y,laws,bank=q)
    observed = np.stack([hashes(row) for row in r["members"].transpose(1,0,2)])
    check(np.array_equal(observed,member_hashes) and np.array_equal(hashes(r["codes"]),tags)
          and np.array_equal(home.price(y,r["codes"]),prices),"Independent replay drift")
    return r


def sample(support,query,ref):
    detail,drift = [],[]
    checked = np.zeros(4,dtype=np.int64)
    for j,y in enumerate((support,query)):
        q,m = direct.normal(y)
        codes,means = ridge.normal(y,wake=648)
        drift.append(float(np.abs(m-means).max()))
        check(drift[-1]<1.e-8 and np.array_equal(q,codes),"Forecast disagreement")
        if not j:
            r = independent(y,q,ref["tables"][:8],ref["support_tags"],
                            ref["hashes"][:,0,4],ref["costs"][:,0,4])
            support_prices = np.stack([home.price(y,row)[:,2]
                                       for row in r["members"].transpose(1,0,2)])
            widths = support_prices.argmin(axis=1)+2
        else:
            r = independent(y,q,ref["tables"],ref["query_tags"],ref["tags"],ref["prices"])
            final = direct.replay(y,ref["final"][None],bank=q)["codes"][:,0]
            check(sha(final,"<u2").encode()==ref["final_tag"] and
                  np.array_equal(home.price(y,final[:,None])[0],ref["final_price"]),"Final ablation drift")
        checked[1-j] = direct.posterior(y,r["members"],r["codes"])
        check(r["codes"].min()>=512 and r["codes"].max()<=65024,"Ridge range drift")
        cache = direct.prepare(y,q)
        checked[2] += inner(y,q,cache[2][1])
        for p,width in enumerate(widths.tolist()):
            bank = direct.controls(y,ref["panels"][p],ref["local"],cache=cache)
            mixed = np.column_stack([mixture(y,np.ascontiguousarray(path)) for path in bank.transpose(1,0,2)])
            check(np.array_equal(bank[:,4],r["members"][:,p]) and
                  np.array_equal(hashes(mixed),ref["hashes"][p,j]) and
                  np.array_equal(home.price(y,mixed),ref["costs"][p,j]),"Control replay drift")
            if p==0:
                check(mixed[:,3].min()>=512 and mixed[:,3].max()<=65024,"Uniform range drift")
                checked[3] += direct.posterior(y,bank[:,3:4],mixed[:,3:4])
            if j:
                counts,prices,tail = attribution(y,width,bank[:,:,width-2])
                detail.append(dict(counts=counts,prices=prices,tail=tail,
                                   width_price=home.price(y,bank[:,:,width-2])[:,2]))
    grid,free = capacity.measure(query,q)
    return dict(support=support_prices,widths=widths,**home.stack(detail),
                grid=grid,free=free,checked=checked,drift=np.array(drift))


def validate(x,a):
    layout = dict(support=((9,8,16),np.float64),widths=((9,8),np.int64),
                  counts=((9,8,2,2),np.int64),prices=((9,8,2,2,13),np.float64),
                  tail=((9,8,13),np.float64),width_price=((9,8,13),np.float64),
                  grid=((9,152,3,17),np.int64),free=((9,16),np.int64),
                  checked=((9,4),np.int64),drift=((9,2),np.float64))
    check(set(x)==set(layout),"Diagnostic evidence inventory")
    for key,(shape,kind) in layout.items():
        v = x[key]
        check(v.shape==shape and v.dtype==kind and np.isfinite(v).all() and (v>=0).all(),
              f"Invalid {key}")
    widths = x["widths"]
    check(np.array_equal(x["support"].argmin(axis=2)+2,widths) and
          np.all(x["checked"]==[14400,12800,51200,3200]) and (x["drift"]<1e-8).all()
          and (x["support"]>0).all(),"Wrong widths, drift or posterior count")
    periods = x["counts"].sum(axis=3)
    check(np.array_equal(periods[...,0],200//widths) and
          np.array_equal(periods.sum(axis=2),1600//widths) and
          (x["counts"][:,:,0,0]>0).all() and
          (x["counts"][:,:,:,0].sum(axis=2)<=2**widths).all(),"Coverage drift")
    v = x["prices"]
    check(np.array_equal(v>0,np.broadcast_to(x["counts"][...,None]>0,v.shape))
          and (v<=x["counts"][...,None]*widths[:,:,None,None,None]*7).all(),
          "Invalid component prices")
    tail = (1600%widths)[...,None]
    check((x["tail"]<=tail*7).all() and
          np.array_equal(x["tail"]>0,np.broadcast_to(tail>0,x["tail"].shape)) and
          np.allclose(v.sum(axis=(2,3))+x["tail"],x["width_price"],atol=1e-8,rtol=0),
          "Unbalanced word and tail prices")
    for w in range(9):
        laws = verify.refits(a,w)
        for j,width in enumerate(widths[w]):
            start = width*(width-1)//2-1
            block = slice(start,start+width)
            totals = x["grid"][w,block].sum(axis=1)
            for action,idx in ((0,0),(laws[135,block],2),(laws[j,block],4),(laws[140+j,block],10)):
                exact = totals[np.arange(width),action].sum()/capacity.S
                check(abs(exact-x["width_price"][w,j,idx])<1e-7,"Position grid drift")
    lower = capacity.floors(x["grid"],x["free"])[:,:,0].min(axis=1)/capacity.S
    check(np.all(lower*219/220-.038<=a["trace"][:,:,2].min(axis=1)),"Observed price below bound")


def cell(job):
    w,version,support,query,ref = job
    key = [version,w]
    path = ROOT/f"{w:02}.npz"
    if path.exists():
        return *load_cell(path,key),True
    start,used = time.monotonic(),cpu()
    result = sample(support,query,ref)
    info = dict(key=key,sha256=arrays_digest(result.values()),
                cpu_s=cpu()-used,elapsed_s=time.monotonic()-start)
    tmp = path.with_suffix(".tmp")
    with tmp.open("wb") as f:
        np.savez_compressed(f,**result,receipt=json.dumps(info))
        f.flush()
        os.fsync(f.fileno())
    tmp.replace(path)
    print("Verified support and query replay",w,flush=True)
    return *load_cell(path,key),False


def jobs(a,files):
    inputs,info = extended.verify_inputs(screen.OFFSETS)
    check(json.loads(json.dumps(info))==json.loads((DEST/"summary.json").read_text())["continuation"],
          "Changed continuation")
    i,j = screen.OFFSETS
    return [(w,home.version(files),screen.bits(buf[i:j]),screen.bits(buf[j:j+200]),expected(a,w))
            for w,buf in enumerate(inputs)]


def inputs():
    verify.verify(False)
    with np.load(DEST/"paths.npz",allow_pickle=False) as archive:
        return dict(archive)


def run():
    with lock():
        signal.signal(signal.SIGTERM,interrupt)
        start,used = time.monotonic(),cpu()
        check(not RECEIPT.exists(),"Completed diagnostic")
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
        doc = dict(files=pinned,sha256=digest(ARCHIVE),numpy=np.__version__,scipy=scipy.__version__,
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
        from ridge import analysis
        d,a,x = audit(args.private)
        for name,report in analysis.reports(d,a,x).items():
            write(DEST/name,report)
            print(report.splitlines()[2])
