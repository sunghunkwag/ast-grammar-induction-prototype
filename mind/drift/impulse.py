"""Isolate a single process noise decision at a fixed support-selected width."""
import argparse
from hashlib import sha256
import json
from math import fsum
import multiprocessing
from pathlib import Path
import signal
import time

import numpy as np
from scipy.special import log_ndtr, ndtr

from compare import cpu, digest, lock
from drift import direct, forks, screen, verify
from hiring.controls import check
from hiring.run import interrupt, worker_start
from innovation.report import HOMES
from judge import drift, extended
from judge.cycle import LOSS
from renewal.report import write

DEST = screen.DEST
OUT = DEST/"impulse.json"
REPORT = DEST/"IMPULSE.md"
FILES = ("drift/IMPULSE.md","drift/SCREEN.md","drift/impulse.py","drift/forks.py",
         "drift/direct.py","judge/drift.py","drift/verify.py","tests/test_drift_impulse.py",
         "judge/cycle.py","judge/extended.py","compare.py","innovation/report.py",
         "drift/results/paths.npz","drift/results/summary.json")
T = 2.306004135204166
POLICIES = ("Skip","Isotropic","Constant")
GROUPS = ("All","Surprising","Other","Surprising minus other")


def forecast(m,cov,x):
    u = np.einsum("...ij,...j->...i",cov,x)
    sd = np.sqrt(1+(u*x).sum(axis=-1))
    r = (m*x).sum(axis=-1)/sd
    return np.clip(np.floor(65536*ndtr(r)+.5),512,65024).astype(np.int32),u,sd,r


def update(m,cov,s,x,h,b,c):
    """Condition on the current measurement. Return the covariance before process noise."""
    code,u,sd,r = forecast(m,cov,x)
    z = h*r
    logp = log_ndtr(z)
    lam = np.exp(-z*z*.5-.5*np.log(2*np.pi)-logp)
    next_mean = m+u*(h*lam/sd)[...,None]
    decrease = np.clip(lam*(lam+z),0.,1.)/sd**2
    base = cov-decrease[...,None,None]*(u[...,None]*u[...,None,:])
    surprise = (3*s+np.clip(-logp/np.log(2)-1,-1,3))*.25
    amount = np.exp2(np.clip(b+c*surprise,-20,-1))
    return code,next_mean,base,surprise,amount


def probe(y,theta,width):
    """Walk the entire forecast sequence, then fork each saved posterior in parallel."""
    n = len(y)
    check(2<=width<=17 and 2*width<n<=1600,"Probe coverage")
    a,b,c = theta.astype(float)/256
    x = drift._design(y)[1][:,width-2]
    h = 2.*y-1
    unit = x[:,:,None]*x[:,None,:]/(x*x).sum(axis=1)[:,None,None]
    mean = np.zeros((width,6))
    cov = np.tile(np.eye(6)*2**a,(width,1,1))
    surprise = np.zeros(width)
    code = np.empty(n,dtype=np.int32)
    m,p,s,q = np.empty((n,6)),np.empty((n,6,6)),np.empty(n),np.empty(n)
    for t in range(n):
        j = t%width
        code[t],m[t],p[t],s[t],q[t] = update(mean[j],cov[j],surprise[j],x[t],h[t],b,c)
        mean[j],cov[j],surprise[j] = m[t],p[t]+q[t]*unit[t],s[t]
    k = n-2*width
    # Two visits after each trigger are available for all branches.
    branches = np.stack((p[:k],p[:k]+q[:k,None,None]*np.eye(6)/6,p[:k]+2**b*unit[:k]),axis=1)
    first = slice(width,width+k)
    one,post,reduced,_,amount = update(m[:k,None],branches,s[:k,None],x[first,None],
                                      h[first,None],b,c)
    next_cov = reduced+amount[:,:,None,None]*unit[first,None]
    two = forecast(post,next_cov,x[2*width:,None])[0]
    return code,np.stack((one,two),axis=-1)


def tag(q):
    return sha256(q.astype("<u2").tobytes()).hexdigest().encode()


def outcomes(y,paths):
    return np.where(y[:,None],paths,65536-paths)


def summarize(y,width,factual,alternate):
    """Pool amounts by trigger stratum. Only counts and total tariffs leave the job."""
    n = len(y)-2*width
    check(alternate.shape==(n,3,2) and factual.shape==(len(y),),"Probe layout")
    actual = outcomes(y,factual[:,None])[:n,0]
    target = np.stack((y[width:width+n],y[2*width:]),axis=1)
    baseline = np.stack((factual[width:width+n],factual[2*width:]),axis=1)
    codes = np.concatenate((baseline[:,None],alternate),axis=1)
    costs = LOSS[np.where(target[:,None],codes,65536-codes)]
    counts,totals = [],[]
    for selected in (actual<=16384,actual>16384):
        counts.append(int(selected.sum()))
        totals.append([[fsum(costs[selected,i,k].tolist()) for k in (0,1)] for i in range(4)])
    return dict(width=width,counts=counts,totals=totals)


def one(job):
    w,support,query,laws,stags,qtags = job
    results = []
    for y,expected in ((support,stags),(query,qtags)):
        bank = drift.members(y,laws)
        check(np.array_equal(bank,direct.members(y,laws)),"Width replay mismatch")
        for i,cols in enumerate(bank.transpose(1,0,2)):
            check(np.array_equal([tag(v) for v in cols.T],expected[i]),"Member digest drift")
        if y is support:
            costs = np.array([[fsum(row.tolist()) for row in LOSS[outcomes(y,path)].T]
                              for path in bank.transpose(1,0,2)])
            widths = 2+costs.argmin(axis=1)
    for i,theta in enumerate(laws):
        width = int(widths[i])
        q,changes = probe(query,theta,width)
        independent,other = forks.probe(query,theta,width)
        check(np.array_equal(q,bank[:,i,width-2]) and np.array_equal(q,independent)
              and np.array_equal(changes,other),"Probe path drift")
        results.append(summarize(query,width,q,changes))
    print("Replayed interventions for home",w,flush=True)
    return results


def interval(values):
    avg = values.mean()
    margin = T*values.std(ddof=1)/3
    omit = (values.sum()-values)/8
    return dict(mean=float(avg),lo=float(avg-margin),hi=float(avg+margin),
                omit=[float(omit.min()),float(omit.max())],wins=int((values>0).sum()),
                homes=values.tolist(),positive=bool(avg>0 and (omit>0).all()))


def analyze(records):
    check(len(records)==9 and all(len(r)==8 for r in records),"Missing home or panel")
    widths = np.array([[r["width"] for r in row] for row in records])
    counts = np.array([[r["counts"] for r in row] for row in records])
    totals = np.array([[r["totals"] for r in row] for row in records])
    check(widths.dtype.kind=="i" and ((widths>=2)&(widths<=17)).all()
          and counts.shape==(9,8,2) and counts.dtype.kind=="i" and (counts>=0).all()
          and np.array_equal(counts.sum(axis=2),1600-2*widths),"Bad event accounting")
    bound = counts[...,None,None]
    check(totals.shape==(9,8,2,4,2) and np.isfinite(totals).all() and
          (totals<=7*bound).all() and (totals>=0).all() and ((totals==0)==(bound==0)).all(),
          "Invalid event prices")
    n = counts.sum(axis=1)
    total = totals.sum(axis=1)
    qty = np.column_stack((n.sum(axis=1),n))
    costs = np.concatenate((total.sum(axis=1,keepdims=True),total),axis=1)
    estimates = []
    positive = []
    for i in range(1,4):
        rows = []
        for j in range(3):
            if (qty[:,j]==0).any():
                rows.append(None)
            else:
                effect = (costs[:,j,i]-costs[:,j,0])/qty[:,j,None]
                rows.append(np.column_stack((effect,effect.sum(axis=1))))
        rows.append(None if any(v is None for v in rows) else rows[1]-rows[2])
        estimates.append([None if row is None else [interval(v) for v in row.T] for row in rows])
        positive.append(all(estimates[-1][k] is not None and estimates[-1][k][2]["positive"]
                            for k in (1,3)))
    events = int(n.sum())
    return dict(events=events,counts=qty.tolist(),estimates=estimates,
                directional=bool(positive[0] and positive[1]),adaptive=bool(positive[2]),
                work=dict(engines=2,verification_width_ticks_each=2*72*1600*16,
                          factual_width_ticks_each=72*1600,forks_each=3*events,
                          alternative_predictions_each=6*events))


def pin():
    return {p:digest(Path(p)) for p in FILES}


def run():
    with lock():
        signal.signal(signal.SIGTERM,interrupt)
        check(not OUT.exists(),"Completed intervention calculation")
        files = pin()
        start,used = time.monotonic(),cpu()
        data,_ = extended.verify_inputs(screen.OFFSETS)
        summary = json.loads((DEST/"summary.json").read_text())
        check(summary["evidence"]["paths.npz"]==files["drift/results/paths.npz"],"Evidence drift")
        i,j = screen.OFFSETS
        with np.load(DEST/"paths.npz",allow_pickle=False) as a:
            jobs = [(w,screen.bits(buf[i:j]),screen.bits(buf[j:j+200]),verify.refits(a,w)[:8],
                     a["support_member_tags"][w],a["member_tags"][w,:8]) for w,buf in enumerate(data)]
        with multiprocessing.get_context("fork").Pool(4,initializer=worker_start) as pool:
            records = pool.map(one,jobs,chunksize=1)
            pool.close()
            pool.join()
        check(files==pin(),"Inputs changed")
        doc = dict(files=files,records=records,analysis=analyze(records),
                   elapsed_s=time.monotonic()-start,cpu_s=cpu()-used)
        tmp = OUT.with_suffix(".tmp")
        tmp.write_text(json.dumps(doc,indent=2,allow_nan=False)+"\n")
        tmp.replace(OUT)


def render(doc):
    a = doc["analysis"]
    def result(key):
        return "passed" if a[key] else "failed"
    lines = ["# What did a single change in uncertainty accomplish?","",
             f"The directional criterion **{result('directional')}**. The separate test of changing "
             f"the noise amount **{result('adaptive')}**. The [registered probe](../IMPULSE.md) "
             "holds earlier observations and the private state fixed. At one update it skips "
             "process noise, gives all directions an equal share, or fixes the amount by setting "
             "the surprise coefficient to zero. The branch then resumes its ordinary dynamics. "
             "The measured outcomes cover the next two visits to that same position. A branch "
             "never changes any other experiment.","",
             "At the first visit, only the predictive variance can differ. At the second, the "
             "intervening observation can also have changed the mean. Positive numbers favor "
             "the factual update. Surprise means the trigger received at most 25% probability. "
             "Support selected a fixed width separately for each fit. The primary mixed forecast "
             "and the [eligibility decision](RESULTS.md) remain unchanged.","",
             "## Savings in bits per event","",
             "Pool the eight panels within a destination by event count, then equally weight all "
             "nine destinations. Joint savings sum both visits. The last contrast subtracts the "
             "other-event mean from the surprise mean within each destination. Positive joint "
             "savings and positive contrasts must survive all single-destination omissions for "
             "both Skip and Isotropic. Constant tests the separate amount criterion. The 95% "
             "Student intervals are descriptive. Triggers overlap and donor histories repeat.","",
             "| Intervention | Trigger | First | Second | Joint | Joint 95% | Omit one | Wins / 9 |",
             "|---|---|---:|---:|---:|---:|---:|---:|"]
    for policy,groups in zip(POLICIES,a["estimates"],strict=True):
        for category,est in zip(GROUPS,groups,strict=True):
            if est is None:
                lines.append(f"| {policy} | {category} | Insufficient coverage | | | | | |")
                continue
            first,second,joint = est
            lo,hi = joint["omit"]
            lines.append(f"| {policy} | {category} | {first['mean']:+.8f} | {second['mean']:+.8f} | "
                         f"{joint['mean']:+.8f} | [{joint['lo']:+.8f}, {joint['hi']:+.8f}] | "
                         f"[{lo:+.8f}, {hi:+.8f}] | {joint['wins']} |")
    lines += ["","## Event coverage","",
              "| Destination | Support widths in panel order | Eligible | Surprising | Other |",
              "|---|---|---:|---:|---:|"]
    for home,row,(total,s,o) in zip(HOMES,doc["records"],a["counts"],strict=True):
        widths = ", ".join(str(cell["width"]) for cell in row)
        lines.append(f"| {home} | {widths} | {total:,} | {s:,} | {o:,} |")
    lines += ["","## Computation","",
              f"Both engines agreed on all {a['events']:,} eligible triggers and all "
              f"{6*a['events']:,} counterfactual predictions. Each replayed 3,686,400 width "
              "forecasts across support and query, then 115,200 factual forecasts at selected "
              "widths. The second engine visits positions in parallel and uses a scaled "
              "complementary error function to evaluate conditional moments.","",
              f"The [receipt](impulse.json) includes per-panel totals, event counts and all home effects. "
              f"The calculation took {doc['cpu_s']:.3f} CPU seconds and {doc['elapsed_s']:.3f} "
              "elapsed seconds. No new training or native steps. These probes on familiar domains "
              "cannot establish transfer to a new kind.",""]
    return "\n".join(lines)


def validate():
    doc = json.loads(OUT.read_text())
    check(doc["files"]==pin() and doc["analysis"]==analyze(doc["records"]) and
          all(0<doc[k]<float("inf") for k in ("cpu_s","elapsed_s")),"Impulse receipt drift")
    write(REPORT,render(doc))
    return doc["analysis"]


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run",action="store_true")
    if parser.parse_args().run:
        run()
    result = validate()
    print("Events",result["events"],"directional",result["directional"],"adaptive",result["adaptive"])
