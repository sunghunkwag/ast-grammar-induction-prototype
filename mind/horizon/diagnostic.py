"""Historical subspace overlap, delayed private targets and crossed address roles."""
import argparse
from fractions import Fraction
import json
from pathlib import Path
import signal
import time

import numpy as np

from compare import cpu,digest,lock
from hiring.controls import check
from hiring.run import interrupt
from horizon import direct,queued,screen,verify
from horizon.capacity import HOMES
from judge import extended,home,horizon as net
from renewal.report import write

OUT = screen.DEST/"diagnostic.json"
FILES = ("horizon/DIAGNOSTIC.md","horizon/SCREEN.md","horizon/diagnostic.py","horizon/queued.py",
         "horizon/screen.py","horizon/verify.py","horizon/capacity.py","horizon/direct.py",
         "horizon/results/summary.json","horizon/results/paths.npz","judge/horizon.py","judge/cycle.py",
         "compare.py","influence/screen.py","renewal/report.py","judge/extended.py",
         "tests/test_horizon_diagnostic.py","tests/test_horizon_queued.py")
NAMES = ("Horizon","Immediate","Permute","Late","Axis","Random","Local","Position")
PAIRED = np.array([*[np.arange(8)+8*j for j in range(4)],*[np.full(8,j) for j in range(32,36)]])
N = 1560*16*(1<<20)


def targets(y):
    ticks = np.arange(33,len(y)-7)[:,None,None]+np.arange(8)
    return y[ticks]^y[ticks-np.arange(2,18)[None,:,None]]


def condition(address,truth,w):
    """Stable grouping followed by exclusive sums with the open rows removed."""
    size,k = address.shape
    t = np.arange(size)
    key = ((t[:,None]%w)+np.arange(k)*w)*16+address
    # Sum strictly earlier occurrences of the same address at the same position.
    order = np.argsort(key.ravel(),kind="stable")
    group = key.ravel()[order]
    begin = np.r_[True,group[:-1]!=group[1:]]
    start = np.maximum.accumulate(np.where(begin,np.arange(len(group)),0))
    sums = np.zeros((len(group)+1,8),np.int64)
    np.cumsum(truth[order//k],axis=0,out=sums[1:])
    s = np.empty((len(group),8),np.int64)
    n = np.empty(len(group),np.int64)
    s[order] = sums[:-1]-sums[start]
    n[order] = np.arange(len(group))-start
    n,s = n.reshape(size,k),s.reshape(size,k,8)
    # At this position only multiples of w can fall within the seven
    # unresolved ticks. Exclude each before forming a code.
    for shift in range(w,8,w):
        equal = address[shift:]==address[:-shift]
        n[shift:] -= equal
        s[shift:] -= truth[:-shift,None,:]*equal[:,:,None]
    total = np.maximum(0,t//w - 7//w)
    pos = np.zeros((size,8),np.int64)
    for j in range(w):
        acc = np.vstack((np.zeros((1,8),np.int64),np.cumsum(truth[j::w],axis=0)))
        pos[j::w] = acc[total[j::w]]
    check(((n>=0)&(n<=total[:,None])).all() and ((s>=0)&(s<=n[:,:,None])).all(),"Open target")
    a = s*(total[:,None,None]+1)+2*pos[:,None]+1
    b = (n[:,:,None]+2)*(total[:,None,None]+1)
    q = (65536*a+b//2)//b
    r = (65536*(2*pos+1)+total[:,None]+1)//(2*total[:,None]+2)
    return np.clip(np.concatenate((q,r[:,None]),axis=1),512,65024)


def forecast(y,maps):
    address = net.addresses(y,maps)[33:-7]
    truth = targets(y)
    q = np.empty((len(truth),len(maps)+1,16,8),np.int32)
    for i in range(16):
        q[:,:,i] = condition(address[:,:,i],truth[:,i],i+2)
    return q


def projections(train,w):
    a,b = screen.fits(train,w)
    c,d = verify.refit(train,w)
    check(np.array_equal(a,c) and np.array_equal(b,d),"Different projections")
    return np.concatenate((a[:8],b[:8,1],b[:8,0],b[:8,2],net.axis()[None],
                           net.random_map()[None],a[-1:]))


def overlap(data,w,maps):
    mat = data[w,:,0].sum(axis=0)
    trace = int(np.trace(mat))
    num = (maps*mat.T).sum(axis=(1,2))
    check(np.all(np.abs(num)<=4096*max(1,trace)*2),"Invalid overlap")
    return np.array([Fraction(int(z),4096*trace) if trace else Fraction() for z in num])


def measure(y,maps,wake=False):
    check(maps.shape==(35,16,16) and len(y)==1600,"Probe dimensions")
    codes = forecast(y,maps)
    ref = queued.forecast(y,maps,wake=648 if wake else None)
    check(np.array_equal(codes,ref),"Disclosed queue differs from grouped counts")
    target = targets(y)
    check(np.array_equal(target,np.stack([np.stack(
        [y[33+h:1593+h]^y[33+h-w:1593+h-w] for h in range(8)],axis=1)
        for w in range(2,18)],axis=1)),"Target mismatch")
    cost = screen.UNITS[np.where(target[:,None],codes,65536-codes)-1].sum(axis=(0,2))
    return dict(price=cost,tag=np.asarray(screen.sha(codes,"<u2"),dtype="S64"))


def roles(c):
    """Exact split of the external mixed price change in the two intervention orders."""
    rows = []
    for home_prices in c[:8,:,1,:,2]:
        parts = []
        for row in home_prices:
            axis,read,write,both = [Fraction(float(row[k])) for k in (327,335,336,332)]
            read_effect = (axis-read+write-both)/2
            write_effect = (axis-write+read-both)/2
            total = axis-both
            check(read_effect+write_effect==total,"Inexact factorial decomposition")
            terms = (axis-read,axis-write,write-both,read-both,read_effect,write_effect,
                     total,read+write-axis-both)
            parts.append([x/200 for x in terms])
        rows.append(parts)
    return np.array(rows).transpose(1,0,2)


def passes(x):
    homes = x.sum(axis=1)
    sums = homes.sum(axis=0)
    return bool((sums>0).all() and (sums-homes>0).all())


def values(price,a):
    check(price.shape==(9,36,8) and price.dtype==np.int64 and ((price>0)&(price<=7*N)).all(),
          "Delayed price inventory")
    raw = a["training"]
    energy = np.stack([overlap(raw,w,projections(raw,w)) for w in range(9)])
    e = energy[:,PAIRED[:7]].transpose(0,2,1)
    loss = price[:,PAIRED].transpose(0,2,1,3)
    return e,loss,roles(a["costs"])


def analyze(price,a):
    e,loss,split = values(price,a)
    capture = passes(e[:,:,:1]-e[:,:,1:3])
    later = passes((loss[:,:,1:3,1:]-loss[:,:,:1,1:]).sum(axis=3))
    first = passes(loss[:,:,1,0]-loss[:,:,0,0])
    joint = passes(split[:,:,4:6])
    empty = np.flatnonzero(np.trace(a["training"][:,:,0].sum(axis=1),axis1=-2,axis2=-1)==0)
    return dict(capture=capture,later=later,delayed_structure=capture and later,
                first=first,roles=joint,zero_trace=empty.tolist())


def pins():
    return {n:digest(Path(n)) for n in FILES}


def run():
    with lock():
        signal.signal(signal.SIGTERM,interrupt)
        check(not OUT.exists(),"Completed diagnostic")
        start,used = time.monotonic(),cpu()
        files = pins()
        _,a = verify.audit()
        data,_ = extended.verify_inputs(screen.OFFSETS)
        rows = []
        for w,buf in enumerate(data):
            y = np.unpackbits(np.frombuffer(buf[18225:18425],dtype=np.uint8),bitorder="big")
            maps = projections(a["training"],w)
            key = [home.version(files),w,screen.sha(y,"u1"),screen.sha(maps,"<i8")]
            rows.append(screen.checkpoint(screen.ROOT/f"probe-{w}.npz",key,lambda:measure(y,maps,w==0)))
            print("Verified eight-delay probe",w+1,flush=True)
        cells = home.stack(rows)
        doc = dict(files=files,price=cells["price"].tolist(),tags=cells["tag"].astype(str).tolist(),
                   analysis=analyze(cells["price"],a),cpu_s=cpu()-used,elapsed_s=time.monotonic()-start)
        check(files==pins(),"Changed diagnostic files")
        tmp = OUT.with_suffix(".tmp")
        tmp.write_text(json.dumps(doc,separators=(",",":"),allow_nan=False)+"\n")
        tmp.replace(OUT)
        return doc,a


def audit():
    d = json.loads(OUT.read_text())
    _,a = verify.audit()
    check(d["files"]==pins() and len(d["tags"])==9 and all(len(t)==64 for t in d["tags"]) and
          d["analysis"]==analyze(np.array(d["price"]),a) and
          all(0<d[k]<np.inf for k in ("cpu_s","elapsed_s")),"Changed diagnostic receipt")
    return d,a


def line(label,x):
    from horizon.report import band
    check(x.shape==(9,8) and np.isfinite(x).all(),"Unpaired diagnostic")
    h,p = x.mean(axis=1),x.mean(axis=0)
    omit = (h.sum()-h)/8
    return (f"| {label} | {x.mean():+.7f} | {band(h,2.306004135204166)} | "
            f"{band(p,2.3646242515927844)} | [{omit.min():+.7f}, {omit.max():+.7f}] |")


def table(out,labels,x):
    check(x.shape==(9,8,len(labels)),"Unaligned diagnostic")
    out.extend(["","| Contrast | Mean | Home 95% | Panel 95% | Omit one home |",
                "|---|---:|---:|---:|---:|"])
    out.extend(line(label,x[:,:,i]) for i,label in enumerate(labels))


def render(d,a):
    e,loss,split = values(np.array(d["price"]),a)
    e,loss,split = e.astype(float),loss/N,split.astype(float)
    later = loss[:,:,:,1:].mean(axis=3)
    diff = loss[:,:,1]-loss[:,:,0]
    flags = d["analysis"]
    verdict = lambda k:"Pass" if flags[k] else "Fail"
    out = ["# What does the projection retain?","",
           "This [secondary analysis](../DIAGNOSTIC.md) uses the same spent fragments as "
           "the [main screen](RESULTS.md). Positive differences favor Horizon. The three "
           "claims below are separate and cannot qualify a native learner.","",
           "| Condition | Result |","|---|---|",
           f"| Greater capture than Immediate and Permute | {verdict('capture')} |",
           f"| Lower later loss than both | {verdict('later')} |",
           f"| Both required for delayed structure | **{verdict('delayed_structure')}** |",
           f"| Lower first loss than Immediate | **{verdict('first')}** |",
           f"| Both marginal address savings positive | **{verdict('roles')}** |","",
           "Each test requires the sign in the pooled mean and every single home omission "
           "with fits fixed. Intervals are descriptive Student 95% ranges over nine home "
           "means and separately eight historical panels. Panels share queries and training "
           "sources overlap across folds. The 16 paired seeds repeat those panels twice.",
           "","## Historical overlap and private forecasts","",
           "Capture is the fraction of the destination’s historical predictive covariance "
           "retained by the projector before address quantization to signs. Local sees the "
           "same history used for measuring capture. The other fitted projections exclude it. "
           f"Zero trace folds (zero based) are {flags['zero_trace']}.","",
           "Losses are bits per change target averaged across 16 widths, with independent "
           "counts by position and address. Every target uses only fully disclosed rows. "
           "Later averages delays 1 through 7. The setting differs from the deployed likelihood "
           "mixture with immediate feedback. Position has no projection.","",
           "| Method | Capture | First | Later | All eight |","|---|---:|---:|---:|---:|"]
    for i,name in enumerate(NAMES):
        overlap_mean = f"{e[:,:,i].mean():.7f}" if i<7 else "—"
        out.append(f"| {name} | {overlap_mean} | {loss[:,:,i,0].mean():.7f} | "
                   f"{later[:,:,i].mean():.7f} | {loss[:,:,i].mean():.7f} |")
    out.extend(["","### Capture advantage over each reference"])
    table(out,NAMES[1:7],e[:,:,:1]-e[:,:,1:])
    for label,x in (("First",loss[:,:,:,0]),("Later",later),("All eight",loss.mean(axis=3))):
        out.extend(["",f"### {label} target savings against each reference"])
        table(out,NAMES[1:],x[:,:,1:]-x[:,:,:1])
    out.extend(["","### Savings against Immediate by delay"])
    table(out,[str(j) for j in range(8)],diff)
    out.extend(["","### Loss at each delay","",
                "| Method | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 |","|---|"+"---:|"*8])
    for name,row in zip(NAMES,loss.mean(axis=(0,1)),strict=True):
        out.append("| "+name+" | "+" | ".join(f"{v:.7f}" for v in row)+" |")
    out.extend(["","## Contributions to the primary query","",
                "The following contrasts use bits saved per original byte. Read and Write "
                "change only the named address from Axis to Horizon. Each marginal averages "
                "the two possible orders. They sum to the total exactly before display rounding. "
                "Interaction measures how much changing one role shifts the benefit of changing "
                "the other. Positive values indicate complementarity. In the crossed controls "
                "a given address can mean different histories when reading and writing. "
                "A large interaction can therefore reflect the penalty of mismatched codes."])
    table(out,("Axis − Read","Axis − Write","Write − Horizon","Read − Horizon",
               "Marginal read","Marginal write","Axis − Horizon","Read + Write − Axis − Horizon"),split)
    out.extend(["","## Differences by destination","",
                "The first three columns compare Horizon with Immediate. The last three "
                "compare Horizon with Axis in the primary query.","",
                "| Home | Capture gain | First saving | Later saving | Read | Write | Total |",
                "|---|---:|---:|---:|---:|---:|---:|"])
    rows = np.concatenate((e[:,:,:1]-e[:,:,1:2],diff[:,:,:1],diff[:,:,1:].mean(axis=2,keepdims=True),
                           split[:,:,4:7]),axis=2)
    for name,row in zip(HOMES,rows.mean(axis=1),strict=True):
        out.append("| "+name+" | "+" | ".join(f"{v:+.7f}" for v in row)+" |")
    out.extend(["","## Verification","",
                f"Each implementation issued {9*1560*36*16*8:,} auxiliary predictions. "
                "An independent streaming queue checked every code and restored one query at "
                "bit 648. The [public receipt](diagnostic.json) stores per-delay integer "
                "prices and forecast digests. Raw inputs are required to repeat the stream check. "
                f"The diagnostic used {d['cpu_s']:.3f} CPU seconds in {d['elapsed_s']:.3f} elapsed "
                "seconds through the aggregate checks, including both implementations.",""])
    return "\n".join(out)


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run",action="store_true")
    doc,arrays = run() if parser.parse_args().run else audit()
    write(screen.DEST/"DIAGNOSTIC.md",render(doc,arrays))
    print(doc["analysis"])
