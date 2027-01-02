"""Rebuild the public decision, adaptation and retention tables from frozen aggregates."""
import argparse
import json
from pathlib import Path
import signal
import time

import numpy as np

from compare import cpu,digest,lock
from drift import envelope, score, verify
from drift.screen import DEST
from hiring.controls import check
from hiring.run import interrupt
from innovation.report import HOMES, interval
from metastep import retention
from renewal.report import write

OUT = DEST/"tables.json"
FILES = ("drift/SCREEN.md","drift/report.py","metastep/retention.py","drift/verify.py",
         "drift/score.py","drift/envelope.py","drift/results/paths.npz","drift/results/summary.json",
         "innovation/report.py","tests/test_drift_report.py")
LABELS = score.LABELS
WINDOWS = ("1–25","26–100","101–200","1–200")


def row(*fields):
    return "| "+" | ".join(map(str,fields))+" |"


def method(k):
    name = LABELS[k]
    return name.removesuffix("_drift").replace("_"," ").capitalize()


def contrast(x):
    """First collapse the duplicate seed copies. Keep the two axes of variation separate."""
    check(x.shape==(16,9) and np.array_equal(x[:8],x[8:]),"Panel dependence changed")
    homes,panels = x[:8].mean(axis=0),x[:8].mean(axis=1)
    m = homes.mean()
    def band(v,t):
        r = t*v.std(ddof=1)/np.sqrt(len(v))
        return f"[{m-r:+.7f}, {m+r:+.7f}]"
    omit = (homes.sum()-homes)/8
    return (f"{m:+.7f}",band(homes,2.306004135204166),band(panels,2.3646242515927844),
            f"[{omit.min():+.7f}, {omit.max():+.7f}]",int((homes>0).sum()))


def windows(gap):
    return (*np.moveaxis(np.diff(gap,axis=-1,prepend=0.)/[25,75,100],-1,0),gap[...,2]/200)


def report(d,a):
    p = d["pooled"]
    c = a["costs"]
    q = c[:,:,1]
    full = q[...,2]
    gap = full[:,:,273]-full[:,:,:273].min(axis=-1)
    decision = "Cleared" if d["decision"]=="implement" else "Missed"
    out = ["# Does transferring uncertainty dynamics improve prediction?","",
           f"**{decision} the 2% threshold.** Adding Drift with free complete-query fallback saved "
           f"**{p['opportunity_pct']:.9f}%** of {p['paid_bits']:,.6f} charged bits. "
           f"Drift improved {p['improved']} of 144 visits by {p['gain_bits']:,.6f} bits in total. "
           f"The [registration](../SCREEN.md) fixes this decision. "
           "The opportunity assumes hindsight and waives additional costs. "
           "All component paths issue their probabilities before disclosure.","",
           "![The four acquisition rounds and final-window effects against individual controls](dynamics.png)","",
           f"Pool cost {p['pool_bits']:,.6f} raw query bits. The best complete baseline had "
           f"{p['ref_bits']:,.6f} bits and the expanded menu had {p['oracle_bits']:,.6f}. "
           f"The threshold required {p['paid_bits']/7200:.6f} saved bits per visit on average. "
           f"Drift minus baseline cost ranged from {gap.min():+.6f} to {gap.max():+.6f} bits, "
           f"averaging {gap.mean():+.6f}.","",
           "## Forward selection","",
           "Base chooses among 273 whole paths, Full adds Drift and Null adds its scrambled "
           "covariance control. Choose the cheapest 200-byte support with first-index ties and "
           "start a fresh state on the query. Restricted menus omit columns 0–5. Intervals are "
           "paired descriptive 95% Student intervals. The point estimate pools bits. Seed "
           "intervals count repeated historical panels. Panel intervals use eight panel means.","",
           "| Comparison | Charged % | Seed 95% | Panel 95% | Drop one home | Without weather |",
           "|---|---:|---:|---:|---:|---:|"]
    for key in ("opportunity_pct","forward_full_vs_base_pct","forward_null_vs_base_pct",
                "forward_full_vs_null_pct","forward_restricted_full_vs_restricted_base_pct"):
        lo,hi = d["omit_ranges"][key]
        out.append(row(key.replace("_pct","").replace("_"," ").capitalize(),f"{p[key]:+.7f}",
                       interval(d["paired_95"][key]),interval(d["grouped_95"][key]),
                       f"[{lo:+.7f}, {hi:+.7f}]",f"{d['without_weather'][key]:+.7f}"))
    out += ["",f"Support selected Drift in {p['full_drift_selected']} visits and Scramble in "
            f"{p['null_scramble_drift_selected']} of the respective menus. In restricted menus "
            f"the counts were {p['restricted_full_drift_selected']} and "
            f"{p['restricted_null_scramble_drift_selected']}. Full changed the selected forecast "
            f"path in {p['full_changed_base']} visits versus Base. Among {144*284:,} query paths, "
            f"{d['duplicate_query']:,} repeated an earlier forecast digest within the same visit.","",
            "## Historical training","",
            "The 27 policies start fresh on each 128-byte segment. Center has fixed central parameters. "
            "Grid predicts by mixing all 27 running forecasts. The fitted policy is evaluated on the "
            "same segment used for its parameter search. This comparison measures fit only. A "
            "tie at 50% counts as a prediction of one.","",
            "| Fit | Bits per byte | Correct bits % | Segments cheaper than Center |",
            "|---|---:|---:|---:|"]
    for j,label in enumerate(("Center","Grid","Fitted")):
        price = a["learning"][:,:,j]
        out.append(row(label,f"{price.mean()/128:.7f}",f"{a['historical_correct'][:,:,j].mean()/10.24:.4f}",
                       int((price<a["learning"][:,:,0]).sum())))
    params = a["training"].reshape(72,3)/256
    out += ["","### Dynamics learned on historical segments","",
            "| Log parameter | Minimum | Mean | Maximum | Negative | Zero | Positive |",
            "|---|---:|---:|---:|---:|---:|---:|"]
    for label,v in zip(("Initial variance","Base noise","Surprise response"),params.T,strict=True):
        out.append(row(label,f"{v.min():+.5f}",f"{v.mean():+.5f}",f"{v.max():+.5f}",
                       (v<0).sum(),(v==0).sum(),(v>0).sum()))
    out += ["","## Adaptation on fresh queries","",
            "Each row uses the actual path throughout. The first three columns give cumulative "
            "raw bits per byte. Correct bit percentages use the same cumulative prefixes. "
            "All bits are scored, including the initial uninformative forecasts.","",
            "| Path | 25 bytes | 100 bytes | 200 bytes | Correct 25 % | Correct 100 % | Correct 200 % |",
            "|---|---:|---:|---:|---:|---:|---:|"]
    for k in [273,*range(268,273),*range(274,284)]:
        rate = q[:,:,k].mean(axis=(0,1))/[25,100,200]
        acc = a["correct"][:,:,1,k-268].mean(axis=(0,1))/[2,8,16]
        out.append(row(method(k),*[f"{x:.7f}" for x in rate],*[f"{x:.4f}" for x in acc]))
    out += ["","### Paired savings over individual controls","",
            "Positive means Drift saved bits per byte. The first three windows are disjoint. "
            "The full 200-byte row overlaps them. Intervals use paired differences grouped by "
            "nine destinations and by eight historical panels. The omission range removes one "
            "destination from scoring at a time. Shared histories, multiple comparisons and "
            "repeated queries preclude independent confirmation.","",
            "| Control | Bytes | Saving | Home 95% | Panel 95% | Omit one | Wins / 9 |",
            "|---|---|---:|---:|---:|---:|---:|"]
    for label in score.WINDOWS:
        k = LABELS.index(label)
        for name,x in zip(WINDOWS,windows(q[:,:,k]-q[:,:,273]),strict=True):
            out.append(row(method(k),name,*contrast(x)))
    out += ["","### Individual seeds","",
            "The last three columns give full-query savings in raw bits per byte. Seeds eight apart "
            "have identical foreign training panels. Native state can still differ.","",
            "| Seed | Panel | Charged opportunity % | Forward % | Drift b/B | vs Local | vs Replay | vs Grid |",
            "|---|---:|---:|---:|---:|---:|---:|---:|"]
    for s in range(16):
        loss = full[s].mean(axis=0)/200
        out.append(row(s+1,s%8+1,*[f"{d['paired_95'][k]['pairs'][s]:+.7f}" for k in
                   ("opportunity_pct","forward_full_vs_base_pct")],f"{loss[273]:.7f}",
                   *[f"{loss[k]-loss[273]:+.7f}" for k in (268,269,271)]))
    out += ["","### Destinations","",
            "The first two columns report the standalone query rates. Remaining columns give "
            "paired savings by Drift in raw bits per byte over the full query.","",
            "| Home | Drift | Best per visit | vs Local | vs Replay | vs Grid | vs Constant | vs Error | vs Scramble |",
            "|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for w,home in enumerate(HOMES):
        loss = full[:,w].mean(axis=0)/200
        best = full[:,w,:273].min(axis=1).mean()/200
        out.append(row(home,f"{loss[273]:.7f}",f"{best:.7f}",*[f"{loss[k]-loss[273]:+.7f}"
                       for k in (268,269,271,275,281,274)]))
    out += ["","## Computation and restart","",
            f"The [primary receipt](summary.json) includes all fitting, inherited controls, support, "
            f"query, retention prices, restart and scoring. It records {d['cpu_s']:,.3f} CPU seconds "
            f"and {d['elapsed_s']:,.3f} elapsed seconds. It reused {len(d['reused'])} seed receipts. "
            "Supplementary analyses, independent replay and the original donor training are separate.","",
            f"The sandbox used {d['steps_with_wake']:,} neuron steps. Of these, {d['wake']['steps']:,} "
            "verified restart for seed 16 after support byte 81. All 952 subsequent predictions and "
            "the synchronized state agreed. The registered gate charges 5,504 program bits and 51,200 "
            "steps at 1/65,536 bit per step per visit. The multipath worker declares 14,752 program bits. "
            "Extra fitting, support, inference, storage and selection are free for the opportunity "
            "decision. The native schedules match. Local and Drift have identical historical data "
            "volume and grid work. Grid, Online and Replay incur different inference and fitting costs.","",
            "One policy transmits six bytes. A deployed filter uses 6,536 binary64 state entries "
            "(52,288 bytes) plus input context, mixture evidence, parameters and temporary storage. "
            "The scratch grid uses 27 banks. Replay reuses their prefix losses but rebuilds its "
            "own private state. Online initializes once, then only the noise parameters change. "
            "Counts include the inherited paths. Some rows overlap.","",
            "| Physical work | Count |","|---|---:|"]
    out.extend(row(k.replace("_"," ").capitalize(),f"{v:,}") for k,v in d["physical"].items())
    out += ["","[Order sensitivity](ORDER.md) · [Retention](RETENTION.md) · "
            "[Selection bounds](ENVELOPE.md) · [Single-update probes](IMPULSE.md) · "
            "[Reproduction](../REPRODUCE.md)",""]
    return "\n".join(out)


def retention_report(a):
    lines = ["# Can accumulating historical fits protect earlier performance?","",
             "The [registered criterion](../../partial/RETENTION.md) was **"+
             ("met" if a["passed"] else "missed")+"**. The donor test reuses early training data. "
             "The other two tests use the beginning and end of the historical period of a domain "
             "excluded from fitting. The eight donors provide 16 early segments per fold. "
             "Each excluded group has two. Only original 128-byte segments enter these comparisons. "
             "All 1,024 bits are priced, including initial bits and incomplete words.","",
             "## Retention after four rounds","",
             "The first two rows require savings over the latest pair. The third requires "
             "performance at least as good as freezing the first pair. All three requirements must "
             "hold overall and with each fold left out. Positive values favor accumulation. Student "
             "intervals are descriptive because pairs of folds share seven donors.","",
             "| Set | Against | Bits saved per byte | Fold 95% | Omit one | Passed |",
             "|---|---|---:|---:|---:|---|"]
    for k,passed in enumerate(a["checks"]):
        entry = a["metrics"][k][-1]
        j = 3 if k<2 else 4
        omit = [r[j] for r in entry["omit"]]
        lines.append(row(retention.SETS[k],retention.NAMES[j-2],f"{entry['mean'][j]:+.7f}",
                         f"[{entry['lo'][j]:+.7f}, {entry['hi'][j]:+.7f}]",
                         f"[{min(omit):+.7f}, {max(omit):+.7f}]","yes" if passed else "no"))
    lines += ["","## Rate by round","",
              "Each new pair contributes two 128-byte segments per donor. The cumulative policy "
              "averages every available fit. Latest keeps only the most recent pair and First "
              "always keeps the initial pair. Lower raw bits per byte indicate lower loss.","",
              row("Set","Round",*retention.NAMES),"|---|---:|---:|---:|---:|---:|---:|"]
    for name,entries in zip(retention.SETS,a["metrics"],strict=True):
        for i,r in enumerate(entries):
            lines.append(row(name,i+1,*[f"{v:.7f}" for v in r["mean"]]))
    lines += ["","## Fold details","",
              "Each fold uses a private state reset for every segment. The table archive includes "
              "all fold rates as exact fractions of the sum of per-bit charges in units of 2⁻²⁰ bits. "
              "Each fold needs seven policies across 20 segments. This gives 1,260 segment evaluations "
              "and 20,643,840 width forecasts per engine. The primary calculation includes that work. "
              "The [table receipt](tables.json) records the subsequent analysis.",""]
    for name,entries in zip(retention.SETS,a["metrics"],strict=True):
        for i,r in enumerate(entries):
            lines += [f"### {name} · R{i+1}","",*retention.details(r,retention.NAMES),""]
    return "\n".join(lines)


def pin():
    return {p:digest(Path(p)) for p in FILES}


def calculate():
    start,used = time.monotonic(),cpu()
    pinned = pin()
    d,a = verify.audit()
    result = retention.analyze(a["retention"],a["retention_tags"],a["policy"])
    pages = {"RESULTS":report(d,a),"RETENTION":retention_report(result),
             "ENVELOPE":"# Selecting among the 135 transferred filters\n\n"+envelope.render(a,a)}
    check(pin()==pinned,"Files changed during review")
    return dict(files=pinned,retention=result,elapsed_s=time.monotonic()-start,cpu_s=cpu()-used),pages


def publish(run):
    if run:
        with lock():
            signal.signal(signal.SIGTERM,interrupt)
            check(not OUT.exists(),"Completed tables")
            doc,pages = calculate()
            tmp = OUT.with_suffix(".tmp")
            tmp.write_text(json.dumps(doc,indent=2,allow_nan=False)+"\n")
            tmp.replace(OUT)
    else:
        doc,pages = calculate()
        prior = json.loads(OUT.read_text())
        check(all(doc[k]==prior[k] for k in ("files","retention")) and
              all(0<prior[k]<float("inf") for k in ("cpu_s","elapsed_s")),"Changed tables")
    for name,text in pages.items():
        write(DEST/(name+".md"),text)
    print("Retention",doc["retention"]["checks"])


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run",action="store_true")
    publish(parser.parse_args().run)
