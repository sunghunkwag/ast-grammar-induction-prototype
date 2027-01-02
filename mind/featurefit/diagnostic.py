"""Independently reconstruct every new price and test the limits of transfer."""
import argparse
from hashlib import sha256
import json
import multiprocessing
import os
from pathlib import Path
import signal
import time

import numpy as np
import scipy

from compare import cpu,digest,lock
from featurefit import consensus,direct,envelope,screen,verify
from hiring.controls import check
from hiring.run import interrupt,worker_start
from innovation.screen import arrays_digest
from interleave.mix import mixture
from judge import extended,home,featurefit
from judge.cycle import LOSS
from merging.matching import load_cell
from renewal.report import write
from ridge.direct import posterior

ROOT = screen.ROOT/"diagnostic"
DEST = screen.DEST
ARCHIVE = DEST/"diagnostic.npz"
RECEIPT = DEST/"diagnostic.json"
FILES = ("featurefit/SCREEN.md","featurefit/CONSENSUS.md","featurefit/diagnostic.py",
         "featurefit/consensus.py","featurefit/envelope.py","featurefit/direct.py","featurefit/analysis.py",
         "featurefit/screen.py","featurefit/verify.py","judge/featurefit.py","judge/home.py","judge/cycle.py",
         "judge/referee.py","judge/extended.py","interleave/mix.py","merging/matching.py",
         "specialize/score.py","ridge/direct.py","tests/test_featurefit_diagnostic.py",
         "tests/test_featurefit_envelope.py","tests/test_featurefit_consensus.py",
         "tests/test_featurefit_screen.py","tests/test_featurefit_direct.py",
         "featurefit/results/paths.npz","featurefit/results/summary.json")
KEEP = [verify.SUBSETS.index(i) for i in (3,15,63,255,12,48,192)]
SCALE = 1<<20
TARIFF = np.floor(LOSS[1:]*SCALE+.5).astype(np.int64)


def pin():
    return {p:digest(Path(p)) for p in FILES}


def tag(a,dtype="<u2"):
    return sha256(np.asarray(a,dtype=dtype).tobytes()).hexdigest().encode()


def hashes(q):
    return np.asarray([tag(v) for v in q.T],dtype="S64")


def mix(y,bank):
    return np.stack([mixture(y,np.ascontiguousarray(m)) for m in bank.transpose(1,0,2)],axis=1)


def replay(y,engine,initial,n):
    pieces = [initial[:256]]
    ids = []
    for t in range(256,len(y),256):
        m,_ = engine.fit(y[:t].copy(),steps=n,warmup=t//4)
        ids.append(tag(m,"<i2"))
        stop = min(t+256,len(y))
        pieces.append(engine.members(y[:stop],m[None])[t:stop])
    members = np.concatenate(pieces)
    check(members.shape==(len(y),1,16),"Scratch coverage")
    return mix(y,members)[:,0],np.array(ids,dtype="S64")


def recipient(y,j,ref,engine):
    laws = ref["laws"]
    chosen = [*range(8),verify.ROUND[-1]] if j else list(range(8))
    # Check direct and production state copies on the identical causal prefixes.
    prim = engine.members(y,laws[chosen],wake=648)
    observed = np.stack([hashes(m) for m in prim.transpose(1,0,2)])
    check(np.array_equal(observed,ref["members"][j]),"Changed private trajectory")
    foreign = mix(y,prim)
    checks = posterior(y,prim,foreign)
    if j:
        bank = engine.members(y,laws[:136])
        grid = mix(y,bank)
        check(np.array_equal(grid[:,chosen],foreign) and
              np.array_equal(hashes(grid),ref["tags"]) and
              np.array_equal(home.price(y,grid),ref["prices"]),"Acquisition refit drift")
        ceiling = envelope.measure(y,grid[:,:135].astype(np.int32))
    else:
        ceiling = None
    random = engine.members(y,np.rint(engine.initial()*4096).astype(np.int16)[None])
    cold = mix(y,random)[:,0]
    raw = mix(y,engine.members(y,laws[:1],mode="raw"))[:,0]
    local = mix(y,engine.members(y,laws[135:136]))[:,0]
    repeat,trained = replay(y,engine,random,8)
    online,live = replay(y,engine,random,1)
    check(np.array_equal(np.stack((trained,live)),ref["replay_tags"][j]),"Different prefix training")
    stop = mix(y,engine.members(y,laws[136:]))
    if j:
        check(tag(stop[:,-1])==ref["last_tag"] and
              np.array_equal(home.price(y,stop[:,-1:])[0],ref["last"]),"Final Detached drift")
    ablated = [mix(y,engine.members(y,laws[:8],mode=mode))
               for mode in ("displaced","no_prefix","no_past","linear","no_update","permuted")]
    for p in range(8):
        counterfactuals = [q[:,p] for q in ablated]
        q = np.column_stack((raw,cold,local,repeat,foreign[:,p],counterfactuals[0],stop[:,p],
                             *counterfactuals[1:],online))
        check(np.array_equal(hashes(q),ref["hashes"][p,j]) and
              np.array_equal(home.price(y,q),ref["costs"][p,j]),"Changed control price or forecast")
    return checks,ceiling


def history(y,models,engine):
    """Score all words and tails at once per historical segment after a fresh start."""
    q = mix(y,engine.members(y,models))
    paid = np.where(y[:,None],q,65536-q)
    check(paid.min()>=512 and paid.max()<=65024,"Historical price range")
    return TARIFF[paid-1].sum(axis=0)


def remember(segments,models,engine):
    check([len(group) for group in segments]==[16,2,2],"Incorrect retention coverage")
    prices = np.zeros((7,3,16),dtype=np.int64)
    for k,group in enumerate(segments):
        for i,y in enumerate(group):
            check(len(y)==1024,"Short retention segment")
            prices[:,k,i] = history(y,models,engine)
    return prices


def sample(support,query,ref,alternate=False):
    engine = featurefit if alternate else direct
    ns,_ = recipient(support,0,ref,engine)
    nq,grid = recipient(query,1,ref,engine)
    selected = ref["laws"][KEEP]
    prices = remember(ref["segments"],selected,engine)
    votes = consensus.measure(query,ref["training"],ref["w"],engine)
    check(all(k.startswith("vote_") for k in votes),"Unexpected consensus keys")
    return dict(checked=np.array([ns,nq]),retention=prices,
                retention_tags=np.array([tag(m,"<i2") for m in selected],dtype="S64"),
                envelope=grid,**votes)


def validate(x,a):
    check(set(k for k in x if not k.startswith("vote_"))==
          {"checked","retention","retention_tags","envelope"},"Diagnostic inventory")
    check(x["checked"].shape==(9,2) and x["checked"].dtype==np.int64 and
          (x["checked"]==[12800,14400]).all(),"Posterior check count")
    prices = x["retention"]
    check(x["retention_tags"].dtype==np.dtype("S64") and
          np.array_equal(x["retention_tags"],a["policy"][:,KEEP]),"Historical matrix identity")
    check(prices.shape==(9,7,3,16) and prices.dtype==np.int64 and (prices>=0).all() and
          (prices[:,:,0]>0).all() and (prices[:,:,1:,:2]>0).all() and
          not prices[:,:,1:,2:].any() and (prices<=1024*7*SCALE).all(),"Historical price drift")
    envelope.validate(x,a)
    consensus.validate(x,a)


def expected(a,w,inputs):
    def segment(d,j):
        return screen.bits(inputs[d][128*j:128*(j+1)])
    history = [[segment(d,j) for d in range(9) if d!=w for j in (0,1)],
               [segment(w,j) for j in (0,1)],[segment(w,j) for j in (6,7)]]
    return dict(laws=verify.refits(a,w),training=a["training"],w=w,segments=history,
                members=(a["support_member_tags"][w],a["member_tags"][w]),
                replay_tags=a["replay_tags"][w],last=a["final_detached"][w],
                last_tag=a["final_detached_tags"][w],tags=a["tags"][w],prices=a["trace"][w],
                hashes=a["hashes"][:8,w,:,242:],costs=a["costs"][:8,w,:,242:])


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
    return [(w,home.version(files),screen.bits(buf[i:j]),screen.bits(buf[j:j+200]),expected(a,w,inputs))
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
            replayed = pool.starmap(sample,[(*entry[2:],True) for entry in work],chunksize=1)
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
        from featurefit import analysis
        d,a,x = audit(args.private)
        for name,report in analysis.reports(d,a,x).items():
            write(DEST/name,report)
            print(report.splitlines()[2])
