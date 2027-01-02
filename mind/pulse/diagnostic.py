"""Test what the fitted emission laws could gain from perfect state information."""
import argparse
from fractions import Fraction
import json
from math import fsum, prod
from pathlib import Path
import signal
import time

import numpy as np

from compare import cpu,digest,lock
from hiring.controls import check
from hiring.run import interrupt
from judge import extended,home
from pulse import capacity,screen,verify
from pulse.report import band,row
from renewal.report import write


OUT = screen.DEST/"diagnostic.json"
FILES = ("pulse/SCREEN.md","pulse/diagnostic.py","pulse/direct.py","pulse/screen.py",
         "pulse/verify.py","pulse/score.py","pulse/mixture_check.py","pulse/capacity.py",
         "pulse/report.py","pulse/results/summary.json","pulse/results/paths.npz",
         "judge/pulse.py","judge/extended.py","judge/cycle.py","compare.py","influence/screen.py",
         "renewal/report.py","tests/test_pulse_diagnostic.py")
NAMES = tuple(m.capitalize() for m in screen.MODES)


def products(y,laws,j):
    """Take a common 64**4 denominator per started block, including any suffix."""
    w = j+2
    k = 1<<w
    n = (len(y)+4*w-1)//(4*w)
    x = np.pad(y.astype(np.int64),(0,n*4*w-len(y))).reshape(n,4,w) @ (1<<np.arange(w-1,-1,-1))
    previous = np.zeros_like(x)
    previous[1:] = x[:-1]
    # Each factor is the mass of the observed prefix at one coordinate.
    e = laws[:,j,:,:4,:k]
    factors = np.take_along_axis(e[None],((x-previous)%k)[:,None,None,:,None],axis=4)[...,0]
    for i in range(4):
        free = min(w,max(0,n*4*w-len(y)-(3-i)*w))
        if free:
            inds = (np.arange(1<<free)+x[-1,i]-previous[-1,i])%k
            factors[-1,:,:,i] = e[:,:,i][:,:,inds].sum(axis=-1)
    shared = factors.prod(axis=-1).max(axis=2)
    separate = factors.max(axis=2).prod(axis=-1)
    return [max(prod(col) for col in z.T.tolist()) for z in (shared,separate)],24*n


def recount(y,laws,j):
    """Second derivation by walking raw bits, summing over compatible symbols."""
    w = j+2
    k = 2**w
    previous = [0]*4
    shared,split = [[1]*len(laws) for _ in range(2)]
    exponent = 0
    for a in range(0,len(y),4*w):
        common = np.ones((len(laws),2),np.int64)
        solo = np.ones(len(laws),np.int64)
        for i in range(4):
            prefix = y[a+i*w:a+(i+1)*w]
            if len(prefix)==0:
                break
            left,right = 0,k
            for bit in prefix:
                if bit:
                    left = (left+right)//2
                else:
                    right = (left+right)//2
            r = sum(laws[:,j,:,i,(v-previous[i])%k] for v in range(left,right))
            previous[i] = left
            common *= r
            solo *= r.max(axis=1)
            exponent += 6
        shared = [u*max(v) for u,v in zip(shared,common.tolist(),strict=True)]
        split = [u*v for u,v in zip(split,solo.tolist(),strict=True)]
    return [max(shared),max(split)],exponent


def limits(y,laws):
    """Exact floors of negative log2. The two rounding factors apply at each tick."""
    result = []
    for j in range(3):
        raw,e = products(y,laws,j)
        direct,d = recount(y,laws,j)
        check(raw==[v<<(e-d) for v in direct] and 0<raw[0]<=raw[1]<=1<<e,"State products")
        result.append([price for z in raw for price in
                       (e-(z-1).bit_length(),e+22*len(y)-(z*2049**(2*len(y))-1).bit_length())])
    return np.asarray(result,np.int64)


def events(y,extra):
    check(len(y)%16==0 and extra.shape==(8,len(y),13),"Block inventory")
    X = np.packbits(y).reshape(-1,2)
    first = np.zeros(len(X),bool)
    first[np.unique(X,axis=0,return_index=True)[1]] = True
    seen = set()
    for i,block in enumerate(y.reshape(-1,16)):
        key = tuple(block)
        check(first[i]==(key not in seen),"First appearances")
        seen.add(key)
    hit = np.where(y[None,:,None],extra,65536-extra)
    fees = home.LOSS[hit]
    cells = []
    for mask in (first,~first):
        s = fees[:,mask.repeat(16),:].transpose(0,2,1)
        cells.append([[fsum(path.tolist()) for path in panel] for panel in s])
    return dict(count=np.array([first.sum(),(~first).sum()]),cost=np.array(cells))


def inspect(y,a,w):
    laws,_ = screen.fits(a["training"],w)
    k = [[home.version(json.loads((screen.DEST/"summary.json").read_text())["files"]),
          screen.sha(a["training"],"<i8")],f"fragment-{w}-1",screen.sha(y,"u1")]
    extra = screen.checkpoint(screen.ROOT/(k[1]+".npz"),k,None)["extra"]
    for j,q in enumerate(extra):
        verify.same(screen.tags(q),a["hashes"][j,w,1,377:],"Mixed predictions")
    return dict(bound=limits(y,laws[:135]),**events(y,extra))


def savings(floors,a):
    """Prices use integer floors, then the common numerical allowance."""
    q = a["costs"][:,:,1,:377,2]
    charges = [16*capacity.CHARGE+sum(map(Fraction,col)) for col in q[:,:,0].T]
    gain = [[sum(max(Fraction(),Fraction(v)-int(x)+capacity.ALLOWANCE) for v in col)
             for x in prices] for col,prices in zip(q.min(axis=2).T,floors,strict=True)]
    result = []
    for drop in (None,*range(9)):
        keep = [i for i in range(9) if i!=drop]
        paid = sum(charges[w] for w in keep)
        result.append([float(100*sum(gain[w][j] for w in keep)/paid)
                       for j in range(floors.shape[1])])
    return result


def pins():
    return {p:digest(Path(p)) for p in FILES}


def run():
    with lock():
        signal.signal(signal.SIGTERM,interrupt)
        check(not OUT.exists(),"Diagnostic already complete")
        start,used = time.monotonic(),cpu()
        files = pins()
        _,a = verify.audit()
        data,_ = extended.verify_inputs(screen.OFFSETS)
        rows = []
        for w,buf in enumerate(data):
            def bits(raw):
                return np.unpackbits(np.frombuffer(raw,dtype=np.uint8),bitorder="big")
            y = bits(buf[18225:18425])
            key = [home.version(files),w,screen.sha(y,"u1")]
            def build():
                return inspect(y,a,w)
            rows.append(screen.checkpoint(screen.ROOT/f"analysis-{w}.npz",key,build))
            print("Checked displacement bounds and first appearances",w+1,flush=True)
        cells = home.stack(rows)
        answer = analyze(cells,a)
        d = dict(files=files,cells={k:v.tolist() for k,v in cells.items()},analysis=answer,
                 elapsed_s=time.monotonic()-start,cpu_s=cpu()-used)
        check(files==pins(),"Inputs changed")
        tmp = OUT.with_suffix(".tmp")
        tmp.write_text(json.dumps(d,separators=(",",":"),allow_nan=False)+"\n")
        tmp.replace(OUT)
        return d


def audit():
    d = json.loads(OUT.read_text())
    _,a = verify.audit()
    check(d["files"]==pins() and d["analysis"]==analyze({k:np.array(x) for k,x in d["cells"].items()},a)
          and all(0<d[k]<np.inf for k in ("cpu_s","elapsed_s")),"Diagnostic receipt mismatch")
    return d


def analyze(data,a):
    b,n,x = data["bound"],data["count"],data["cost"]
    check(set(data)=={"bound","count","cost"} and b.shape==(9,3,4) and n.shape==(9,2)
          and x.shape==(9,2,8,13) and b.dtype==n.dtype==np.int64 and x.dtype==np.float64,
          "Diagnostic layout")
    check((n>=0).all() and (n[:,0]>=1).all() and (n.sum(axis=1)==100).all() and
          (x>=0).all() and (x<=n[:,:,None,None]*16*6+1e-8).all() and
          np.allclose(x.sum(axis=1),a["costs"][:8,:,1,377:,2].transpose(1,0,2),atol=1e-9,rtol=0),
          "Event counts or costs")
    check((b>=0).all() and (b<=1600*6).all() and (b[:,:,:2]>=b[:,:,2:]).all() and
          np.isin(b[:,:,::2]-b[:,:,1::2],[2,3]).all() and
          (a["trace"][:,:135,2]>=b[:,:,1].min(axis=1)[:,None]-1e-6).all(),"State price floors")
    changed = np.zeros(5,np.int64)
    for w in range(9):
        laws,other = verify.refit(a["training"],w)
        changed += (other[:8]!=laws[:8,None]).any(axis=(2,3,4,5)).sum(axis=0)
    verify.same(changed[1],0,"Independent state intervention altered the parameters")
    delta = x-x[:,:,:,7,None]
    # Pool event losses before dividing by the number of bytes in the partition.
    totals = []
    for drop in (None,*range(9)):
        keep = [i for i in range(9) if i!=drop]
        denom = 16*n[keep].sum(axis=0)
        check((denom>0).all(),"Empty event type")
        totals.append(delta[keep].sum(axis=(0,2))/denom[:,None])
    passed = bool((np.stack(totals)[:,0,[0,1,8]]>0).all())
    return dict(savings=savings(b.min(axis=1),a),passed=passed,
                rates=np.stack(totals).tolist(),different_laws=changed.tolist(),
                changed_paths=(a["changed"][:8,:,1]>0).sum(axis=(0,1)).tolist())


def render(doc):
    a = doc["analysis"]
    rates = np.asarray(a["rates"])
    n = np.asarray(doc["cells"]["count"])
    x = np.asarray(doc["cells"]["cost"])
    delta = x-x[:,:,:,7,None]
    table = ["# Can other coordinates predict an unfamiliar block?","",
             "Pulse "+("passed" if a["passed"] else "missed")+
             " the [registered test](../SCREEN.md) for lower first-appearance loss against Local, "
             "Replay and Shuffled with every home omission. The judge assigns each 16-bit raw block "
             "to a partition only after scoring all its mixed predictions. First appearances are "
             "relative to the current query. No membership signal or answer goes to the filter.","",
             row("Home","First blocks","Repeats","First vs Local","First vs Replay","First vs Shuffled"),
             row("---",*(["---:"]*5))]
    for i,name in enumerate(capacity.HOMES):
        d = delta[i,0].mean(axis=0)/(2*n[i,0])
        table.append(row(name,*n[i],*[f"{d[j]:+.6f}" for j in (0,1,8)]))
    table += ["",f"The nine queries contain {n[:,0].sum()} first appearances and {n[:,1].sum()} repeats. "
              "Positive savings favor Pulse in bits per byte. Rows below pool all bytes in each "
              "partition over eight distinct panels. The omission range drops one destination at a "
              "time. Descriptive 95% Student intervals use the eight panel means. Histories and "
              "destinations overlap and the other eight seeds repeat these forecasts. The primary "
              "[adaptation report](RESULTS.md) also gives home intervals.","",
              row("Control","Partition","Saved","Panel 95%","Omit one","Changed tables","Changed forecasts"),
              row("---","---",*(["---:"]*5))]
    for j,name in enumerate(NAMES):
        if j==7:
            continue
        for t,kind in enumerate(("First","Repeat")):
            v = delta[:,t,:,j].sum(axis=0)/(2*n[:,t].sum())
            omit = rates[1:,t,j]
            table.append(row(name,kind,f"{rates[0,t,j]:+.7f}",band(v,2.3646242510102993),
                             f"[{omit.min():+.7f}, {omit.max():+.7f}]",
                             a["different_laws"][j-8] if j>=8 else "—",a["changed_paths"][j]))
    table += ["","Counts compare 72 paired visits. Changed tables count parameter edits in the five "
              "interventions. Independent changes filtering while retaining the same parameters. "
              "Changed forecasts count entire mixed paths differing at least once on the query. "
              "The two event rows use the same path counts. Shuffled replaces adjacent transitions "
              "by an even-then-odd reordering and can preserve some serial dependence. Reset removes "
              "all across-block state memory after the common first prior. Independent breaks "
              "cross-coordinate evidence sharing while retaining the state process per coordinate.","",
              "## How much could perfect state inference buy?","",
              "Each shared column grants the more favorable state after each block. The separate "
              "columns choose a state independently for each coordinate. Both use the full prefix "
              "mass for any final partial symbol. A weighted average cannot exceed its largest term. "
              "For each query the judge picks the best of 135 foreign fits and three widths and "
              "allows free fallback to the best of 377 previous paths. The percentages are upper "
              "bounds on charged savings. These comparisons use answers and cannot qualify a learner.","",
              row("Omitted","Shared ideal","Shared wire","Separate ideal","Separate wire"),
              row("---",*(["---:"]*4))]
    for name,z in zip(("None",*capacity.HOMES),a["savings"],strict=True):
        table.append(row(name,*[f"{v:.8f}%" for v in z]))
    table += ["","The width mixture uses Bayesian updating over entire issued paths. Its unrounded "
              "likelihood cannot exceed the best component likelihood. At least one compatible symbol "
              "on each branch has probability at least 1/64 before prefix conditioning, so nearest "
              "rounding inflates the realized probability by at most 2049/2048 per stage. Wire grants "
              "that factor twice per bit. Both calculations use whole-bit price floors and another "
              "millionth of a bit per query. These bounds allow arbitrary state weights at block entry "
              "with the fixed emission tables. They exclude new emissions or arbitrary intra-block switches.","",
              f"Two implementations each evaluated {9*135*3:,} width paths, including "
              f"{9*135*(200+134+100):,} started blocks. The event analysis rechecked "
              f"{9*8*13*1600:,} forecasts from private receipts. The [diagnostic receipt](diagnostic.json) "
              f"records {doc['cpu_s']:.3f} CPU seconds and {doc['elapsed_s']:.3f} elapsed seconds. "
              "Private observations are needed to reconstruct products and event labels. The public "
              "checks recombine losses, verify the bounds against observed prices and reconstruct the "
              "comparisons. Only the [primary screen](RESULTS.md) decides eligibility.",""]
    return "\n".join(table)


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run",action="store_true")
    d = run() if parser.parse_args().run else audit()
    write(screen.DEST/"DIAGNOSTIC.md",render(d))
    print("Savings",d["analysis"]["savings"][0],"First appearances",d["analysis"]["passed"])
