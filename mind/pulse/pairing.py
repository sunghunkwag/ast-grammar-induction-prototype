"""Post hoc matched block comparisons and answer-aware limits on path selection."""
import argparse
from collections import defaultdict
from fractions import Fraction
import json

from pathlib import Path
import signal
import time

import numpy as np
from scipy.stats import t

from compare import cpu,digest,lock
from hiring.controls import check
from hiring.run import interrupt
from judge import extended,home
from pulse import capacity,diagnostic,screen,verify
from pulse.report import band,row
from renewal.report import write


OUT = screen.DEST/"pairing.json"
FILES = ("pulse/PAIRING.md","pulse/pairing.py","tests/test_pulse_pairing.py",
         "pulse/results/diagnostic.json",*diagnostic.FILES)
KINDS = ("All events","First and second","First and mean return","Same 20 bytes")
LABELS = tuple(f"{menu} every {n}" for menu in ("Pair","All") for n in (16,4,1))


def matched(y,gains):
    """One vote per home. Keep empty cells explicit and exclude them at reduction."""
    identities = defaultdict(list)
    bins = defaultdict(lambda:[[],[]])
    events = [[],[]]
    for i,block in enumerate(y.reshape(-1,16)):
        visits = identities[tuple(block)]
        j = int(bool(visits))
        bins[i//10][j].append(i)
        events[j].append(i)
        visits.append(i)
    repeated = [ids for ids in identities.values() if len(ids)>1]
    groups = [[events] if repeated else [],
              [([ids[0]],ids[1:2]) for ids in repeated],
              [([ids[0]],ids[1:]) for ids in repeated],
              [pair for pair in bins.values() if all(pair)]]
    values = np.zeros((4,8,2))
    for k,pairs in enumerate(groups):
        if pairs:
            values[k] = np.mean([np.stack([gains[:,ids].mean(axis=1) for ids in pair],axis=1)
                                 for pair in pairs],axis=0)
    return np.array([len(events[0]),len(events[1]),len(repeated),len(groups[3])]),values


def switching(fees):
    """Exact 2^-49 prices, stored as two integer limbs for portable checkpoints."""
    check(fees.shape==(8,1600,13) and fees.dtype==np.int64 and (fees>=0).all(),"Fee layout")
    columns = []
    for ids in ([7,9],list(range(13))):
        paths = fees[:,:,ids].astype(object)
        for width in (16,4,1):
            cost = paths.reshape(8,-1,width,len(ids)).sum(axis=2).min(axis=2).sum(axis=1)
            # Independent grouping by cumulative prices on each stored trajectory.
            for panel,q in enumerate(paths):
                cs = np.vstack((np.zeros((1,len(ids)),object),q.cumsum(axis=0)))
                ref = sum(min(b-a) for a,b in zip(cs[:-1:width],cs[width::width],strict=True))
                check(cost[panel]==ref,"Switch prices")
            columns.append([divmod(v,capacity.SCALE) for v in cost])
    return np.array(columns,np.int64).transpose(1,0,2)


def inspect(y,w,d,a,diag):
    name = f"fragment-{w}-1"
    key = [[home.version(d["files"]),screen.sha(a["training"],"<i8")],name,screen.sha(y,"u1")]
    extra = screen.checkpoint(screen.ROOT/(name+".npz"),key,None)["extra"]
    for i,q in enumerate(extra):
        verify.same(screen.tags(q),a["hashes"][i,w,1,377:],"Mixed paths")
        verify.same(home.price(y,q),a["costs"][i,w,1,377:],"Mixed costs")
    for key,values in diagnostic.events(y,extra).items():
        verify.same(values,diag["cells"][key][w],"Registered events")
    fees = capacity.prices(np.where(y[None,:,None],extra,65536-extra))
    diff = fees[:,:,9].astype(object)-fees[:,:,7].astype(object)
    gains = diff.reshape(8,100,16).sum(axis=-1).astype(float)/(2*capacity.SCALE)
    counts,means = matched(y,gains)
    return dict(counts=counts,means=means,floors=switching(fees))


def bounds(floors,a):
    check(floors.shape==(9,8,6,2) and floors.dtype==np.int64 and (floors>=0).all() and
          (floors[:,:,:,1]<capacity.SCALE).all() and (floors[:,:,:,0]<=9600).all(),"Price layout")
    exact = floors[...,0].astype(object)*capacity.SCALE+floors[...,1].astype(object)
    check((exact[:,:,:3]>=exact[:,:,3:]).all() and (np.diff(exact.reshape(9,8,2,3),axis=3)<=0).all(),
          "Selection nesting")
    charges,gains = [],[]
    for w in range(9):
        paid = Fraction()
        saved = [Fraction()]*6
        for i in range(16):
            prices = a["costs"][i,w,1,:,2]
            paid += Fraction(prices[0])+capacity.CHARGE
            best = Fraction(min(prices[:377]))
            for j,units in enumerate(exact[w,i%8]):
                lower = Fraction(units,capacity.SCALE)-capacity.ALLOWANCE
                check(0<=lower<=min(prices[[384,386]] if j<3 else prices[377:390]),"Excess price floor")
                saved[j] += max(Fraction(),best-lower)
        charges.append(paid)
        gains.append(saved)
    rates = []
    for drop in (None,*range(9)):
        keep = [w for w in range(9) if w!=drop]
        rates.append([float(100*sum(gains[w][j] for w in keep)/sum(charges[w] for w in keep))
                      for j in range(6)])
    return rates


def contrasts(counts,means):
    stats = []
    for k in range(4):
        keep = counts[:,3 if k==3 else 2]>0
        x = means[keep,k].mean(axis=1)
        check(len(x)>2 and not means[~keep,k].any(),"Unmatched or insufficient homes")
        z = np.column_stack((x,x[:,1]-x[:,0]))
        reduced = np.stack([np.delete(z,i,axis=0).mean(axis=0) for i in range(len(z))])
        all_rows = np.vstack((z.mean(axis=0),reduced))
        stats.append(dict(eligible=int(keep.sum()),avg=all_rows[0].tolist(),
                          low=reduced.min(axis=0).tolist(),high=reduced.max(axis=0).tolist(),
                          reversal=bool((all_rows[:,0]<0).all() and (all_rows[:,1]>0).all()),
                          contrast=bool((all_rows[:,2]>0).all())))
    return stats


def analyze(data,a,diag):
    n,m = data["counts"],data["means"]
    check(set(data)=={"counts","means","floors"} and n.shape==(9,4) and n.dtype==np.int64 and
          m.shape==(9,4,8,2) and m.dtype==np.float64 and np.isfinite(m).all() and
          (np.abs(m)<=48).all(),"Pairing layout")
    verify.same(n[:,:2],diag["cells"]["count"],"First and repeat counts")
    check((n>=0).all() and (n[:,2]<=n[:,:2].min(axis=1)).all() and
          ((n[:,2]>0)==(n[:,1]>0)).all() and (n[:,3]<=np.minimum(10,n[:,:2].min(axis=1))).all(),
          "Impossible matched counts")
    verify.same(m[:,1,:,0],m[:,2,:,0],"Different first visit")
    fees = np.asarray(diag["cells"]["cost"])
    target = (fees[:,:,:,9]-fees[:,:,:,7]).transpose(0,2,1)
    keep = n[:,1]>0
    check(np.allclose(m[keep,0]*2*n[keep,None,:2],target[keep],atol=1e-9,rtol=0),"Unmatched benefits")
    stats = contrasts(n,m)
    return dict(summary=stats,reversal=all(s["reversal"] for s in stats),
                contrast=all(s["contrast"] for s in stats),savings=bounds(data["floors"],a))


def pins():
    return {p:digest(Path(p)) for p in FILES}


def run():
    with lock():
        signal.signal(signal.SIGTERM,interrupt)
        check(not OUT.exists(),"Pairing complete")
        start,used = time.monotonic(),cpu()
        files = pins()
        d,a = verify.audit()
        diag = diagnostic.audit()
        data,_ = extended.verify_inputs(screen.OFFSETS)
        rows = []
        for w,buf in enumerate(data):
            y = np.unpackbits(np.frombuffer(buf[18225:18425],dtype=np.uint8),bitorder="big")
            key = [home.version(files),w,screen.sha(y,"u1")]
            rows.append(screen.checkpoint(screen.ROOT/f"pairing-{w}.npz",key,
                                          lambda:inspect(y,w,d,a,diag)))
        cells = home.stack(rows)
        answer = analyze(cells,a,diag)
        doc = dict(files=files,cells={k:v.tolist() for k,v in cells.items()},analysis=answer,
                   elapsed_s=time.monotonic()-start,cpu_s=cpu()-used)
        check(files==pins(),"Modified pairing inputs")
        tmp = OUT.with_suffix(".tmp")
        tmp.write_text(json.dumps(doc,separators=(",",":"),allow_nan=False)+"\n")
        tmp.replace(OUT)
        return doc


def audit():
    doc = json.loads(OUT.read_text())
    _,a = verify.audit()
    diag = diagnostic.audit()
    z = {k:np.array(v) for k,v in doc["cells"].items()}
    check(doc["files"]==pins() and doc["analysis"]==analyze(z,a,diag)
          and 0<doc["cpu_s"]<np.inf and 0<doc["elapsed_s"]<np.inf,"Pairing receipt mismatch")
    return doc


def render(doc):
    a = doc["analysis"]
    n = np.asarray(doc["cells"]["counts"])
    m = np.asarray(doc["cells"]["means"]).mean(axis=2)
    def result(z):
        return "passed" if z else "failed"
    def interval(s,j):
        return f"[{s['low'][j]:+.5f}, {s['high'][j]:+.5f}]"
    table = ["# Does sharing help specifically on repeats?","",
             f"The [post hoc test](../PAIRING.md) **{result(a['reversal'])}** the requirement for "
             "a loss on first appearances and a saving on repeats in all four comparisons and all "
             f"home omissions. The weaker requirement that sharing help more on repeats "
             f"**{result(a['contrast'])}**. Neither result can promote Pulse.","",
             "## Matching within each home","",
             "Positive entries mean that Pulse used fewer bits per byte than Independent. The "
             "registered pooled event comparison in [the first analysis](DIAGNOSTIC.md) weights "
             "individual blocks equally. Here each eligible home gets one vote after averaging "
             "the eight paired forecasts. The contrast is the repeat benefit minus the first "
             "benefit. The intervals are descriptive Student 95% intervals over eligible homes. "
             "The last three columns give the full range after dropping one eligible home.","",
             row("Matching","Homes","First","Repeat","Contrast","Contrast 95%","Omit first",
                 "Omit repeat","Omit contrast"),row("---",*(["---:"]*8))]
    for k,s in enumerate(a["summary"]):
        j = n[:,3 if k==3 else 2]>0
        v = m[j,k,1]-m[j,k,0]
        table.append(row(KINDS[k],s["eligible"],*[f"{x:+.5f}" for x in s["avg"]],
                         band(v,t.ppf(.975,len(v)-1)),*[interval(s,i) for i in range(3)]))
    table += ["","The first row compares all first events to all returns within the same home. "
              "The next two rows give each repeated identity one vote. They match the first "
              "appearance to the second or to all subsequent returns averaged together. The last "
              "row gives one vote to each aligned 20-byte bin containing both types. A dash means "
              "that home has no eligible comparison. Differences below are contrasts.","",
              row("Home","First","Repeats","Repeated identities","Mixed bins",*KINDS),
              row("---",*(["---:"]*8))]
    for i,name in enumerate(capacity.HOMES):
        table.append(row(name,*n[i],*[f"{m[i,k,1]-m[i,k,0]:+.5f}" if n[i,3 if k==3 else 2] else "—"
                                     for k in range(4)]))
    table += ["",f"{n[:,2].sum()} distinct identities returned and {n[:,3].sum()} of 90 bins "
              "contained both event types. Repeats necessarily come later than their matched "
              "first occurrence. Earlier context and other simultaneous changes can differ. "
              "This analysis describes an association on spent queries.","",
              "## Could a better decision about sharing clear the gate?","",
              "Each percentage gives a charged upper bound after granting the judge the answers. "
              "Pair allows the two fixed trajectories Pulse and Independent. All allows all 13 "
              "new trajectories in the same paired panel. Columns give the number of bits between "
              "switches. The one-bit limit also covers rounded convex mixtures on these paths. "
              "A mixture cannot assign the realized bit more probability than the larger endpoint.","",
              row("Omitted",*LABELS),row("---",*(["---:"]*6))]
    for name,z in zip(("None",*capacity.HOMES),a["savings"],strict=True):
        table.append(row(name,*[f"{v:.7f}%" for v in z]))
    table += ["","All experts keep their uninterrupted shadow states. The judge can instead fall "
              "back for the whole query to the best of 377 earlier alternatives. The bounds do "
              "not cover changed state updates, different emissions or switching into earlier "
              "alternatives during the query.","",
              "The [receipt](pairing.json) stores counts, paired means and price sums as whole "
              "bits plus integer remainders in units of 2⁻⁴⁹ bits. Two summations checked each "
              "of 432 selection prices. The judge checked 1,497,600 original wire predictions, "
              "subtracted one millionth of a bit per visit for pricing error and retained the "
              f"original denominator. The calculation took {doc['cpu_s']:.3f} CPU seconds over "
              f"{doc['elapsed_s']:.3f} elapsed seconds. Public replay reconstructs comparisons "
              "from these aggregates. Private replay is needed to recover the matches.",""]
    return "\n".join(table)


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run",action="store_true")
    d = run() if parser.parse_args().run else audit()
    write(screen.DEST/"PAIRING.md",render(d))
    print("Pairing",d["analysis"]["reversal"],d["analysis"]["contrast"],d["analysis"]["savings"][0])
