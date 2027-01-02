"""Compare updating one table against mixing separate historical pair forecasts."""
import argparse
import json
from math import isfinite
from pathlib import Path
import signal
import time

import numpy as np

from compare import cpu,digest,lock
from hiring.controls import check
from hiring.run import interrupt
from influence.screen import checkpoint
from innovation.screen import arrays_digest,sha
from interleave.mix import mixture
from judge import extended,home,novelty
from merging.order import DEN,METRICS,objectives,rate,schedules
from novelty import order,screen,verify
from renewal.report import write

ROOT = screen.ROOT/"pool"
DEST = screen.DEST
ARCHIVE = DEST/"pool.npz"
RECEIPT = DEST/"pool.json"
FILES = ("novelty/POOL.md","novelty/pool.py","tests/test_novelty_pool.py",
         "novelty/verify.py","novelty/order.py","novelty/screen.py","judge/novelty.py",
         "judge/extended.py","influence/screen.py","interleave/mix.py","merging/order.py",
         "novelty/results/paths.npz","novelty/results/summary.json","novelty/results/order.json")


def layout():
    seq = schedules()
    combinations = sorted({tuple(sorted(row[:r].tolist())) for row in seq for r in (1,2,3,4)},
                          key=lambda x:(len(x),x))
    ids = {k:i for i,k in enumerate(combinations)}
    indices = np.array([[ids[tuple(sorted(row[:r].tolist()))] for r in (1,2,3,4)] for row in seq])
    grid = np.array([order.SUBSETS.index(int(m)) for m, in combinations[:28]])
    check([sum(len(k)==i for k in combinations) for i in (1,2,3,4)]==[28,210,420,105] and
          np.array_equal(seq[0],[3,12,48,192]),"Schedule inventory drift")
    return combinations,indices,grid


def ideal(costs):
    """The Bayesian sequence probability is the arithmetic mean of path probabilities."""
    low = costs.min(axis=0)
    return low-np.log2(np.exp2(low-costs).mean(axis=0))


def price(y,tables,expected,tags):
    sets,_,_ = layout()
    m = novelty.members(novelty.features(y),tables)
    members = np.column_stack([mixture(y,np.ascontiguousarray(row)) for row in m.transpose(1,0,2)])
    check(np.array_equal([sha(q,"<u2").encode() for q in members.T],tags)
          and np.array_equal(home.price(y,members),expected),"Historical replay drift")
    by_pair = {k[0]:members[:,i] for i,k in enumerate(sets[:28])}
    paths = np.column_stack([mixture(y,np.column_stack([by_pair[p] for p in keys])) for keys in sets])
    check(np.array_equal(members,paths[:,:28]),"Singleton drift")
    return dict(prices=home.price(y,paths))


def collect(a,files,private):
    data,_ = extended.verify_inputs(screen.OFFSETS)
    offset = screen.OFFSETS[1]
    _,_,grid = layout()
    rows,infos,reused = [],[],[]
    for w,buf in enumerate(data):
        path = ROOT/f"{w:02}.npz"
        if path.exists():
            reused.append(w)
        def build():
            y = screen.bits(buf[offset:offset+200])
            return price(y,verify.refits(a,w)[grid],a["trace"][w,grid],a["tags"][w,grid])
        saved = checkpoint(path,[home.version(files),w],None if private else build)
        if private:
            check(np.array_equal(saved["prices"],build()["prices"]),"Private ensemble changed")
        with np.load(path,allow_pickle=False) as f:
            infos.append(json.loads(f["info"].item()))
        rows.append(saved["prices"])
    return np.stack(rows),infos,reused


def describe(merged,mixed,den):
    """Exact integer losses [order,round,home]. Positive contrasts favor pooled counts."""
    def one(c,e,n):
        delta = e[:,:-1]-e[:,1:]
        positive = (delta>0).all(axis=1)
        sustained = positive & (delta[:,1:]>=delta[:,:-1]).all(axis=1)
        advantage = e[:,-1]-c[:,-1]
        def avg(row):
            return rate(row.sum(),den*n*len(row))
        return dict(gains=[avg(d) for d in delta.T],original=[rate(d,den*n) for d in delta[0]],
                    positive=int(positive.sum()),sustained=int(sustained.sum()),
                    endpoints=int((e[:,0]>e[:,-1]).sum()),wins=int((advantage>0).sum()),
                    average=avg(advantage),chronology=rate(advantage[0],den*n),
                    yes=bool(advantage.sum()>0 and advantage[0]>0))
    c,e = merged.sum(axis=2),mixed.sum(axis=2)
    check(np.array_equal(merged[:,0],mixed[:,0]),"First-round mismatch")
    return dict(full=one(c,e,9),
                omissions=[one(c-merged[:,:,w],e-mixed[:,:,w],8) for w in range(9)])


def analyze(a,prices):
    check(prices.shape==(9,763,3) and prices.dtype==np.float64 and
          ((np.diff(prices,axis=2,prepend=0.)>0)&
           (np.diff(prices,axis=2,prepend=0.)<=[3200,9600,12800])).all(),"Invalid ensemble archive")
    sets,ids,grid = layout()
    check(np.array_equal(prices[:,:28],a["trace"][:,grid]),"Wrong starting paths")
    lookup = {t[0]:i for i,t in enumerate(sets[:28])}
    expected = np.stack([ideal(prices[:,[lookup[k] for k in ks]].transpose(1,0,2)) for ks in sets],axis=1)
    joined = np.bitwise_or.accumulate(schedules(),axis=1)
    merged = order.inventory(a)[:,joined]
    mixed = objectives(prices.transpose(1,0,2))[:,ids]
    rows = [describe(c,e,d) for c,e,d in zip(merged,mixed,DEN,strict=True)]
    return dict(rows=rows,robust=all(v["yes"] for r in rows for v in [r["full"],*r["omissions"]]),
                rounding=float(np.abs(prices-expected).max()))


def render(d):
    s = d["result"]
    status = "passed" if s["robust"] else "failed"
    out = ["# Pool old observations or keep the historical fits separate?", "",
           f"The pooled advantage **{status}** the [registered sensitivity test](../POOL.md). "
           "This explanatory control was specified after the original results and uses the same queries.",
           "", "Each pair of historical segments supplies a separate frozen event predictor. "
           "At each round a fresh recipient starts with equal weight on every acquired pair. "
           "It updates these weights using previous wire losses and rounds the mixture at each tick. "
           "The original rule combines historical counts before estimating a single law. "
           "Both receive exactly the same training observations. The ensemble can use four "
           "times the inference and table storage at round four.","",
           "## Round-four savings from merging counts","",
           "Positive values favor pooling, in raw bits per byte. Ranges omit each destination once. "
           "Wins are strict over all 2,520 orders. The criterion requires positive savings for every "
           "objective on the original order and the order average including all omissions.","",
           "| Objective | Original | Omission range | Average | Omission range | Wins |",
           "| --- | ---: | ---: | ---: | ---: | ---: |"]
    for name,row in zip(METRICS,s["rows"],strict=True):
        values = []
        for key in ("chronology","average"):
            om = [v[key] for v in row["omissions"]]
            values.append(f"{row['full'][key]:+.6f} | [{min(om):+.6f}, {max(om):+.6f}]")
        out.append(f"| {name} | "+" | ".join(values)+f" | {row['full']['wins']:,} |")
    out += ["","## Growth of the separate ensemble","",
            "Savings compare adjacent rounds. Positive counts three strict gains. Sustained also "
            "requires each to be at least as large as its predecessor. Endpoint counts orders with "
            "lower final than initial loss. See [pooled growth](ORDER.md) for the matched comparison.","",
            "| Objective | Order | R1 → R2 | R2 → R3 | R3 → R4 | Positive | Sustained | Endpoint |",
            "| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |"]
    for name,row in zip(METRICS,s["rows"],strict=True):
        r = row["full"]
        for key,which in (("original","Original"),("gains","Average")):
            gains = " | ".join(f"{v:+.6f}" for v in r[key])
            freq = " | ".join(f"{r[j]:,}" for j in ("positive","sustained","endpoints"))
            out.append(f"| {name} | {which} | {gains} | "+(freq if key=="gains" else "— | — | —")+" |")
    out += ["",f"All 252 pair paths reproduced their digests and costs. Across 763 partial "
            f"partitions per destination the largest absolute prefix difference between ideal "
            f"likelihood averaging and the actual rounded mixture was {s['rounding']:.8f} bits. "
            "The counts use exact integer comparisons of the saved rounded-path prices. The "
            "schedules share observations and have no interpretation as independent trials.","",
            f"Production used {d['cpu_s']:.2f} CPU seconds in {d['elapsed_s']:.2f} elapsed seconds, "
            "including input verification, 6,451,200 individual width predictions and 10,987,200 "
            "ensemble predictions, with repeated partial partitions computed once. "
            "[Receipt and omissions](pool.json) · [Prices](pool.npz) · [Code](../pool.py)",""]
    return "\n".join(out)


def pin():
    return {p:digest(Path(p)) for p in FILES}


def main(args):
    start,used = time.monotonic(),cpu()
    files = pin()
    verify.verify(args.run or args.private)
    with np.load(DEST/"paths.npz",allow_pickle=False) as archive:
        a = dict(archive)
    if args.run:
        check(not RECEIPT.exists(),"Completed ensemble")
        ROOT.mkdir(exist_ok=True)
        prices,work,reused = collect(a,files,False)
        result = analyze(a,prices)
        tmp = ARCHIVE.with_suffix(".tmp")
        with tmp.open("wb") as f:
            np.savez_compressed(f,prices=prices)
        check(files==pin(),"Source drift")
        tmp.replace(ARCHIVE)
        d = dict(files=files,work=work,reused=reused,result=result,sha256=digest(ARCHIVE),
                 elapsed_s=time.monotonic()-start,cpu_s=cpu()-used+sum(work[w]["cpu_s"] for w in reused))
        tmp = RECEIPT.with_suffix(".tmp")
        tmp.write_text(json.dumps(d,indent=2,allow_nan=False)+"\n")
        tmp.replace(RECEIPT)
    else:
        d = json.loads(RECEIPT.read_text())
        check(d["files"]==files and d["sha256"]==digest(ARCHIVE) and
              d["reused"]==sorted(set(d["reused"])&set(range(9))) and
              all(isfinite(d[k]) and d[k]>0 for k in ("cpu_s","elapsed_s")),"Ensemble receipt drift")
        with np.load(ARCHIVE,allow_pickle=False) as f:
            prices = f["prices"]
        for w,(row,r) in enumerate(zip(prices,d["work"],strict=True)):
            check(r["key"]==[home.version(files),w] and r["sha256"]==arrays_digest([row])
                  and 0<r["cpu_s"]<float("inf"),"Changed prices")
        check(d["result"]==analyze(a,prices),"Ensemble result drift")
        if args.private:
            exact,work,_ = collect(a,files,True)
            check(np.array_equal(prices,exact) and work==d["work"],"Replay mismatch")
        write(DEST/"POOL.md",render(d))
        print(render(d).splitlines()[2])


if __name__=="__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    flags = cli.add_mutually_exclusive_group()
    flags.add_argument("--run",action="store_true")
    flags.add_argument("--private",action="store_true")
    args = cli.parse_args()
    if args.run or args.private:
        with lock():
            signal.signal(signal.SIGTERM,interrupt)
            main(args)
    else:
        main(args)
