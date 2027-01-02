"""Reproduce the event study, test what transferred and bound possible repairs."""
import argparse
import json
import multiprocessing
import os
from pathlib import Path
import signal
import time

import numpy as np

from compare import cpu,digest,lock
from hiring.controls import check
from hiring.run import interrupt,worker_start
from innovation.screen import arrays_digest,sha
from interleave.mix import mixture
from judge import extended,home,novelty
from merging.matching import load_cell
from novelty import capacity,replay,screen,timing,verify
from renewal.report import write

ROOT = screen.ROOT/"diagnostic"
DEST = screen.DEST
ARCHIVE = DEST/"diagnostic.npz"
RECEIPT = DEST/"diagnostic.json"
FILES = ("novelty/SCREEN.md","novelty/CAPACITY.md","novelty/TIMING.md","novelty/diagnostic.py",
         "novelty/capacity.py","novelty/timing.py","novelty/replay.py","novelty/analysis.py",
         "novelty/screen.py","novelty/verify.py","judge/novelty.py","judge/home.py",
         "judge/referee.py","judge/extended.py","interleave/mix.py","merging/matching.py",
         "tests/test_novelty_capacity.py","tests/test_novelty_diagnostic.py",
         "tests/test_novelty_timing.py","tests/test_novelty_replay.py",
         "novelty/results/paths.npz","novelty/results/summary.json")
FITS = [*range(8),verify.ROUND[-1]]
# Event rules, private online, historical local, prefix, private root, private returns.
COLUMNS = [4,1,2,0,6,7]


def pin():
    return {p:digest(Path(p)) for p in FILES}


def posterior(y,members,codes):
    """Verify the one-unit condition by integer ratios of prefix likelihoods."""
    check(members.shape==(*codes.shape,16) and len(codes)==len(y),"Invalid mixture dimensions")
    for m,q in zip(members.transpose(1,0,2),codes.T,strict=True):
        mass = [1]*16
        for bit,row,code in zip(y.tolist(),m.tolist(),q.tolist(),strict=True):
            before = sum(mass)
            mass = [x*(v if bit else 65536-v) for x,v in zip(mass,row,strict=True)]
            check(abs(sum(mass)-before*(code if bit else 65536-code))<=before,
                  "Mixture error exceeds one wire unit")
    return codes.size


def hashes(q):
    return np.array([sha(col,"<u2") for col in q.T],dtype="S64")


def independent(y,laws,member_hashes,tags,prices):
    r = replay.replay(y,laws)
    observed = np.stack([hashes(row) for row in r["members"].transpose(1,0,2)])
    check(np.array_equal(observed,member_hashes) and np.array_equal(hashes(r["codes"]),tags)
          and np.array_equal(home.price(y,r["codes"]),prices),"Independent replay drift")
    check(np.array_equal(r["counts"],replay.counts(y)),"Count drift")
    return r


def pieces(y,q,events,width):
    """Use every bit of each complete group, excluding the incomplete tail."""
    n = len(y)//width
    event = events[:n]
    check(len(event)==n and ((event>=0)&(event<5)).all(),"Missing event label")
    costs = home.LOSS[np.where(y[:,None],q,65536-q)][:n*width].reshape(n,width,-1)
    masks = (event==0,event>0)
    return np.array([m.sum() for m in masks]),np.stack([costs[m].sum(axis=(0,1)) for m in masks])


def expected(a,w):
    laws = verify.refits(a,w)
    return dict(tables=laws[FITS],local=laws[135],support_tags=a["support_member_tags"][w],
                query_tags=a["member_tags"][w],tags=a["tags"][w,FITS],prices=a["trace"][w,FITS],
                hashes=a["hashes"][:8,w,:,157:],costs=a["costs"][:8,w,:,157:])


def sample(support,query,ref):
    laws = ref["tables"]
    earlier = independent(support,laws[:8],ref["support_tags"],ref["hashes"][:,0,4],ref["costs"][:,0,4])
    r = independent(query,laws,ref["query_tags"],ref["tags"],ref["prices"])
    checked = posterior(query,r["members"],r["codes"])
    support_prices = np.stack([home.price(support,row)[:,2]
                               for row in earlier["members"].transpose(1,0,2)])
    widths = support_prices.argmin(axis=1)+2
    f = novelty.features(query)
    cache = novelty.fixed(f)
    spans,prices,nodes = [],[],[]
    for p,width in enumerate(widths.tolist()):
        k = width-2
        bank = novelty.control_members(f,laws[p],ref["local"],p+1,cache=cache)
        mixed = np.column_stack([mixture(query,np.ascontiguousarray(q)) for q in bank.transpose(1,0,2)])
        check(np.array_equal(bank[:,4],r["members"][:,p]) and
              np.array_equal(hashes(mixed),ref["hashes"][p,1]) and
              np.array_equal(home.price(query,mixed),ref["costs"][p,1]),"Control replay drift")
        group = r["groups"][k]
        count,cost = pieces(query,bank[:,COLUMNS,k],group[0],width)
        spans.append(count)
        prices.append(cost)
        nodes.append(timing.trials(group,laws[p,k],ref["local"][k]))
    proof = np.array([arrays_digest(g) for g in r["groups"]],dtype="S64")
    return dict(support=support_prices,widths=widths,counts=np.stack(spans),prices=np.stack(prices),
                nodes=np.stack(nodes),bounds=capacity.floors(r["groups"],laws[:8]),proof=proof,
                checked=np.array([checked],dtype=np.int64))


def validate(x,a):
    layout = dict(support=((9,8,16),np.float64),widths=((9,8),np.int64),
                  counts=((9,8,2),np.int64),prices=((9,8,2,6),np.float64),
                  nodes=((9,8,4,9),np.float64),bounds=((9,8,16,3,2),np.int64),
                  proof=((9,16),"S64"),checked=((9,1),np.int64))
    check(set(x)==set(layout),"Archive fields")
    for k,(shape,dtype) in layout.items():
        check(x[k].shape==shape and x[k].dtype==dtype,"Changed layout")
        if k=="proof":
            check(all(len(bytes.fromhex(t.decode()))==32 for t in x[k].flat),"Invalid proof digest")
        else:
            check(np.isfinite(x[k]).all() and (x[k]>=0).all(),"Negative or invalid data")
    widths = x["widths"]
    check(np.array_equal(x["support"].argmin(axis=2)+2,widths) and (x["support"]>0).all()
          and (x["support"]<=25600).all(),"Support choice drift")
    check(np.array_equal(x["counts"].sum(axis=2),1600//widths) and (x["counts"][:,:,0]>0).all()
          and np.all(x["prices"]<=16*widths[:,:,None,None]*x["counts"][...,None])
          and np.all((x["prices"]==0)==(x["counts"][...,None]==0)),"Coverage drift")
    timing.validate(x["nodes"])
    check((x["nodes"][...,0]<=1600//widths[...,None]).all() and
          np.all(x["checked"]==14400),"Missing trials")
    bounds = x["bounds"]
    check(np.array_equal(bounds[:,:1,:,[0,2]].repeat(8,axis=1),bounds[:,:,:,[0,2]]) and
          np.all(bounds[...,1]<=bounds[...,0]) and
          np.all(bounds[:,:,:,0,:]<=bounds[:,:,:,1,:]+1),"Ceiling ordering drift")
    observed = a["costs"][:,:,1,161,2].T[:,:8]
    check(np.all(bounds[...,1].min(axis=2)<=observed[...,None]*1e6),"Actual path beats ceiling")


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
    inputs,_ = extended.verify_inputs(screen.OFFSETS)
    i,j = screen.OFFSETS
    return [(w,home.version(files),screen.bits(buf[i:j]),screen.bits(buf[j:j+200]),expected(a,w))
            for w,buf in enumerate(inputs)]


def inputs(private):
    verify.verify(private)
    with np.load(DEST/"paths.npz",allow_pickle=False) as archive:
        return dict(archive)


def run():
    with lock():
        signal.signal(signal.SIGTERM,interrupt)
        start,used = time.monotonic(),cpu()
        check(not RECEIPT.exists(),"Completed diagnostic")
        ROOT.mkdir(exist_ok=True)
        pinned = pin()
        a = inputs(True)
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
    a = inputs(private)
    d = json.loads(RECEIPT.read_text())
    check(d["files"]==pin() and digest(ARCHIVE)==d["sha256"] and len(d["work"])==9 and
          d["reused"]==sorted(set(d["reused"])&set(range(9))),"Changed input or receipt")
    with np.load(ARCHIVE,allow_pickle=False) as f:
        x = dict(f)
    validate(x,a)
    if private:
        work = jobs(a,d["files"])
    for w,receipt in enumerate(d["work"]):
        key = [home.version(d["files"]),w]
        check(receipt["key"]==key and receipt["sha256"]==arrays_digest(r[w] for r in x.values()),
              "Receipt mismatch")
        if private:
            _,r = load_cell(ROOT/f"{w:02}.npz",key)
            check(r==receipt,"Private receipt drift")
            fresh = sample(*work[w][2:])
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
        from novelty import analysis
        d,a,x = audit(args.private)
        for name,report in analysis.reports(d,a,x).items():
            write(DEST/name,report)
            print(report.splitlines()[2])
