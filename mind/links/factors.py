"""Explain the existing graph forecasts through a conditional likelihood identity."""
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
from innovation.screen import arrays_digest
from judge import extended,home,links
from links import analysis,diagnostic,identity,replay,screen,verify
from renewal.report import write

ROOT = screen.ROOT/"factors"
DEST = screen.DEST
ARCHIVE = DEST/"factors.npz"
RECEIPT = DEST/"factors.json"
FILES = ("links/FACTORS.md","links/factors.py","tests/test_links_factors.py",
         "links/results/diagnostic.json","links/results/diagnostic.npz",
         "judge/extended.py","influence/screen.py",*diagnostic.FILES)


def price(y,width,weights,group):
    """Return summed ideal losses by law, event, factor. Exclude incomplete tails."""
    bits = replay._bits(y)
    n = len(bits)//width
    check(2<=width<=17 and weights.ndim==3 and weights.shape[::2]==(n,5)
          and weights.dtype==np.uint16 and weights.all() and (weights.sum(axis=2)==4096).all(),
          "Invalid factor weights")
    events,match,total,context,_ = group
    costs = np.zeros((weights.shape[1],3,3))
    r = replay._Reader(width)
    for t in range(n):
        r.begin()
        word = int(''.join(map(str,bits[t*width:(t+1)*width])),2)
        def vote(v):
            base = identity._token(v,r.previous,list(reversed(r.flips)),t)
            return r.votes(v,base)

        freq = r.frequency
        outgoing = r.outgoing.get(r.previous,{})
        def label(v):
            return 0 if v not in freq else 1+int(v in outgoing)

        event = label(word)
        realized = vote(word)
        check(event==events[t] and r.context==context[t] and realized==match[t].tolist()
              and r.total==total[t].tolist(),"Group evidence drift")
        if not event:
            # Only the bit proposal can allocate mass to new values after word one.
            eligible = np.array(r.total)
            for v in freq:
                eligible -= vote(v)
            same = eligible
        else:
            eligible = np.zeros(5,dtype=np.int64)
            same = eligible.copy()
            for v in freq:
                if label(v)==event:
                    ballots = vote(v)
                    eligible += ballots
                    if freq[v]==freq[word]:
                        same += ballots
        check(np.all(eligible<=total[t]) and np.all(same<=eligible) and np.all(realized<=same),
              "Invalid nested sets")
        counts = np.stack([r.total,eligible,same,realized])
        mass = (weights[t].astype(float)/total[t]) @ counts.T
        check(np.all(mass>0) and np.allclose(mass[:,0],4096,rtol=0,atol=1e-10),
              "Improper probability")
        terms = np.log2(mass[:,:-1]/mass[:,1:])
        direct = -np.log2((weights[t]*(match[t]/total[t])).sum(axis=1)/4096)
        check(np.allclose(terms.sum(axis=1),direct,atol=1e-11,rtol=0),"Factorization drift")
        costs[:,event] += terms
        r.finish(word,realized)
    return costs


def sample(y,laws,widths):
    groups = replay.replay(y,laws[:1])["groups"]
    result = np.zeros((8,3,3,3))
    for width in sorted(set(widths.tolist())):
        i = np.flatnonzero(widths==width)
        k,n = width-2,len(y)//width
        row = links._record(y,width)
        g = groups[k]
        ctx = g[3][:n]
        check(np.array_equal(row["context"][:n],ctx),"Context drift")
        foreign = laws[i,k][:,ctx].transpose(1,0,2)
        online = row["online"][:n,None,:]
        local = laws[135,k,ctx][:,None,:]
        losses = price(y,width,np.concatenate((foreign,online,local),axis=1),g)
        result[i,0] = losses[:-2]
        result[i,1:] = losses[-2:]
    return result


def collect(a,x,files,private):
    data,_ = extended.verify_inputs(screen.OFFSETS)
    offset = screen.OFFSETS[1]
    rows,infos,reused = [],[],[]
    for w,buf in enumerate(data):
        path = ROOT/f"{w:02}.npz"
        if path.exists():
            reused.append(w)
        def build():
            y = screen.bits(buf[offset:offset+200])
            return dict(prices=sample(y,verify.refits(a,w),x["widths"][w]))
        saved = checkpoint(path,[home.version(files),w],None if private else build)
        if private:
            check(np.array_equal(saved["prices"],build()["prices"]),"Private replay changed")
        with np.load(path,allow_pickle=False) as f:
            infos.append(json.loads(f["info"].item()))
        rows.append(saved["prices"])
    return np.stack(rows),infos,reused


def differences(x,prices):
    check(prices.shape==(9,8,3,3,3) and prices.dtype==np.float64 and np.isfinite(prices).all()
          and (prices>=-1e-10).all() and np.all(prices[:,:,:,0,1]==0)
          and np.allclose(prices[:,:,0,1].sum(axis=-1),x["nodes"][...,5],rtol=0,atol=1e-9),
          "Independent likelihood drift")
    total = prices.sum(axis=-1)
    check(np.array_equal(total>0,np.broadcast_to(x["counts"][:,:,None]>0,total.shape)),
          "Event coverage mismatch")
    unit = analysis.units(x)[:,:,None,None]
    ideal = (prices[:,:,:1]-prices[:,:,1:])/unit[...,None]
    observed = x["prices"][...,[0,2,3]].transpose(0,1,3,2)
    actual = (observed[:,:,:1]-observed[:,:,1:])/unit
    rounding = actual-ideal.sum(axis=-1)
    excess = ideal[...,0]-ideal[...,1:].sum(axis=-1)
    return np.concatenate((ideal,excess[...,None],rounding[...,None],actual[...,None]),axis=-1)


def analyze(x,prices):
    rows = differences(x,prices)
    return dict(passed=bool(analysis.passes(rows[:,:,:,1][:,:,:,[0,3]])),
                means=rows.mean(axis=(0,1)).tolist(),complete=int(x["counts"].sum()),
                distinct=int(sum(len(set(row)) for row in x["widths"].tolist())))


def render(d,x,prices):
    status = "passed" if d["result"]["passed"] else "failed"
    rows = differences(x,prices)
    names = ("Class","Count given class","Identity given both","Class minus rest","Rounding","Wire")
    out = ["# Where does transfer lose on a first link?", "",
           f"The [post hoc explanation](../FACTORS.md) **{status}** its joint check. "
           "To pass, the excess cost of the class alone on first links must be positive "
           "and larger than the combined count and identity gaps against both alternatives, "
           "including every single destination omission.","",
           "**Positive means the foreign fit cost more.** All values use bits per complete byte. "
           "For the realized word, first price its event class, then the number of times "
           "it occurred previously given this class, then the particular value given both. "
           "The first three rows sum to the gap in ideal log loss. Rounding reconciles this "
           "sum with the recorded wire gap. Class minus rest is a diagnostic contrast. "
           "Every panel uses the foreign width chosen on earlier support. The forecasts are "
           "unchanged. Report descriptive paired t intervals over eight panels and omission "
           "ranges over nine shared destinations."]
    for k,label in enumerate(("private online fitting","local historical fitting")):
        out += ["",f"## Against {label}"]
        for e,name in enumerate(analysis.EVENTS):
            out += ["",f"### {name}","","| Contribution | Gap | Panel 95% | Drop one home |",
                    "| --- | ---: | ---: | ---: |"]
            vals = rows[:,:,k,e]
            for j,term in enumerate(names):
                out.append(f"| {term} | {analysis.summary(vals[:,:,j])} |")
            if e==1:
                analysis.observations(out,vals,names)
    out += ["",f"The replay covers {d['result']['complete']:,} completed words across "
            f"{d['result']['distinct']} distinct destination and width pairs. The same words "
            "recur across panels. All three proposal mixtures use the same private graph. "
            "The comparison conditions on revealed events to explain old losses and cannot "
            "identify a causal policy. The [original decision](RESULTS.md) stands.","",
            f"Production took {d['cpu_s']:.2f} CPU seconds in {d['elapsed_s']:.2f} elapsed seconds "
            "including public input audit and private replay. "
            "[Receipt](factors.json) · [Prices](factors.npz) · [Source](../factors.py)",""]
    return "\n".join(out)


def pin():
    return {p:digest(Path(p)) for p in FILES}


def main(args):
    start,used = time.monotonic(),cpu()
    files = pin()
    _,a,x = diagnostic.audit()
    if args.run:
        check(not RECEIPT.exists(),"Completed factor study")
        ROOT.mkdir(exist_ok=True)
        prices,work,reused = collect(a,x,files,False)
        result = analyze(x,prices)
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
              all(isfinite(d[k]) and d[k]>0 for k in ("cpu_s","elapsed_s")),"Factor receipt drift")
        with np.load(ARCHIVE,allow_pickle=False) as f:
            prices = f["prices"]
        for w,(row,r) in enumerate(zip(prices,d["work"],strict=True)):
            check(r["key"]==[home.version(files),w] and r["sha256"]==arrays_digest([row])
                  and 0<r["cpu_s"]<float("inf"),"Changed prices")
        check(d["result"]==analyze(x,prices),"Factor result drift")
        if args.private:
            exact,work,_ = collect(a,x,files,True)
            check(np.array_equal(prices,exact) and work==d["work"],"Replay mismatch")
        write(DEST/"FACTORS.md",render(d,x,prices))
        print(render(d,x,prices).splitlines()[2])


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
