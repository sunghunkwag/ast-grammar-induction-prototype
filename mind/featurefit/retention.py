"""Measure retention for feature maps using only published segment prices."""
import argparse
from fractions import Fraction
import re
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

DEST = Path("featurefit/results")
OUT,REPORT = DEST/"retention.json",DEST/"RETENTION.md"
FILES = ("partial/RETENTION.md","featurefit/SCREEN.md","featurefit/retention.py",
         "tests/test_featurefit_retention.py","innovation/report.py","compare.py",
         "featurefit/diagnostic.py","featurefit/results/diagnostic.json","featurefit/results/diagnostic.npz",
         "featurefit/results/summary.json","featurefit/results/paths.npz")
SCALE = 1<<20
LENGTHS = (16,2,2)
SETS = ("Donor first pair","Excluded first pair","Excluded last pair")
# First and latest coincide with cumulative in round one. Reuse that one fit.
MASKS = (3,15,63,255,12,48,192)
INDEX = [1<<i for i in range(8)]+[m for m in range(1,256) if m.bit_count()%2==0]
# Cumulative, latest, first indices in MASKS. Each fold holds one destination out.
HISTORY = ((0,0,0),(1,4,0),(2,5,0),(3,6,0))
NAMES = ("Cumulative","Latest","First","Saved vs latest","Saved vs first")
CRITICAL = 2.306004135204166  # two-sided Student 95%, eight degrees of freedom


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


def analyze(retention,retention_tags,policy):
    """Use integer tick prices for all decisions. Each segment starts empty."""
    check(retention.shape==(9,7,3,16) and retention.dtype==np.int64,
          "Historical price inventory")
    check(policy.shape==(9,136) and policy.dtype==np.dtype("S64") and
          retention_tags.shape==(9,7) and retention_tags.dtype==np.dtype("S64") and
          all(re.fullmatch(rb"[0-9a-f]{64}",v) for v in retention_tags.flat),
          "Historical digest inventory")
    selected = policy[:,[INDEX.index(m) for m in MASKS]]
    check(np.array_equal(retention_tags,selected),"Historical policy drift")
    for k,n in enumerate(LENGTHS):
        values = retention[:,:,k]
        check(np.all((values[:,:,:n]>0)&(values[:,:,:n]<=1024*7*SCALE)) and
              np.all(values[:,:,n:]==0),"Invalid segment price or padding")
    # The same map on the same fold must give exactly the same prices.
    for maps,prices in zip(retention_tags,retention,strict=True):
        seen = {}
        for tag,price in zip(maps,prices,strict=True):
            check(np.array_equal(seen.setdefault(tag,price),price),"Identical map price drift")
    raw = retention.sum(axis=3)
    costs = np.empty((9,7,3),dtype=object)
    for i,j,k in np.ndindex(costs.shape):
        costs[i,j,k] = Fraction(int(raw[i,j,k]),128*SCALE*LENGTHS[k])
    # Fold × round × set × measure. The last two measures are paired savings.
    rates = np.stack([measures(costs[:,idx,:].transpose(1,0,2)) for idx in HISTORY],axis=1)
    passed = criterion(rates[:,3])
    metrics = [[statistics(rates[:,r,k]) for r in range(4)] for k in range(3)]
    changes = [statistics(rates[:,:3,k,0]-rates[:,1:,k,0]) for k in range(3)]
    return dict(masks=list(MASKS),segments=list(LENGTHS),units=raw.tolist(),
                exact_rates=np.vectorize(str,otypes=[object])(rates).tolist(),
                distinct=len(set(retention_tags.flat)),metrics=metrics,changes=changes,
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
           "preserves the [prior criterion](../../partial/RETENTION.md). "
           "This historical diagnostic cannot qualify a learner, establish "
           "native retention or show generalization to new kinds.","",
           "## Fourth round","",
           "Savings are raw bits per byte of the entire segment. Positive savings favor cumulative "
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
            "Any two folds share seven of their eight donors. The 18 original first-pair segments "
            "each appear in eight donor sets and one excluded set. The other 18 segments are the "
            "last pairs of the excluded homes. Student intervals over the nine folds are descriptive.","",
            "Each segment starts with empty private readouts. The Bayesian mixture of 16 widths "
            "scores all 1,024 bits, including the initial bits and partial tails. Each prediction's "
            "loss is recorded in units of 2⁻²⁰ bits. Divide total loss by 128 bytes per segment. "
            "The [primary screen](RESULTS.md) measures different, later observations.","",
            "## Loss by round","",
            "Each donor adds two 128-byte segments per round. Cumulative averages all maps so far, "
            "Latest retains only the most recent pair per donor and First freezes the initial fit. "
            "At round four the cumulative map uses 64 segments and each control uses 16. All three "
            "maps encounter the same historical stream. Each row averages nine folds.","",
            row("Set","Round",*NAMES),"| --- | --- |"+" ---: |"*5]
    for name,entries in zip(SETS,a["metrics"],strict=True):
        for j,entry in enumerate(entries[:4]):
            out.append(row(name,j+1,*(f"{x:+.7f}" for x in entry["mean"])))
    out += ["","## Changes in cumulative loss","",
            "Positive values indicate lower loss after adding the next pair per donor. All rounds "
            "reuse the same evaluation segments. Omission removes an entire fold from the mean "
            "and leaves fitted maps fixed.",""]
    for name,record in zip(SETS,a["changes"],strict=True):
        out += [f"### {name}","",*details(record,("R1 → R2","R2 → R3","R3 → R4")),""]
    out += ["## All folds and omissions","",
            "The fold name identifies the excluded home. All five columns are in bits per byte.",""]
    for name,entries in zip(SETS,a["metrics"],strict=True):
        for label,entry in zip(("R1","R2","R3","R4"),entries,strict=True):
            out += [f"### {name} · {label}","",*details(entry,NAMES),""]
    out += ["## Accounting","",
            f"All 63 map digests matched the primary archive, including {a['distinct']} distinct "
            "maps. Each fold uses seven fits on 16 donor and four excluded segments. The "
            "[diagnostic calculation](diagnostic.json) covers 1,260 segment evaluations, "
            "1,290,240 mixed predictions and 20,643,840 width predictions. Reusing the initial "
            "fit where histories coincide avoids repeated scoring. This public calculation adds "
            "no training, native steps, observations or forecast generation.","",
            f"The calculation used {doc['cpu_s']:.6f} CPU seconds and {doc['elapsed_s']:.6f} elapsed "
            "seconds, including evidence validation, pricing and summary statistics. "
            "Earlier historical forecasts, tests, report rendering and separate public replay are outside this receipt.","",
            "The [receipt](retention.json) stores integer price totals by fold, mask and set, "
            "plus exact fractional rates by fold, round, set and measure in table order. "
            "The [aggregate archive](diagnostic.npz) contains segment totals. Run `python3 -m featurefit.retention` from `mind` to "
            "check all inputs, fit digests, summaries and this report without private observations.","",
            "[Implementation](../retention.py) · [Tests](../../tests/test_featurefit_retention.py)",""]
    return "\n".join(out)


def pin():
    return {name:digest(Path(name)) for name in FILES}


def calculate():
    start,used = time.monotonic(),cpu()
    files = pin()
    summary = json.loads((DEST/"summary.json").read_text())
    check(summary["evidence"]["paths.npz"]==files["featurefit/results/paths.npz"],"Primary digest drift")
    diagnostic = json.loads((DEST/"diagnostic.json").read_text())
    check(diagnostic["sha256"]==files["featurefit/results/diagnostic.npz"],"Diagnostic digest drift")
    with np.load(DEST/"paths.npz",allow_pickle=False) as primary, \
         np.load(DEST/"diagnostic.npz",allow_pickle=False) as archive:
        result = analyze(archive["retention"],archive["retention_tags"],primary["policy"])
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
