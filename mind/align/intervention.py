"""Paired positive controls for gapped alignment on transformed historical bits."""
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
from judge import align as engine,extended,home
from renewal.report import write

OUT = screen.DEST/"intervention.json"
FILES = ("align/INTERVENTION.md","align/intervention.py","align/SCREEN.md","align/direct.py",
         "judge/align.py","align/screen.py","align/verify.py","align/results/paths.npz",
         "align/results/summary.json","tests/test_align_intervention.py",
         "influence/screen.py","compare.py","judge/extended.py","renewal/report.py")
MODES = ("Round 1","Round 2","Round 3","Round 4","Rigid","Fixed","Single","Short","Shuffle","Teacher")
TREATMENTS = ("Unchanged","Insert 1","Insert 3","Skip 1","Skip 3")
WINDOWS = ("5–8","9–16","5–16")
SEGMENTS = (slice(4,8),slice(8,16),slice(4,16))
G = 3
SCALE = 1<<20


def stimuli(pieces):
    """Keep all cases, including completely ambiguous repetitions."""
    check(pieces.ndim==2 and pieces.shape[1]==64 and np.all((pieces==0)|(pieces==1)),"Source")
    x = np.zeros((len(pieces),5,80),dtype=np.uint8)
    x[:,:,:48] = pieces[:,None,:48]
    x[:,:,48:68] = pieces[:,None,12:32]
    x[:,0,68:] = pieces[:,32:44]
    for j,k in enumerate((1,3),1):
        x[:,j,68:68+k] = pieces[:,:k]
        x[:,j,68+k:] = pieces[:,32:44-k]
        x[:,j+2,68:] = pieces[:,32+k:44+k]
    return x


def batch(net,rows,laws):
    """All cases end on a block boundary. Only the final block is measured."""
    check(rows.shape[1:]==(80,) and 0<len(rows)<=20 and laws.shape==(4,16),"Batch")
    y = rows.ravel()
    # Index 5 is (0,0), index 0 is Fixed.
    joined = np.vstack([laws,np.full(16,5),np.zeros(16,dtype=np.int64)])
    q = [net.predict(y,joined)]
    for mode in ("single","short","shuffle","teacher"):
        q.append(net.predict(y,laws[-1:],mode))
    return np.column_stack(q).reshape(len(rows),80,len(MODES))[:,64:].copy()


def evaluate(x,laws):
    rows = x.reshape(-1,80)
    codes = []
    for i in range(0,len(rows),20):
        data = rows[i:i+20]
        p = batch(engine,data,laws)
        check(np.array_equal(p,batch(direct,data,laws)),"Independent prediction mismatch")
        if not i:
            for j in range(5):
                check(np.array_equal(p[j],batch(direct,data[j:j+1],laws)[0]),"Batching drift")
        codes.append(p)
    q = np.concatenate(codes).reshape(len(x),5,16,len(MODES))
    check((q[:,:,:4]==q[:,:1,:4]).all(),"Noncausal pre-intervention output")
    fee = screen.UNITS[np.where(x[:,:,64:,None],q,65536-q)-1]
    price = np.stack([fee[:,:,s,:].sum(axis=2) for s in SEGMENTS],axis=2)
    diff = price-price[:,:,:,G,None]
    counts = np.stack([(diff>0).sum(axis=0),(diff==0).sum(axis=0),
                       np.stack([(q[:,:,s,:]!=q[:,:,s,G,None]).any(axis=2).sum(axis=0)
                                 for s in SEGMENTS],axis=1)],axis=-1)
    return dict(price=price.sum(axis=0),counts=counts,
                tag=np.asarray(screen.sha(q,"<u2"),dtype="S64"))


def pins():
    return {n:digest(Path(n)) for n in FILES}


def field(p):
    return np.vstack((p.sum(axis=0,keepdims=True),p.sum(axis=0)-p))


def analyze(price,counts):
    check(price.shape==(9,5,3,10) and price.dtype==np.int64 and counts.shape==(*price.shape,3)
          and counts.dtype==np.int64,"Missing prices")
    check((price>0).all() and (price<=128*3*SCALE*np.array([4,8,12])[None,None,:,None]).all()
          and np.array_equal(price[:,:,2],price[:,:,0]+price[:,:,1]),"Invalid intervention windows")
    wins,ties,changes = np.moveaxis(counts,-1,0)
    check((counts>=0).all() and (wins+ties<=128).all() and (changes<=128).all()
          and (128-ties<=changes).all() and (ties[...,G]==128).all()
          and (changes[...,G]==0).all() and (changes[:,:,2]>=changes[:,:,:2].max(axis=2)).all()
          and (changes[:,:,2]<=changes[:,:,:2].sum(axis=2)).all(),"Intervention counts")
    delta = price-price[:,:,:,G,None]
    check(((ties<128)|(delta==0)).all() and ((wins>0)|(delta<=0)).all()
          and ((wins+ties<128)|(delta>=0)).all(),"Prices contradict counts")
    costs = price[:,:,2]
    saving = costs[:,:,4]-costs[:,:,G]
    shifted = costs[:,1:].sum(axis=1)
    benefit = saving[:,1:].sum(axis=1)
    diff = -np.diff(shifted[:,:4],axis=1)
    tests = np.column_stack([benefit,benefit-4*saving[:,0],saving[:,1:3].sum(axis=1),
                             saving[:,3:].sum(axis=1),shifted[:,5]-shifted[:,G],diff])
    totals = field(tests)
    positive = (totals>0).all(axis=0)
    specific = bool(positive[:4].all())
    growing = bool(positive[5:].all() and (np.diff(totals[:,5:],axis=1)>=0).all())
    return dict(shift_specific=specific,learning=bool(specific and positive[4] and growing),
                growing=growing,positive=positive.tolist(),totals=totals.tolist())


def run():
    with lock():
        signal.signal(signal.SIGTERM,interrupt)
        check(not OUT.exists(),"Completed intervention")
        start,used = time.monotonic(),cpu()
        files = pins()
        _,a = verify.audit()
        data,_ = extended.verify_inputs(screen.OFFSETS)
        parts = []
        for i,buf in enumerate(data):
            laws = verify.refit(a["training"],i)[0][screen.ROUND]
            bits = np.unpackbits(np.frombuffer(buf[:1024],dtype=np.uint8),bitorder="big")
            x = stimuli(bits.reshape(128,64))
            key = [home.version(files),i,screen.sha(x,"u1"),screen.sha(laws,"u1")]
            part = screen.checkpoint(screen.ROOT/f"intervention-{i}.npz",key,lambda:evaluate(x,laws))
            parts.append(part)
            print("Verified paired shifts",i+1,flush=True)
        cells = home.stack(parts)
        doc = dict(files=files,price=cells["price"].tolist(),counts=cells["counts"].tolist(),
                   tags=[x.decode() for x in cells["tag"]],analysis=analyze(cells["price"],cells["counts"]),
                   cpu_s=cpu()-used,elapsed_s=time.monotonic()-start)
        check(files==pins(),"Changed underlying files")
        tmp = OUT.with_suffix(".tmp")
        tmp.write_text(json.dumps(doc,separators=(",",":"),allow_nan=False)+"\n")
        tmp.replace(OUT)
        return doc


def audit():
    d = json.loads(OUT.read_text())
    check(d["files"]==pins() and len(d["tags"])==9 and all(len(x)==64 for x in d["tags"])
          and d["analysis"]==analyze(np.array(d["price"]),np.array(d["counts"])) and
          all(0<d[k]<np.inf for k in ("cpu_s","elapsed_s")),"Changed intervention")
    return d


def stats(x):
    mu = x.mean()
    half = 2.306004135204166*x.std(ddof=1)/3
    omit = (x.sum()-x)/8
    return (f"{mu:+.7f} | [{mu-half:+.7f}, {mu+half:+.7f}] | "
            f"[{omit.min():+.7f}, {omit.max():+.7f}]")


def render(doc):
    price,counts = np.asarray(doc["price"]),np.asarray(doc["counts"])
    r = doc["analysis"]
    status = lambda condition:"passed" if condition else "failed"
    lines = ["# Can the filter follow a known shift?","",
             f"The [shift-specific response criterion](../INTERVENTION.md) **{status(r['shift_specific'])}**. "
             f"The additional experience criterion **{status(r['learning'])}**. "
             "These are controlled transformations of the same 1,152 historical prefixes from nine homes. "
             "The inserted or skipped pieces are constructed by the external judge. Only earlier bits "
             "are visible to the filter. All five treatments share four identical opening outcomes and "
             "forecast sequences for each predictor. All prefixes count, including ambiguous copies.","",
             "## Effect of a known shift","",
             "Savings are comparator cost minus fourth-round Align cost in bits per observed bit on "
             "continuation bits 5–16. The second row subtracts savings on unchanged copies from average "
             "savings over four shifts. Adjacent savings compare successive Align fits on the same "
             "shifted observations. Intervals are descriptive 95% Student intervals over paired "
             "home means. Each omission keeps historical fits fixed.","",
             "| Comparison | Savings | Home interval | Omit one | Positive throughout |",
             "|---|---:|---:|---:|---|"]
    names = ("Rigid on shifts","Excess over unchanged","Rigid on insertions","Rigid on skips",
             "Fixed on shifts","Round 1 to 2","Round 2 to 3","Round 3 to 4")
    test = np.array(r["totals"],dtype=np.int64)
    use = (test[0]-test[1:])/(128*12*SCALE*np.array([4,4,2,2,4,4,4,4]))
    for label,col,positive in zip(names,use.T,r["positive"],strict=True):
        lines.append(f"| {label} | {stats(col)} | {'yes' if positive else 'no'} |")
    lines += ["",f"Three positive nonshrinking gains across all omissions **{status(r['growing'])}**. "
              "This check concerns loss on constructed shifts only.","",
              "## Costs on each home","",
              "Raw rates in bits per observed bit. Shifted rates average the four interventions equally.","",
              "| Home | Unchanged Align | Unchanged Rigid | Shifted Rigid | Shifted Fixed | R1 | R2 | R3 | R4 |",
              "|---|"+"---:|"*8]
    for name,p in zip(HOMES,price,strict=True):
        x = np.r_[p[0,2,[3,4]],p[1:,2].mean(axis=0)[[4,5,0,1,2,3]]]/(SCALE*128*12)
        lines.append("| "+name+" | "+" | ".join(f"{z:.7f}" for z in x)+" |")
    lines += ["","## Recovery over time","",
              "Positive numbers favor Align at round four. Wins and ties compare the integer price of the "
              "entire window. Changed counts any difference in wire codes. The pooled shift row includes "
              "4,608 cases. Each constituent treatment and the unchanged row include 1,152. "
              "A prefix contributes to every treatment. Counts are dependent.","",
              "| Treatment | Bits | Comparator | Savings | Home interval | Omit one | Wins | Ties | Changed |",
              "|---|---|---|---:|---:|---:|---:|---:|---:|"]
    for i,treatment in enumerate((*TREATMENTS,"All shifts")):
        s = slice(i,i+1) if i<5 else slice(1,None)
        for j,window in enumerate(WINDOWS):
            amount = price[:,s,j].mean(axis=1)/(128*SCALE*(4,8,12)[j])
            for k,name in enumerate(MODES):
                if k==G:
                    continue
                values = amount[:,k]-amount[:,G]
                wins,ties,changed = counts[:,s,j,k].sum(axis=(0,1))
                lines.append(f"| {treatment} | {window} | {name} | {stats(values)} | {wins} | {ties} | {changed} |")
    # Each 20-case batch has 1,536 active ticks. Six recurrent paths, three
    # individual interventions and twenty fixed-state counterfactuals.
    lines += ["","## Audit","",
              "Two implementations each priced 921,600 continuation predictions from 5,760 cases "
              "and ten methods. Five isolated cases per home verified independence from batching. "
              "The primary judge evaluated 12,828,672 filter transitions including unused prefixes "
              "and teacher actions. The independent check repeated them and evaluated 20,880 more "
              "for the isolated cases. No new native or training work. "
              f"The [receipt](intervention.json) records {doc['cpu_s']:.3f} CPU seconds over "
              f"{doc['elapsed_s']:.3f} seconds, including public input verification. "
              "The constructed streams cannot change the [opportunity decision](RESULTS.md).",""]
    return "\n".join(lines)


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run",action="store_true")
    doc = run() if parser.parse_args().run else audit()
    write(screen.DEST/"INTERVENTION.md",render(doc))
    print("Shift-specific",doc["analysis"]["shift_specific"],"learning",doc["analysis"]["learning"])
