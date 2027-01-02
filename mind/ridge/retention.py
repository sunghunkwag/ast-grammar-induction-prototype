"""Reprice historical predictions under fixed, recent and accumulated donor rules."""
import argparse
from fractions import Fraction
from hashlib import sha256
import json
from pathlib import Path
import signal
from statistics import stdev
import time

import numpy as np

from compare import cpu,digest,lock
from hiring.controls import check
from hiring.run import interrupt
from innovation.report import HOMES

DEST = Path("ridge/results")
OUT,REPORT = DEST/"retention.json",DEST/"RETENTION.md"
FILES = ("partial/RETENTION.md","ridge/REPLAY.md","ridge/SCREEN.md","ridge/retention.py",
         "tests/test_ridge_retention.py","innovation/report.py","compare.py",
         "ridge/results/summary.json","ridge/results/paths.npz")
SCALE = 1<<20
LENGTHS = (768,)*16
STARTS = np.cumsum([0,*range(2,17)])
SETS = ("Donor first pair","Excluded first pair","Excluded last pair")
# First and latest coincide with cumulative in round one. Reuse that one fit.
MASKS = (3,15,63,255,12,48,192)
INDEX = [1<<i for i in range(8)]+[m for m in range(1,256) if m.bit_count()%2==0]
# The last three table slots hold the constant penalty versions at R4.
HISTORY = ((0,0,0),(1,4,0),(2,5,0),(3,6,0),(7,8,9))
NAMES = ("Cumulative","Latest","First","Saved vs latest","Saved vs first")
CRITICAL = 2.306004135204166  # two-sided Student 95%, eight degrees of freedom


def fit(donors,mask,u):
    """Recover a table from the eight included homes only. argmin keeps the first tie."""
    rows = [i for i in range(8) if mask>>i & 1]
    check(len(rows)==mask.bit_count() and u in (1,len(rows)),"Invalid historical subset")
    penalty = u*SCALE*(np.arange(17)!=0)
    return (donors[rows].sum(axis=0)+penalty).argmin(axis=-1).astype(np.uint8)


def reconstruct(training,policy,w):
    donors = np.delete(training,w,axis=0)
    segment = donors.sum(axis=0)
    tables = []
    for mask in MASKS:
        law = fit(segment,mask,mask.bit_count())
        tag = sha256(law.tobytes()).hexdigest().encode()
        check(policy[w,INDEX.index(mask)]==tag,"Historical policy drift")
        tables.append(law)
    tables.extend(fit(segment,m,1) for m in (255,192,3))
    # Aggregate the price arrays before gathering the chosen action. The
    # per-segment contexts and predictions generating these prices were reset.
    sets = np.stack([segment[:2].sum(axis=0),
                     training[w,:2].sum(axis=0),training[w,6:].sum(axis=0)])
    keys = np.stack(tables)[:,None,:,None]
    cells = np.take_along_axis(sets[None],keys,axis=-1)[...,0]
    prices = np.add.reduceat(cells,STARTS,axis=-1)
    return prices,[sha256(t.tobytes()).hexdigest() for t in tables[7:]]


def rate(totals,segments):
    """Average width rates. Every width scores all ticks after warmup, including partial tails."""
    return sum(Fraction(8*int(x),n*SCALE*segments)
               for x,n in zip(totals,LENGTHS,strict=True))/16


def measures(values):
    """Each row corresponds to one rule. Last two columns price paired savings."""
    full,latest,first = values
    return np.stack([full,latest,first,latest-full,first-full],axis=-1)


def criterion(last):
    """Use exact rates, including exact zero for the final-pair noninferiority check."""
    all_folds = last.sum(axis=0)
    groups = np.concatenate((all_folds[None],all_folds-last))
    passes = [(groups[:,0,3]>0).all(),(groups[:,1,3]>0).all(),(groups[:,2,4]>=0).all()]
    return list(map(bool,passes))


def statistics(rows):
    # Preserve the paired difference before converting to floating point.
    total = rows.sum(axis=0)
    mean = np.asarray(total/9,dtype=float)
    omit = np.asarray((total-rows)/8,dtype=float)
    folds = np.asarray(rows,dtype=float)
    margin = np.array([CRITICAL*stdev(col.tolist())/3 for col in folds.T])
    return dict(folds=folds.tolist(),mean=mean.tolist(),lo=(mean-margin).tolist(),
                hi=(mean+margin).tolist(),omit=omit.tolist())


def analyze(training,policy):
    check(training.shape==(9,8,152,17) and training.dtype==np.int64 and
          (training>=0).all() and (training<=768*7*SCALE).all(),"Historical price inventory")
    check(policy.shape==(9,136) and policy.dtype==np.dtype("S64"),"Historical digest inventory")
    totals,constant = zip(*(reconstruct(training,policy,w) for w in range(9)),strict=True)
    raw = np.stack(totals)
    costs = np.empty((9,10,3),dtype=object)
    for i,j,k in np.ndindex(costs.shape):
        costs[i,j,k] = rate(raw[i,j,k],16 if k==0 else 2)
    # Fold, round, set, measure.
    rates = np.stack([measures(costs[:,idx,:].transpose(1,0,2)) for idx in HISTORY],axis=1)
    passed = criterion(rates[:,3])
    metrics = [[statistics(rates[:,r,k]) for r in range(5)] for k in range(3)]
    def effect(full,control):
        # Holding either reference constant gives the same change in savings.
        delta = np.concatenate([full[:,:,:1]-control[:,:,:1],
                                control[:,:,3:]-full[:,:,3:]],axis=-1)
        return [statistics(delta[:,k]) for k in range(3)]
    # Also record the saved bits per reset segment, averaged over widths.
    per_segment = raw.sum(axis=-1).astype(object)
    for k,n in enumerate((16,2,2)):
        per_segment[:,:,k] *= Fraction(1,16*n*SCALE)
    bits = [measures(per_segment[:,idx,:].transpose(1,0,2)) for idx in HISTORY[3:]]
    return dict(masks=[*MASKS,255,192,3],volume=[m.bit_count() for m in MASKS]+[1,1,1],
                bits_per_width=list(LENGTHS),units=raw.tolist(),constant_tags=list(constant),
                metrics=metrics,penalty=effect(rates[:,3],rates[:,4]),penalty_bits=effect(*bits),
                checks=passed,passed=all(passed))


def row(*cells):
    return "| "+" | ".join(map(str,cells))+" |"


def details(record,labels):
    out = [row("Fold",*labels),"| --- |"+" ---: |"*len(labels)]
    for name,values in zip(HOMES,record["folds"],strict=True):
        out.append(row(name,*(f"{v:+.7f}" for v in values)))
    out.append(row("Mean",*(f"{v:+.7f}" for v in record["mean"])))
    out.append(row("95% across folds",*(f"[{a:+.7f}, {b:+.7f}]"
                                         for a,b in zip(record["lo"],record["hi"],strict=True))))
    for name,values in zip(HOMES,record["omit"],strict=True):
        out.append(row("Omit "+name,*(f"{v:+.7f}" for v in values)))
    return out


def render(doc):
    a = doc["analysis"]
    verdict = "met" if a["passed"] else "missed"
    out = ["# Does accumulating experience preserve earlier performance?","",
           f"Accumulation **{verdict} the historical retention criterion**. The [registration](../SCREEN.md) "
           "and [replay decision](../REPLAY.md) preserve the [prior criterion](../../partial/RETENTION.md). "
           "This historical diagnostic cannot qualify a learner, establish "
           "native retention or show generalization to new kinds.","",
           "## Fourth round","",
           "Savings are raw bits per byte after warmup. Positive savings favor cumulative "
           "training. The first two rows require a strict improvement over keeping the latest pair. "
           "The last requires performance at least as good as freezing the first pair. Each requirement "
           "must hold in the full mean and with each fold omitted in turn. Decisions use exact fractions.","",
           row("Set","Against","Mean saving","95% across folds","Drop one fold","Passed"),
           "| --- | --- | ---: | ---: | ---: | --- |"]
    for k,passed in enumerate(a["checks"]):
        entry = a["metrics"][k][3]
        j = 3 if k<2 else 4
        omit = [r[j] for r in entry["omit"]]
        out.append(row(SETS[k],NAMES[j-2],f"{entry['mean'][j]:+.7f}",
                       f"[{entry['lo'][j]:+.7f}, {entry['hi'][j]:+.7f}]",
                       f"[{min(omit):+.7f}, {max(omit):+.7f}]","yes" if passed else "no"))
    out += ["","Each fold excludes one home from fitting. The donor first pair measures reuse of "
            "the first two training segments from each of eight donors. The other sets use the first "
            "two and last two historical segments from the excluded home. No training includes that home. "
            "The folds share donors, so paired Student intervals across nine folds are descriptive.","",
            "Each historical segment starts empty. Each private regression updates from tick zero. "
            "Every width scores ticks 256 through 1,023 inclusive, including any incomplete tail. "
            "Divide each width's loss by 96 bytes per segment and average all 16 rates equally. "
            "These are archived integer prices in units of 2⁻²⁰ bits, excluding penalties. The "
            "[primary screen](RESULTS.md) instead prices mixed predictions on different fragments.","",
            "## Loss by round","",
            "Each donor contributes a pair of segments per round. Latest keeps just the newest "
            "pair and First keeps just the initial pair. All three policies use the same volume-scaled "
            "penalty convention. Each line averages nine folds.","",
            row("Set","Round",*NAMES),"| --- | --- |"+" ---: |"*5]
    for name,entries in zip(SETS,a["metrics"],strict=True):
        for j,entry in enumerate(entries[:4]):
            out.append(row(name,j+1,*(f"{x:+.7f}" for x in entry["mean"])))
    out += ["","## Penalty intervention at round four","",
            "Hold u at one. The first column of changes replaces only the cumulative policy and holds "
            "either comparator fixed. The last two columns also refit the named comparator with u equal "
            "to one. Positive changes mean greater savings from accumulation. The intervention leaves "
            "the registered decision unchanged. The first three tables use bits per byte as above. "
            "The next three give total change in bits per reset segment, including only the 768 scored bits "
            "and averaging all widths equally.",""]
    for label,key in (("bits per byte","penalty"),("bits per 128-byte segment","penalty_bits")):
        for name,entry in zip(SETS,a[key],strict=True):
            out += [f"### {name} · {label}","",*details(entry,("Only cumulative","Both vs latest","Both vs first")),""]
    out += ["## All folds and omissions","",
            "The fold name identifies the excluded home. Omission removes an entire fold from the "
            "mean and leaves fitted policies fixed. Each fifth table holds u at one for all rules.",""]
    for name,entries in zip(SETS,a["metrics"],strict=True):
        for label,entry in zip(("R1","R2","R3","R4","R4 constant penalty"),entries,strict=True):
            out += [f"### {name} · {label}","",*details(entry,NAMES),""]
    out += ["## Accounting","",
            "Rebuilt 63 distinct fold and mask combinations and checked all 63 archived policy "
            "digests. Another 27 fits set u to one. Each of 90 fits scores 17 settings at 152 positions "
            "for 232,560 penalized action costs. Scoring uses 270 evaluations across three sets, "
            "4,320 width totals and 41,040 cell prices after aggregating segment costs. Reuse the "
            "initial fit where the three histories coincide and the frozen fit in all rounds. "
            "No extra native steps, observations or candidate forecast generation.","",
            f"The calculation used {doc['cpu_s']:.6f} CPU seconds and {doc['elapsed_s']:.6f} elapsed "
            "seconds, including archive validation, reconstruction, scoring and summary statistics. "
            "Earlier historical forecasts, tests, report rendering and separate public replay are outside this receipt.","",
            "The [receipt](retention.json) stores integer price totals by fold, policy, set and width, "
            "plus the masks and penalty volumes. Run `python3 -m ridge.retention` from `mind` to "
            "check all inputs, fit digests, summaries and this report without private observations.","",
            "[Implementation](../retention.py) · [Tests](../../tests/test_ridge_retention.py)",""]
    return "\n".join(out)


def pin():
    return {name:digest(Path(name)) for name in FILES}


def calculate():
    start,used = time.monotonic(),cpu()
    files = pin()
    summary = json.loads((DEST/"summary.json").read_text())
    check(summary["evidence"]["paths.npz"]==files["ridge/results/paths.npz"],"Primary digest drift")
    with np.load(DEST/"paths.npz",allow_pickle=False) as archive:
        result = analyze(archive["training"],archive["policy"])
    check(files==pin(),"Changed retention inputs")
    return dict(files=files,analysis=result,elapsed_s=time.monotonic()-start,cpu_s=cpu()-used)


def run():
    with lock():
        signal.signal(signal.SIGTERM,interrupt)
        check(not OUT.exists() and not REPORT.exists(),"Completed retention calculation")
        doc = calculate()
        text = render(doc)
        tmp = OUT.with_suffix(".tmp")
        tmp.write_text(json.dumps(doc,indent=2,allow_nan=False)+"\n")
        tmp.replace(OUT)
        report_tmp = REPORT.with_suffix(".tmp")
        report_tmp.write_text(text)
        report_tmp.replace(REPORT)
        return doc


def verify():
    doc = json.loads(OUT.read_text())
    fresh = calculate()
    check(doc["files"]==fresh["files"] and doc["analysis"]==fresh["analysis"] and
          all(0<doc[k]<float("inf") for k in ("cpu_s","elapsed_s")),"Retention receipt drift")
    check(REPORT.read_text()==render(doc),"Retention report drift")
    return doc


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run",action="store_true")
    result = run() if parser.parse_args().run else verify()
    print("Historical retention checks",result["analysis"]["checks"])
