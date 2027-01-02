"""Post hoc response to a single posterior intervention at fixed forecast actions."""
import argparse
import json
from pathlib import Path
import signal
import time

import numpy as np

from align import direct,screen,verify
from align.capacity import HOMES
from compare import cpu,digest,lock
from hiring.controls import check
from hiring.run import interrupt
from judge import align as net,extended,home
from renewal.report import write

OUT = screen.DEST/"feedback.json"
FILES = ("align/FEEDBACK.md","align/feedback.py","align/SCREEN.md","align/direct.py",
         "judge/align.py","align/screen.py","align/verify.py","align/results/paths.npz",
         "align/results/summary.json","tests/test_align_feedback.py","influence/screen.py",
         "compare.py","judge/extended.py","renewal/report.py")
ORDER = np.array([list(range(16)),[0,*range(16,30),15]])
N = 200*(1<<20)


def intervene(y,rule):
    """First 16 columns add updates from the front, next 14 from the back."""
    t = np.arange(64,len(y),16)
    state = net._initialize(y,t,net.BAND,False)
    out = np.full((len(y),32),32768,dtype=np.int64)
    law = net.actions(y,rule[None])[:,0]
    off = np.zeros((len(t),30),np.int64)
    for j in range(16):
        ticks = t+j
        ref = y[ticks[:,None]-net.BAND][:,None]
        q,learned = net._forward(state,np.broadcast_to(law[ticks,None],off.shape),ref)
        f,fixed = net._forward(state,off,ref)
        out[ticks,:30] = q
        out[ticks,30:] = f[:,[0,15]]
        mask = np.r_[np.arange(16)>j,np.arange(1,15)>=15-j]
        moved = np.where(mask[None,:,None,None],learned,fixed)
        state = net._posterior(moved,ref,y[ticks,None,None],False)
    return out


def replay(y,rule):
    """Construct explicit sets of included updates, then advance a separate filter."""
    subsets = [set(range(k)) for k in range(16)]+[set(range(15-k,15)) for k in range(1,15)]
    t = np.arange(64,len(y),16)
    r = direct._LAGS
    state = direct._initial(y,t,r)
    q = np.full((len(y),32),32768,dtype=np.int64)
    c = direct.context(y)
    zero = np.zeros((len(t),2),dtype=np.int64)
    for j in range(16):
        indices = t+j
        ref = y[indices[:,None,None]-r]
        a = np.broadcast_to(rule[c[indices],None],(len(t),30))
        q[indices,:30] = direct._issue(direct._flow(state,a),ref)
        endpoints = tuple(x[:,[0,-1 if j==0 else 15]] for x in state)
        q[indices,30:] = direct._issue(direct._flow(endpoints,zero),ref)
        move = direct._flow(state,a*np.array([j in s for s in subsets]))
        state = direct._posterior(move,ref,y[indices,None,None])
    return q


def decompose(y,q):
    """Index changes by insertion order, actual update position, and delay."""
    check(q.shape==(len(y),32) and (q[:64]==32768).all() and
          np.all((q>=8192)&(q<=57344)),"Invalid issued codes")
    cost = screen.UNITS[np.where(y[:,None],q,65536-q)-1]
    price = cost[:,[30,0,31,15]].sum(axis=0)
    matrix = np.zeros((2,15,15),dtype=np.int64)
    blocks = q[64:].reshape(-1,16,32)
    total = cost[64:].reshape(-1,16,32).sum(axis=0)
    for k,path in enumerate(ORDER):
        for i,(u,v) in enumerate(zip(path[:-1],path[1:],strict=True)):
            j = 14-i if k else i
            check(np.array_equal(blocks[:,:j+1,u],blocks[:,:j+1,v]),"Earlier forecasts changed")
            matrix[k,j,:15-j] = total[j+1:,v]-total[j+1:,u]
    check((matrix.sum(axis=(1,2))==price[3]-price[1]).all(),"Update attribution")
    return dict(price=price,matrix=matrix,tag=np.asarray(screen.sha(q,"<u2"),dtype="S64"))


def panel(y,rules,reference):
    out = []
    for i,rule in enumerate(rules):
        q = intervene(y,rule)
        check(np.array_equal(q,replay(y,rule)),"Independent posterior drift")
        check(np.array_equal(q[:,[30,0,15]],reference[i][:,[3,12,7]]),"Changed primary endpoints")
        out.append(decompose(y,q))
    return home.stack(out)


def components(p):
    f,t,u,a = np.moveaxis(p,-1,0)
    # Doubled contributions retain half-units exactly.
    predict = (t-f)+(a-u)
    update = (u-f)+(a-t)
    return np.stack([predict,update,2*(a-t-u+f),2*(a-f),2*(t-f),2*(a-t)],axis=-1)


def all_totals(x):
    return np.concatenate([x.sum(axis=0,keepdims=True),x.sum(axis=0)-x])


def analyze(p,m,c):
    check(p.shape==(9,8,4) and m.shape==(9,8,2,15,15) and m.dtype==p.dtype==np.int64
          and ((p>=64*(1<<20))&(p<=4800*(1<<20))).all()
          and (np.abs(m)<4800*(1<<20)).all(),"Invalid price dimensions")
    check((m.sum(axis=(3,4))==(p[:,:,3]-p[:,:,1])[:,:,None]).all()
          and not m[...,np.add.outer(np.arange(15),np.arange(15))>=15].any(),"Invalid contributions")
    original = np.take(c[:8,:,1,:,2],[315,324,319],axis=2).transpose(1,0,2)
    check(np.max(np.abs(original*(1<<20)-p[:,:,[0,1,3]]))<=800.001,"Original cost drift")
    comp = components(p)
    check(np.array_equal(comp[...,0]+comp[...,1],comp[...,3]),"Factor accounting")
    f = all_totals(comp.sum(axis=1))
    horizon = all_totals(m.sum(axis=(1,3)))
    total = horizon.sum(axis=2)
    late = horizon[:,:,1:].sum(axis=2)
    return dict(persistent=bool(((total>0)&(2*late>total)).all()),
                dominant=bool((f[:,1]>np.abs(f[:,0])).all()),
                horizon=horizon.tolist(),factors=f.tolist())


def inputs():
    return {n:digest(Path(n)) for n in FILES}


def run():
    with lock():
        signal.signal(signal.SIGTERM,interrupt)
        check(not OUT.exists(),"Completed feedback analysis")
        start,used = time.monotonic(),cpu()
        files = inputs()
        d,a = verify.audit()
        data,_ = extended.verify_inputs(screen.OFFSETS)
        history = screen.sha(a["training"],"<i8")
        parts = []
        for i,buf in enumerate(data):
            y = np.unpackbits(np.frombuffer(buf[18225:18425],dtype=np.uint8),bitorder="big")
            name = f"fragment-{i}-1"
            key = [[home.version(d["files"]),history],name,screen.sha(y,"u1")]
            ref = screen.checkpoint(screen.ROOT/(name+".npz"),key,None)["extra"]
            for j,x in enumerate(ref):
                check(np.array_equal(screen.tags(x),a["hashes"][j,i,1,312:]),"Primary forecast digest")
            rules = verify.refit(a["training"],i)[0][:8]
            part = screen.checkpoint(screen.ROOT/f"feedback-{i}.npz",[home.version(files),i,key],
                                     lambda:panel(y,rules,ref))
            parts.append(part)
            print("Verified feedback fold",i+1,flush=True)
        cells = home.stack(parts)
        p,m = cells["price"],cells["matrix"]
        doc = dict(files=files,price=p.tolist(),matrix=m.tolist(),tags=cells["tag"].astype(str).tolist(),
                   analysis=analyze(p,m,a["costs"]),cpu_s=cpu()-used,elapsed_s=time.monotonic()-start)
        check(files==inputs(),"Changed inputs")
        tmp = OUT.with_suffix(".tmp")
        tmp.write_text(json.dumps(doc,separators=(",",":"),allow_nan=False)+"\n")
        tmp.replace(OUT)
        return doc


def audit():
    d = json.loads(OUT.read_text())
    _,a = verify.audit()
    check(d["files"]==inputs() and np.shape(d["tags"])==(9,8) and
          d["analysis"]==analyze(np.array(d["price"]),np.array(d["matrix"]),a["costs"])
          and all(0<d[k]<np.inf for k in ("cpu_s","elapsed_s")),"Changed feedback receipts")
    return d


def stats(x):
    def band(a,t):
        mean = a.mean()
        half = t*a.std(ddof=1)/np.sqrt(len(a))
        return f"[{mean-half:+.7f}, {mean+half:+.7f}]"
    home = x.mean(axis=1)
    omit = (home.sum()-home)/8
    return (f"{home.mean():+.7f} | {band(home,2.306004135204166)} | "
            f"{band(x.mean(axis=0),2.3646242515927844)} | [{omit.min():+.7f}, {omit.max():+.7f}]")


def render(d):
    p,m = np.asarray(d["price"]),np.asarray(d["matrix"])
    result = d["analysis"]
    status = lambda z:"passed" if z else "failed"
    header = ["| Comparison | Bits per byte | Home 95% | Panel 95% | Omit one |","|---|---:|---:|---:|---:|"]
    out = ["# Which changes to the remembered alignment raised later costs?","",
           "This [post hoc analysis](../FEEDBACK.md) reuses the nine previously scored queries. "
           "We held each transferred forecast action fixed and changed which transitions were "
           "used for the next posterior. The effect is causal within the frozen calculation. "
           "The observations, contexts and reference bits are identical across interventions. "
           "Positive differences indicate higher cost. All rates divide by the full 200 bytes. "
           "Intervals are descriptive Student intervals over nine paired home means and eight "
           "paired historical panels. The panels share observations.","",
           f"The update dominance test **{status(result['dominant'])}**. "
           f"The persistence test **{status(result['persistent'])}**. Neither test can affect "
           "the [opportunity decision](RESULTS.md).","",
           "## Changing prediction and update separately","",
           "The first four rows give absolute rates with the prediction rule listed first. "
           "The forecast contribution averages the cost of changing only the prediction under "
           "each update rule. The update contribution averages the cost of changing only the "
           "update under each prediction rule. Together they sum exactly to the Align minus Fixed "
           "cost in the registered training price units. Interaction measures how much extra cost "
           "the transferred update has under transferred predictions versus fixed predictions.","",*header]
    names = ("Fixed / Fixed","Align / Fixed (Teacher)","Fixed / Align","Align / Align",
             "Forecast contribution","Update contribution","Interaction","Align minus Fixed",
             "Teacher minus Fixed","Align minus Teacher")
    table = np.concatenate((p/N,components(p)/(2*N)),axis=-1)
    for name,x in zip(names,table.transpose(2,0,1),strict=True):
        out.append(f"| {name} | {stats(x)} |")
    out += ["","## Timing of the cost","",
            "Begin at Teacher. Replace one posterior update at a time with the transferred "
            "update, applying the same intervention to each block. We tested adding positions "
            "from the front and adding them from the back. Each order ends at Align. "
            "We count only downstream differences. The next bit has delay one. A reset after "
            "16 bits removes all subsequent effects. No changed update affected an earlier or "
            "simultaneous forecast.","",*header]
    for k,label in enumerate(("Front","Back")):
        delay = m[:,:,k].sum(axis=2)/N
        for desc,values in (("next bit",delay[:,:,0]),("later",delay[:,:,1:].sum(axis=2)),
                            ("later minus next",delay[:,:,1:].sum(axis=2)-delay[:,:,0]),
                            ("total",delay.sum(axis=2))):
            out.append(f"| {label} · {desc} | {stats(values)} |")
    out += ["","### Home means","",
            "| Home | Forecast | Update | Align minus Teacher | Later from front | Later from back |",
            "|---|---:|---:|---:|---:|---:|"]
    later = m[:,:,:,:,1:].sum(axis=(3,4))/N
    for name,row in zip(HOMES,np.concatenate((table[:,:,[4,5,9]],later),axis=2).mean(axis=1),strict=True):
        out.append("| "+name+" | "+" | ".join(f"{z:+.7f}" for z in row)+" |")
    for label,axis in (("Update position",4),("Delay",3)):
        out += ["",f"### {label} in bits","",*header]
        for k,order in enumerate(("Front","Back")):
            for j,col in enumerate(m.sum(axis=axis)[:,:,k].transpose(2,0,1)/N,1):
                out.append(f"| {order} · {j} | {stats(col)} |")
    out += ["","## Reproduction","",
            "The [receipt](feedback.json) stores prices and the full triangular attribution "
            "in integer units of 2⁻²⁰ bits. All 32 paths per panel were recomputed independently. "
            "The three previously priced endpoints had identical forecast digests. Each implementation "
            "emitted 3,686,400 predictions including the fair opening. For each of 110,592 active "
            "ticks the primary implementation evaluated 60 forward transitions and the independent "
            "one evaluated 62. Both advanced 30 posterior states per tick. "
            f"The calculations used {d['cpu_s']:.3f} CPU seconds over {d['elapsed_s']:.3f} seconds, "
            "including input checking. No new fit or native interaction.",""]
    return "\n".join(out)


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run",action="store_true")
    doc = run() if parser.parse_args().run else audit()
    write(screen.DEST/"FEEDBACK.md",render(doc))
    print("Persistent",doc["analysis"]["persistent"],"dominant",doc["analysis"]["dominant"])
