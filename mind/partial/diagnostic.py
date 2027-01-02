"""Reproduce the partial-change study, test what transferred and bound possible repairs."""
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
from judge import extended,home
from merging.matching import load_cell
from partial import capacity,replay,screen,events,verify
from renewal.report import write

ROOT = screen.ROOT/"diagnostic"
DEST = screen.DEST
ARCHIVE = DEST/"diagnostic.npz"
RECEIPT = DEST/"diagnostic.json"
FILES = ("partial/SCREEN.md","partial/CAPACITY.md","spectrum/capacity.py",
         "partial/diagnostic.py","partial/capacity.py","partial/events.py","partial/replay.py","partial/analysis.py",
         "partial/screen.py","partial/verify.py","judge/partial.py","judge/home.py","judge/cycle.py",
         "judge/referee.py","judge/extended.py","interleave/mix.py","merging/matching.py",
         "tests/test_partial_agreement.py","tests/test_partial_diagnostic.py","tests/test_partial_replay.py",
         "partial/results/paths.npz","partial/results/summary.json")
FITS = [*range(8),verify.ROUND[-1]]


def pin():
    return {p:digest(Path(p)) for p in FILES}


def hashes(q):
    return np.array([sha(col,"<u2") for col in q.T],dtype="S64")


def independent(y,laws,member_hashes,tags,prices):
    r = replay.replay(y,laws)
    observed = np.stack([hashes(row) for row in r["members"].transpose(1,0,2)])
    check(np.array_equal(observed,member_hashes) and np.array_equal(hashes(r["codes"]),tags)
          and np.array_equal(home.price(y,r["codes"]),prices),"Independent replay drift")
    return r


def expected(a,w):
    laws = verify.refits(a,w)
    return dict(tables=laws[FITS],local=laws[135],panels=np.stack([screen.panel(laws,i) for i in range(8)]),
                final=laws[-1],final_tag=a["final_no_disagreement_tags"][w],final_price=a["final_no_disagreement"][w],support_tags=a["support_member_tags"][w],
                query_tags=a["member_tags"][w],tags=a["tags"][w,FITS],prices=a["trace"][w,FITS],
                hashes=a["hashes"][:8,w,:,216:],costs=a["costs"][:8,w,:,216:])


def sample(support,query,ref):
    laws = ref["tables"]
    earlier = independent(support,laws[:8],ref["support_tags"],ref["hashes"][:,0,4],ref["costs"][:,0,4])
    r = independent(query,laws,ref["query_tags"],ref["tags"],ref["prices"])
    checked = replay.posterior(query,r["members"],r["codes"])
    support_prices = np.stack([home.price(support,row)[:,2]
                               for row in earlier["members"].transpose(1,0,2)])
    widths = support_prices.argmin(axis=1)+2
    # Replay the last ablation from the independent change history.
    final = replay.replay(query,ref["final"][None])["codes"][:,0]
    check(sha(final,"<u2").encode()==ref["final_tag"] and
          np.array_equal(home.price(query,final[:,None])[0],ref["final_price"]),"Final ablation drift")
    detail = []
    for y,j in ((support,0),(query,1)):
        cache = replay.prepare(y)
        for p,width in enumerate(widths.tolist()):
            bank = replay.controls(y,ref["panels"][p],ref["local"],cache=cache)
            mixed = np.column_stack([mixture(y,np.ascontiguousarray(q)) for q in bank.transpose(1,0,2)])
            check(np.array_equal(bank[:,4],(r if j else earlier)["members"][:,p]) and
                  np.array_equal(hashes(mixed),ref["hashes"][p,j]) and
                  np.array_equal(home.price(y,mixed),ref["costs"][p,j]),"Control replay drift")
            if j:
                counts,prices,tail = events.attribution(y,width,bank[:,:,width-2])
                detail.append(dict(counts=counts,prices=prices,tail=tail,
                                   width_price=home.price(y,bank[:,:,width-2])[:,2]))
    grid,free = capacity.measure(query,r)
    return dict(support=support_prices,widths=widths,**home.stack(detail),
                grid=grid,free=free,checked=np.array([checked],dtype=np.int64))


def validate(x,a):
    layout = dict(support=((9,8,16),np.float64),widths=((9,8),np.int64),
                  counts=((9,8,2,2,2),np.int64),prices=((9,8,2,2,2,13),np.float64),
                  tail=((9,8,13),np.float64),width_price=((9,8,13),np.float64),
                  grid=((9,16,3,36,17),np.int64),free=((9,16),np.int64),checked=((9,1),np.int64))
    check(set(x)==set(layout),"Diagnostic evidence inventory")
    for key,(shape,kind) in layout.items():
        v = x[key]
        check(v.shape==shape and v.dtype==kind and np.isfinite(v).all() and (v>=0).all(),
              f"Invalid {key}")
    widths = x["widths"]
    check(np.array_equal(x["support"].argmin(axis=2)+2,widths)
          and (x["checked"]==1600*9).all() and (x["support"]>0).all(),"Wrong widths or posterior count")
    periods = x["counts"].sum(axis=(3,4))
    check(np.array_equal(periods[...,0],200//widths) and
          np.array_equal(periods.sum(axis=2),1600//widths) and
          (x["counts"][:,:,0,0,0]>0).all(),"Coverage drift")
    v = x["prices"]
    check(np.array_equal(v>0,np.broadcast_to(x["counts"][...,None]>0,v.shape))
          and (v<=x["counts"][...,None]*widths[:,:,None,None,None,None]*11).all(),
          "Invalid component prices")
    tail = (1600%widths)[...,None]
    check((x["tail"]<=tail*11).all() and
          np.array_equal(x["tail"]>0,np.broadcast_to(tail>0,x["tail"].shape)) and
          np.allclose(v.sum(axis=(2,3,4))+x["tail"],x["width_price"],atol=1e-8,rtol=0),
          "Unbalanced word and tail prices")
    # Check historical actions against aggregate grid costs at the selected width.
    for w in range(9):
        laws = verify.refits(a,w)
        for j,width in enumerate(widths[w]):
            k = width-2
            totals = x["grid"][w,k].sum(axis=0)
            for action,idx in ((0,0),(8,3),(16,12),(laws[j,k],4),(laws[135,k],2),
                               (laws[140+j,k],6),(laws[148+j,k],7),(laws[156+j,k],8)):
                exact = totals[np.arange(36),action].sum()/capacity.S
                check(abs(exact-x["width_price"][w,j,idx])<1e-7,"Context grid drift")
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
        from partial import analysis
        d,a,x = audit(args.private)
        for name,report in analysis.reports(d,a,x).items():
            write(DEST/name,report)
            print(report.splitlines()[2])
