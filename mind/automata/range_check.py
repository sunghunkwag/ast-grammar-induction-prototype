"""Independent chronological replay and fixed-range decomposition of the Beta gap."""
import json
from pathlib import Path
import signal
import time

import numpy as np

from automata import verify,windows
from automata.prior import fit
from automata.screen import DEPTHS,OFFSETS,bits
from compare import cpu,digest,lock
from hiring.controls import check
from hiring.run import interrupt
from hiring.stats import _interval
from innovation.report import HOMES,interval
from innovation.score import group
from innovation.screen import sha
from judge import home
from judge.automata import data
from predictive.screen import streams
from renewal.report import write

DEST = Path("automata/results")
OUTPUT = DEST/"range.json"
INPUTS = ("automata/RANGE.md","automata/range_check.py","automata/results/windows.json",
          "automata/results/summary.json","automata/results/paths.npz")
RATE = np.array([[e+(1-2*e)*((program>>i)&1) for e in (.125,.25)
                  for program in range(256)]+[.5] for i in range(8)])


def sequential(y,d,priors):
    """One pass with normalized posteriors per suffix. First column is Beta."""
    check(priors.ndim==2 and priors.shape[1]==513 and (priors>=0).all() and
          np.allclose(priors.sum(axis=1),1),"Invalid program prior")
    p = np.full((len(y),1+len(priors)),.5)
    history = {}
    prefix = 0
    for t in range(len(y)):
        key = prefix & ((1<<d)-1)
        if key in history:
            n,count,last,index,weights = history[key]
            p[t,0] = (count+.5)/(n+1)
            change = weights@RATE[index]
            p[t,1:] = 1-change if last else change
        else:
            n = count = index = 0
            weights = priors.copy()
        bit = int(y[t])
        if n:
            flip = bit ^ last
            weights *= RATE[index] if flip else 1-RATE[index]
            weights /= weights.sum(axis=1,keepdims=True)
            index = (2*index+flip)%8
        history[key] = n+1,count+bit,bit,index,weights
        prefix = 2*key+bit
    return np.floor(p*65536+.5).astype(np.int64)


def check_paths(y,paths,hashes,costs):
    # A single count path and eight program paths serve the sixteen pairs.
    prices = home.price(y,paths)
    tags = [sha(q,"<u2").encode() for q in paths.T]
    index = np.array([[0,1+i%8] for i in range(16)])
    check(np.array_equal(np.array(tags)[index],hashes),"Chronological path mismatch")
    check(np.array_equal(prices[index],costs),"Chronological price mismatch")


def replay(a):
    homes = streams()
    clipped = np.empty((9,3,3))
    counts = np.zeros((9,3,3),dtype=np.int64)
    hashes = []
    rows = 0
    for k,d in enumerate(DEPTHS):
        samples = [[data(bits(stream[128*i:128*(i+1)]),d).logL for i in range(8)]
                   for stream in homes]
        for w,stream in enumerate(homes):
            training = [np.vstack([s[i] for j,s in enumerate(samples) if j!=w]) for i in range(8)]
            rows += sum(map(len,training))
            weights = np.stack([fit(z) for z in training])
            ids = np.array([sha(p,"<f8").encode() for p in weights]*2)
            for j,offset in enumerate(OFFSETS):
                check(np.array_equal(ids,a["priors"][:,w,j,k,0]),"Program prior mismatch")
                y = bits(stream[offset:offset+200])
                paths = sequential(y,d,weights)
                cols = [7+k,19+k]
                check_paths(y,paths,a["hashes"][:,w,j][:,cols],a["costs"][:,w,j][:,cols])
                if j:
                    original = paths[:,0]
                    q = np.clip(original,8192,57344)
                    hashes.append(sha(q,"<u2"))
                    counts[w,k] = np.cumsum(q!=original)[[199,799,1599]]
                    clipped[w,k] = home.price(y,q[:,None])[0]
    check(rows==a["fit_stats"][:,0,1].sum(),"Unexpected fit work")
    return dict(clipped=clipped.tolist(),counts=counts.tolist(),hashes=hashes)


def stats(x):
    vals = []
    for m in x.transpose(2,0,1):
        seed = _interval(m.mean(axis=1).tolist())
        means = m.mean(axis=0)
        omitted = (means.sum()-means)/8
        vals.append(dict(seed=seed,panel=group(seed["pairs"]),homes=means.tolist(),
                         omit=[float(omitted.min()),float(omitted.max())]))
    return vals


def windows_of(x):
    segments = np.diff(x,axis=2,prepend=0.)
    return np.concatenate((segments,x[:,:,2:]),axis=2)/[25,75,100,200]


def analyze(c,reference,receipt):
    pair = windows.compare(c,[19,20,21],[7,8,9])
    check(pair==reference,"Changed setting or price in matched window analysis")
    setting = np.array(pair["settings"])
    check(np.array_equal(setting[:8],setting[8:]),"Repeated panel mismatch")
    i,w = np.indices(setting.shape)
    adapt,beta = [c[i,w,1,base+setting] for base in (19,7)]
    clipped = np.asarray(receipt["clipped"])
    n = np.asarray(receipt["counts"])
    check(n.shape==clipped.shape==(9,3,3) and n.dtype.kind=="i" and
          np.isfinite(clipped).all(),"Invalid clipping receipt")
    ticks = np.diff(n,axis=-1,prepend=0)
    check(((ticks>=0)&(ticks<=[200,600,800])).all(),"Out of range count")
    prices = np.diff(clipped,axis=-1,prepend=0)
    check(((prices>0)&(prices<=[600,1800,2400])).all(),"Out of range price")
    check(len(receipt["hashes"])==27 and all(len(bytes.fromhex(x))==32 for x in receipt["hashes"]),
          "Invalid wire digest")
    limited = clipped[w,setting]
    gap = windows_of(adapt-beta)
    penalty = windows_of(limited-beta)
    residual = windows_of(adapt-limited)
    check(np.allclose(gap,penalty+residual,atol=1e-12,rtol=0),"Decomposition mismatch")
    mean = gap[:,:,-1].mean()
    effect = penalty[:,:,-1].mean()
    change = stats(penalty)
    return dict(gap=stats(gap),penalty=change,residual=stats(residual),
                frequency_pct=stats(windows_of(n[w,setting])*100/8),
                share_pct=float(100*effect/mean) if mean>0 else None,
                large=bool(effect>=.5*mean>0 and change[-1]["panel"]["lower"]>0))


def render(doc):
    r = doc["results"]
    lines = ["# Where the count advantage comes from","",
             "The [registered check](../RANGE.md) fixes the common depth from the [paired comparison](WINDOWS.md). The gap is the additional loss of transferred programs over private counts. The clipping penalty is the change in count loss from rounding its extreme forecasts back to the program range. The residual compares programs with clipped counts. Positive residuals favor the clipped counts. All losses are raw bits per byte.","",
             "| Window | Gap | Clipping penalty | Residual | Forecasts clipped |",
             "| --- | ---: | ---: | ---: | ---: |"]
    labels = ("gap","penalty","residual","frequency_pct")
    for j,name in enumerate(windows.LABELS):
        cols = [f"{r[k][j]['seed']['mean']:+.6f} {interval(r[k][j]['panel'])}" for k in labels[:3]]
        lines.append(f"| {name} | "+" | ".join(cols)+f" | {r['frequency_pct'][j]['seed']['mean']:.3f}% |")
    lines.extend(["","Intervals are descriptive paired 95% t intervals across eight panels, each used twice. All panels share the same nine homes. The [receipt](range.json) includes all 16 seed means and leave-one-home ranges for every window.",""])
    if r["share_pct"] is not None:
        lines.append(f"Clipping accounts for {r['share_pct']:.3f}% of the full gap. The registered large-contribution criterion was {'met' if r['large'] else 'missed'}.")
    lines.extend(["","The intervention changes only the count predictor’s range. It cannot estimate the effect of changing and retraining the transition model.","",
                  "## Full query by destination","","| Destination | Gap | Penalty | Residual | Clipped (%) |",
                  "| --- | ---: | ---: | ---: | ---: |"])
    for i,label in enumerate(HOMES):
        lines.append(f"| {label} | "+" | ".join(f"{r[k][-1]['homes'][i]:.6f}" for k in labels)+" |")
    lines.append("| Drop one home | "+" | ".join(f"[{r[k][-1]['omit'][0]:.5f}, {r[k][-1]['omit'][1]:.5f}]" for k in labels)+" |")
    lines.extend(["","## Replay work","",
        f"All 1,728 path comparisons and 5,184 prefix prices matched. Identical paths were computed once per visit and depth. This required 486 paths of 1,600 forecasts each plus 27 clipped count paths. The audit repeated all 216 full foreign fits on {doc['fit_rows']:,} training rows, with 16 EM updates per fit. It reused the original training row builder, optimizer and wire price table. An independent chronological implementation updated each private posterior by multiplication after the bit arrived. It used {doc['cpu_s']:.3f} CPU seconds and {doc['elapsed_s']:.3f} elapsed seconds including the public screen check. No new native steps or learner decision.",""])
    return "\n".join(lines)


def main():
    start,used = time.monotonic(),cpu()
    verify.verify()
    files = {k:digest(Path(k)) for k in INPUTS}
    with np.load(DEST/"paths.npz",allow_pickle=False) as f:
        a = dict(f)
    ref = json.loads(windows.RECEIPT.read_text())["results"]["automata"]["beta"]
    rows = int(a["fit_stats"][:,0,1].sum())
    if OUTPUT.exists():
        doc = json.loads(OUTPUT.read_text())
        check(files==doc["files"] and rows==doc["fit_rows"] and
              analyze(a["costs"],ref,doc["replay"])==doc["results"],"Changed range audit")
    else:
        with lock():
            signal.signal(signal.SIGTERM,interrupt)
            check(not OUTPUT.exists(),"Audit already complete")
            log = replay(a)
            result = analyze(a["costs"],ref,log)
            doc = dict(files=files,fit_rows=rows,replay=log,results=result,
                       elapsed_s=time.monotonic()-start,cpu_s=cpu()-used)
            tmp = OUTPUT.with_suffix(".tmp")
            tmp.write_text(json.dumps(doc,indent=2,allow_nan=False)+"\n")
            tmp.replace(OUTPUT)
    write(DEST/"RANGE.md",render(doc))
    print("Share of full gap (%)",doc["results"]["share_pct"],"large",doc["results"]["large"])


if __name__=="__main__":
    main()
