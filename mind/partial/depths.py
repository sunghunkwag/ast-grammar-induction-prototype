"""Upper and normalized prices over all previously observed change suffixes."""
import argparse
from contextlib import nullcontext
from fractions import Fraction
import json
import os
from pathlib import Path
import signal
import time

import numpy as np

from compare import cpu,digest,lock
from gaps.analysis import summary
from hiring.controls import check
from hiring.run import interrupt
from innovation.report import HOMES
from judge import extended
from partial import capacity,diagnostic,screen
from renewal.report import write
from specialize.score import CHARGE
from spectrum.capacity import low,S

DEST = screen.DEST
OUT = DEST/"depths.json"
FILES = ("partial/DEPTHS.md","partial/depths.py","tests/test_partial_depths.py",
         "partial/results/diagnostic.json","partial/results/diagnostic.npz",
         "partial/results/summary.json","partial/results/paths.npz")
PERIODS = ("Full","1–25","26–100","101–200")


def ranges(y,w):
    """Smallest and largest code for a one. Keys are suffix tuples at a position."""
    tables = [{} for _ in range(w)]
    out = np.full((len(y),2,2),32768,dtype=np.int64)
    for start in range(w,len(y),w):
        prev = y[start-w:start]
        prefix = ()
        for j,bit in enumerate(y[start:start+w]):
            values = []
            for k in range(j+1):
                key = prefix[j-k:]
                n,h = tables[j].get(key,(0,0))
                if k and not n:
                    break
                p = ((2*h+1)*65536+n+1)//(2*n+2)
                values.append(65536-p if prev[j] else p)
            out[start+j,0] = sorted((values[0],values[-1]))
            out[start+j,1] = min(values),max(values)
            prefix += (int(bit^prev[j]),)
        if len(prefix)==w:
            for j,b in enumerate(prefix):
                for begin in range(j+1):
                    key = prefix[begin:j]
                    n,h = tables[j].get(key,(0,0))
                    tables[j][key] = n+1,h+b
    return out


def direct(y,w):
    """Check by scanning prior changes without a suffix dictionary."""
    n = len(y)//w
    z = np.pad(y,(0,(-len(y))%w)).reshape(-1,w)
    changes = z[:-1]^z[1:]
    out = np.full((len(y),2,2),32768,dtype=np.int64)
    for i in range(n):
        if (i+1)*w>=len(y):
            break
        for j in range(min(w,len(y)-(i+1)*w)):
            # Histogram of maximum matching lengths among previous words.
            length = np.zeros(i,dtype=np.int32)
            for col in range(j):
                length = np.where(changes[:i,col]==changes[i,col],length+1,0)
            counts = np.bincount(length,minlength=j+1)[::-1].cumsum()[::-1]
            hits = np.bincount(length[changes[:i,j]==1],minlength=j+1)[::-1].cumsum()[::-1]
            end = max(1,np.count_nonzero(counts))
            num,den = 32768*(2*hits[:end]+1),counts[:end]+1
            q,r = np.divmod(num,den)
            q += 2*r>=den
            if z[i,j]:
                q = 65536-q
            out[(i+1)*w+j,0] = sorted((q[0],q[-1]))
            out[(i+1)*w+j,1] = q.min(),q.max()
    return out


def values(m,y):
    """Floors in 10^-12 bits, range expansion counts and signed normalized effects."""
    lo,hi = m.transpose(2,0,1)
    check(lo.min()>=40 and hi.max()<=65496 and (hi>=lo).all() and
          (hi[:,1]>=hi[:,0]).all() and (lo[:,1]<=lo[:,0]).all(),"Impossible depth range")
    actual = np.where(y[:,None],hi,65536-lo)
    total = 65536+hi-lo
    def logs(a,b):
        return np.fromiter((low(int(i),int(j)) for i,j in zip(a.flat,b.flat,strict=True)),
                           count=a.size,dtype=np.int64).reshape(a.shape)
    price = logs(np.full_like(actual,65536),actual)
    excess = logs(total,np.full_like(actual,65536))
    # Identical rational distributions must receive the same outward rounding.
    gcd = np.gcd(total,actual)
    norm = logs(total//gcd,actual//gcd)
    check((abs(norm-price-excess)<=10).all(),"Log decomposition drift")
    # Positive for a larger normalized probability at the observed outcome.
    direction = np.sign(actual[:,1]*total[:,0]-actual[:,0]*total[:,1])
    delta = norm[:,0]-norm[:,1]
    features = np.column_stack((price,excess,norm,lo[:,1]<lo[:,0],hi[:,1]>hi[:,0],
                  (lo[:,1]<lo[:,0])|(hi[:,1]>hi[:,0]),direction>0,direction<0,
                  delta*(direction>0),delta*(direction<0)))
    return np.stack([v.sum(axis=0) for v in np.split(features,[200,800])])


def measure():
    data,info = extended.verify_inputs(screen.OFFSETS)
    check(json.loads(json.dumps(info))==json.loads((DEST/"summary.json").read_text())["continuation"],
          "Changed home input")
    out = []
    for buf in data:
        j = screen.OFFSETS[1]
        y = screen.bits(buf[j:j+200]).astype(np.int64)
        home = []
        for w in range(2,18):
            a = ranges(y,w)
            check(np.array_equal(a,direct(y,w)),"Direct scan disagrees")
            home.append(values(a,y))
        out.append(home)
    return np.array(out)


def validate(v,x):
    check(v.shape==(9,16,3,13) and v.dtype==np.int64,"Wrong envelope layout")
    sizes = np.array([200,600,800])[:,None]
    check((v[...,:6]>=0).all() and (v[...,:6]<=sizes*11*S).all()
          and (v[...,6:11]>=0).all() and (v[...,6:11]<=sizes).all()
          and (abs(v[...,11:])<=sizes*11*S).all(),"Range drift")
    check(np.array_equal(v[...,0].sum(axis=2),x["free"]) and
          (v[...,1]<=v[...,0]).all() and (v[...,2]<=v[...,3]).all(),"Free bound drift")
    check((abs(v[...,:2]+v[...,2:4]-v[...,4:6])<=10*sizes).all()
          and (v[...,11]>=0).all() and (v[...,12]<=0).all()
          and np.array_equal(v[...,4]-v[...,5],v[...,11]+v[...,12]),"Allocation drift")
    check((v[...,6:8]<=v[...,8,None]).all() and
          (v[...,6:8].sum(axis=-1)>=v[...,8]).all() and
          (v[...,9:11].sum(axis=-1)<=v[...,8]).all(),"Counts drift")


def limits(v,a):
    best = v[...,:2].sum(axis=2).min(axis=1)
    costs = a["costs"][:,:,1,:,2]
    base = costs[:,:,:220].min(axis=2)
    prices = [sum(map(Fraction,costs[:,w,0].tolist()))+16*Fraction(CHARGE) for w in range(9)]
    saved = []
    for w in range(9):
        row = []
        for val in best[w].tolist():
            ideal = Fraction(val,S)
            for floor in (ideal,ideal*Fraction(219,220)-Fraction(38,1000)):
                row.append(sum(max(0,Fraction(b)-floor) for b in base[:,w].tolist()))
        saved.append(row)
    def result(drop):
        keep = [i for i in range(9) if i!=drop]
        return [100*sum(saved[w][k] for w in keep)/sum(prices[w] for w in keep) for k in range(4)]
    return [result(i) for i in (None,*range(9))]


def contrasts(v,x):
    selected = v[np.arange(9)[:,None],x["widths"]-2]
    for k,div in enumerate((200,25,75,100)):
        z = selected.sum(axis=2) if k==0 else selected[:,:,k-1]
        savings = np.stack((z[...,0]-z[...,1],z[...,3]-z[...,2],z[...,4]-z[...,5],
                            z[...,11],z[...,12]),axis=2)/(div*S)
        yield savings,z[...,6:11]*(100/(div*8))


def favorable(views):
    for j in (0,3):
        v = views[j][0][:,:,2].mean(axis=1)
        if min(v.mean(),*(np.delete(v,k).mean() for k in range(9)))<=0:
            return False
    return True


def render(d,v,x,a):
    cap = limits(v,a)
    views = list(contrasts(v,x))
    status = "passed" if favorable(views) else "failed"
    ceiling = "below 2% in all comparisons" if max(row[3] for row in cap)<2 else "at least 2% in one or more comparisons"
    out = ["# Does keeping every supported suffix length help?","",
           f"The normalized comparison **{status}**. The expanded wire ceiling was {ceiling}. "
           "The [exploratory test](../DEPTHS.md) reuses the original queries. No choice here can qualify a learner.","",
           "## Conditional upper bounds","",
           "Give the judge the better code for each answer, the best width, and free fallback to Base. "
           "At each position the endpoints are the unconditional change rate at that position and the "
           "estimate after the longest supported suffix. All adds each shorter supported suffix. "
           "Ideal uses the best member likelihood. Wire allows [one unit of final mixing error](../CAPACITY.md).","",
           "| Omit | Endpoints ideal | Endpoints wire | All ideal | All wire |",
           "| --- | ---: | ---: | ---: | ---: |"]
    for name,row in zip(("None",*HOMES),cap,strict=True):
        out.append(f"| {name} | "+" | ".join(f"{float(u):.6f}%" for u in row)+" |")
    out += ["","## Where did the savings come from?","",
            "Fix each panel's width on earlier support. For each outcome take its largest probability "
            "over available depths. These two maxima can sum to more than one. Normalizing them "
            "before observing the bit gives a valid distribution. Maximum savings equal normalized "
            "savings plus the increase in log total mass. Benefits and harms partition normalized savings "
            "by the sign of the change in the realized probability. All costs use bits per byte of the entire window.","",
            "Positive normalized savings favor the complete depth set. Require them on the full query and "
            "last 100 bytes including every omission. Intervals use paired historical panels on shared queries. "
            "Averaging equally over homes and panels does not supply new independent observations.","",
            "| Window | Term | Mean | Panel 95% | Drop one home |","| --- | --- | ---: | ---: | ---: |"]
    names = ("Maximum savings","Extra log mass","Normalized savings","Benefits","Harms")
    for period,(savings,_) in zip(PERIODS,views,strict=True):
        for term,col in zip(names,savings.transpose(2,0,1),strict=True):
            out.append(f"| {period} | {term} | {summary(col)} |")
    out += ["","## How often do intermediate depths matter?","",
            "Percent of bit positions. Expansion counts bits for which some intermediate suffix "
            "assigned a higher probability to the indicated outcome than both endpoints did. "
            "Benefit and harm use normalized probabilities.","",
            "| Window | Zero | One | Either | Benefit | Harm |","| --- | ---: | ---: | ---: | ---: | ---: |"]
    for period,(_,freq) in zip(PERIODS,views,strict=True):
        out.append(f"| {period} | "+" | ".join(f"{u:.4f}%" for u in freq.mean(axis=(0,1)))+" |")
    for i,title in enumerate(PERIODS):
        out.extend(["",f"## {title} by home and panel"])
        for kind,idx,means in (("Home",HOMES,views[i][0].mean(axis=1)),
                               ("Panel",range(1,9),views[i][0].mean(axis=0))):
            out += ["",f"| {kind} | "+" | ".join(names)+" |","| --- |"+" ---: |"*5]
            for name,vals in zip(idx,means,strict=True):
                out.append(f"| {name} | "+" | ".join(f"{u:+.6f}" for u in vals)+" |")
    out += ["","## Verification and cost","",
            "Two independent searches over 230,400 positions each, one using context dictionaries "
            "and one directly scanning earlier changes, agreed on all four extremes. All 144 endpoint "
            "loss floors matched the free-action archive exactly. Logs use outward enclosures in "
            "trillionths of a bit. No new native steps or observations were used. "
            f"The [receipt](depths.json) records {d['cpu_s']:.3f} CPU seconds in {d['elapsed_s']:.3f} "
            "elapsed seconds including the public input checks. [Calculation](../depths.py)"]
    return "\n".join(out)+"\n"


def pin():
    return {p:digest(Path(p)) for p in FILES}


def main(run=False,private=False):
    with lock() if run or private else nullcontext():
        signal.signal(signal.SIGTERM,interrupt)
        start,used = time.monotonic(),cpu()
        pinned = pin()
        _,a,x = diagnostic.audit()
        if run:
            check(not OUT.exists(),"Completed depth comparison")
            values = measure()
            validate(values,x)
            check(pin()==pinned,"Changed inputs")
            d = dict(files=pinned,values=values.tolist(),sha256=diagnostic.arrays_digest([values]),
                     cpu_s=cpu()-used,elapsed_s=time.monotonic()-start)
            tmp = OUT.with_suffix(".tmp")
            with tmp.open("w") as f:
                json.dump(d,f,allow_nan=False,separators=(",",":"))
                f.flush()
                os.fsync(f.fileno())
            tmp.replace(OUT)
        d = json.loads(OUT.read_text())
        v = np.array(d["values"])
        validate(v,x)
        check(d["files"]==pinned and diagnostic.arrays_digest([v])==d["sha256"] and
              0<d["cpu_s"]<float("inf") and 0<d["elapsed_s"]<float("inf"),"Invalid receipt")
        if private:
            check(np.array_equal(v,measure()),"Private depth comparison drift")
        report = render(d,v,x,a)
        write(DEST/"DEPTHS.md",report)
        print(report.splitlines()[2])


if __name__=="__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    g = cli.add_mutually_exclusive_group()
    g.add_argument("--run",action="store_true")
    g.add_argument("--private",action="store_true")
    main(**vars(cli.parse_args()))
