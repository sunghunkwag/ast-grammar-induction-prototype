"""Rebuild the exploratory set-function tables from verified public aggregates."""
import argparse
import json
from pathlib import Path
import signal
import time

import numpy as np

from compare import cpu,digest,lock
from drift.report import WINDOWS,contrast,retention_report,row,windows
from hiring.controls import check
from hiring.run import interrupt
from innovation.report import HOMES,interval
from metastep import retention
from renewal.report import write
from setread import envelope,score,verify
from setread.screen import DEST,ROUND

OUT = DEST/"tables.json"
FILES = ("setread/SCREEN.md","setread/report.py","setread/verify.py","setread/score.py",
         "setread/screen.py","setread/envelope.py","setread/results/paths.npz",
         "setread/results/summary.json","drift/report.py","metastep/retention.py",
         "partial/RETENTION.md","innovation/report.py","renewal/report.py",
         "tests/test_setread_report.py")
LABELS = score.LABELS
CONTROLS = (284,285,287,288,292,293)
COMPARISONS = ("opportunity_pct",*(f"forward_{prefix}{left}_vs_{prefix}{right}_pct"
               for prefix in ("","restricted_")
               for left,right in (("full","base"),("null","base"),("full","null"))))


def method(k):
    return LABELS[k].removesuffix("_set").replace("_"," ").capitalize()


def home_interval(d,key):
    """Nine ratios. The pooled ratio can differ from their unweighted mean."""
    values = np.asarray([r[key] for r in d["homes"]])
    check(values.shape==(9,) and np.isfinite(values).all(),"Missing home contrasts")
    center = values.mean()
    margin = 2.306004135204166*values.std(ddof=1)/3
    return interval(dict(lower=center-margin,upper=center+margin))


def selection(d,full):
    p = d["pooled"]
    gap = full[:,:,291]-full[:,:,:291].min(axis=-1)
    decision = "Cleared" if d["decision"]=="implement" else "Missed"
    out = ["# Can a learned function of private examples transfer?","",
           f"**{decision} the 2% threshold.** Adding Set with free whole-query fallback saved "
           f"**{p['opportunity_pct']:.9f}%** of {p['paid_bits']:,.6f} charged bits. "
           f"Set improved {p['improved']} of 144 visits by {p['gain_bits']:,.6f} bits in total. "
           "The [registration](../SCREEN.md) makes this the sole implementation decision. "
           "Each predictor sees only earlier outcomes. The opportunity calculation chooses in hindsight. "
           "All findings are exploratory and use the same nine homes.","",
           f"Pool cost {p['pool_bits']:,.6f} raw query bits. Choosing the cheapest complete Base path "
           f"per visit cost {p['ref_bits']:,.6f} bits. Adding Set lowered or preserved that cost at "
           f"{p['oracle_bits']:,.6f} bits. The threshold required {p['paid_bits']/7200:.6f} bits saved "
           f"per visit on average. Set minus the best Base path ranged from {gap.min():+.6f} to "
           f"{gap.max():+.6f} bits, averaging {gap.mean():+.6f}.","",
           "## Hindsight and choices made on support","",
           "Base includes columns 0–290. Full adds Set and Null adds Shuffle. Restricted menus "
           "remove columns 0–5. Each forward choice minimizes cost on all 200 support bytes, breaks "
           "ties by first index and starts a fresh state on the query. Positive savings favor the "
           "first menu. The charged percentage pools bits. The descriptive 95% Student intervals "
           "use nine home percentages or eight panel means of paired seed percentages. These can "
           "center on different values. Homes share donors and panels see repeated queries.","",
           "| Comparison | Charged % | Home 95% | Panel 95% | Drop one home | Without weather |",
           "|---|---:|---:|---:|---:|---:|"]
    for key in COMPARISONS:
        lo,hi = d["omit_ranges"][key]
        out.append(row(key.removesuffix("_pct").replace("_"," ").capitalize(),f"{p[key]:+.7f}",
                       home_interval(d,key),interval(d["grouped_95"][key]),
                       f"[{lo:+.7f}, {hi:+.7f}]",f"{d['without_weather'][key]:+.7f}"))
    out += ["",f"Support selected Set in {p['full_set_selected']} visits and Shuffle in "
            f"{p['null_shuffle_set_selected']} in the respective menus. The restricted counts were "
            f"{p['restricted_full_set_selected']} and {p['restricted_null_shuffle_set_selected']}. "
            f"Full changed the selected query forecast relative to Base in {p['full_changed_base']} "
            f"visits. Among {144*299:,} query paths, {d['duplicate_query']:,} repeated an earlier "
            f"forecast digest within the same visit. Including support, the count was "
            f"{d['duplicate_within']:,} of {288*299:,}.","",
            "### Omit one destination from scoring","",
            "Training histories stay fixed. Each value is a percentage of the remaining charge.","",
            "| Omitted | Opportunity | Full vs Base | Full vs Null |","|---|---:|---:|---:|"]
    for home,m in zip(HOMES,d["omissions"],strict=True):
        out.append(row(home,*[f"{m[k]:+.7f}" for k in
                   ("opportunity_pct","forward_full_vs_base_pct","forward_full_vs_null_pct")]))
    return out


def training(a):
    cost = a["historical_loss"]
    out = ["","## Fit on historical data","",
           "There are 72 separate 128-byte segments. Full and Additive each start a new fit on "
           "each segment. The table prices quantized predictions on that same segment. These "
           "in-sample losses measure fit only. A tied prediction counts as a one.","",
           "| Fit | Bits per byte | Correct bits % | Segments cheaper than Initial |",
           "|---|---:|---:|---:|"]
    for j,label in enumerate(("Initial","Full","Additive")):
        price = cost[:,:,j]
        out.append(row(label,f"{price.mean()/128:.7f}",f"{a['historical_correct'][:,:,j].mean()/10.24:.4f}",
                       int((price<cost[:,:,0]).sum())))
    out += ["","The optimizer minimizes ideal mixture loss in nats per bit before wire rounding. "
            "All fits use the final step, even if an earlier step had lower loss.","",
            "| Adam steps | Full | Additive |","|---:|---:|---:|"]
    for i,values in enumerate(a["learning"].mean(axis=(0,1)).T):
        out.append(row(i,*[f"{v:.9f}" for v in values]))
    return out


def adaptation(a):
    q = a["costs"][:,:,1]
    out = ["","## Adaptation on fresh queries","",
           "Each row follows one method throughout the query. The three cumulative costs are raw "
           "bits per byte. Correct bit percentages cover those same prefixes. The first bits count. "
           "The final column counts full-query forecast digests identical to Set over 144 visits.","",
           "| Path | 25 bytes | 100 bytes | 200 bytes | Correct 25 % | Correct 100 % | Correct 200 % | Same as Set |",
           "|---|---:|---:|---:|---:|---:|---:|---:|"]
    for k in [291,*range(284,291),*range(292,299)]:
        rate = q[:,:,k].mean(axis=(0,1))/score.PREFIX
        acc = a["correct"][:,:,1,k-284].mean(axis=(0,1))/[2,8,16]
        out.append(row(method(k),*[f"{x:.7f}" for x in rate],*[f"{x:.4f}" for x in acc],
                       int((a["changed"][:,:,1,k-284]==0).sum())))
    out += ["","### Paired savings over individual controls","",
            "Positive means Set saved raw bits per byte. The first three windows are disjoint. "
            "The full window overlaps them. Each comparison collapses repeated seed pairs before "
            "computing descriptive 95% Student intervals across nine home means or eight historical "
            "panel means. Wins count positive home means. Omission ranges drop one destination "
            "from scoring. Shared observations and multiple comparisons limit interpretation.","",
            "| Control | Bytes | Saving | Home 95% | Panel 95% | Omit one | Wins / 9 |",
            "|---|---|---:|---:|---:|---:|---:|"]
    for label in score.WINDOWS:
        k = LABELS.index(label)
        for name,x in zip(WINDOWS,windows(q[:,:,k]-q[:,:,291]),strict=True):
            out.append(row(method(k),name,*contrast(x)))
    out += ["","### Four cumulative historical fits","",
            "Each round adds two historical segments per donor. The mean weights all three cumulative "
            "rates equally. Changes count revised wire predictions over 14,400 query positions. "
            "The final fit uses eight times the historical exposure of the paired Set fit. "
            "The [joint diagnostic](ORDER.md) checks early and late savings against all six "
            "registered controls for both fits, overall and with each destination omitted.","",
            "| Round | Bytes per donor | 25 bytes | 100 bytes | 200 bytes | Mean | Changes |",
            "|---:|---:|---:|---:|---:|---:|---:|"]
    rates = a["trace"][:,ROUND].mean(axis=0)/score.PREFIX
    for i,x in enumerate(rates):
        changed = "—" if not i else int(a["changes"][:,i-1].sum())
        out.append(row(i+1,(i+1)*256,*[f"{v:.7f}" for v in x],f"{x.mean():.7f}",changed))
    return out


def visits(d,full):
    out = ["","## Individual seeds","",
           "Forward compares Full against Base. The last three columns give full-query savings in "
           "raw bits per byte. Seeds eight apart repeat a foreign training panel. Native states can differ.","",
           "| Seed | Panel | Charged opportunity % | Forward % | Set b/B | vs Local | vs Replay | vs Kernel |",
           "|---|---:|---:|---:|---:|---:|---:|---:|"]
    for s in range(16):
        loss = full[s].mean(axis=0)/200
        out.append(row(s+1,s%8+1,*[f"{d['paired_95'][k]['pairs'][s]:+.7f}" for k in
                   ("opportunity_pct","forward_full_vs_base_pct")],f"{loss[291]:.7f}",
                   *[f"{loss[k]-loss[291]:+.7f}" for k in CONTROLS[:3]]))
    out += ["","### Destinations","",
            "The first two rates give Set and the cheapest complete Base trajectory per visit. "
            "Other columns give paired Set savings in raw bits per byte over the full query.","",
            row("Home","Set","Best Base",*["vs "+method(k) for k in CONTROLS]),
            "|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for w,home in enumerate(HOMES):
        loss = full[:,w].mean(axis=0)/200
        best = full[:,w,:291].min(axis=1).mean()/200
        out.append(row(home,f"{loss[291]:.7f}",f"{best:.7f}",*[f"{loss[k]-loss[291]:+.7f}"
                       for k in CONTROLS]))
    return out


def work(d):
    out = ["","## Computation and restart","",
           f"The [primary receipt](summary.json) records {d['cpu_s']:,.3f} CPU seconds and "
           f"{d['elapsed_s']:,.3f} seconds elapsed, with {len(d['reused'])} reused seed receipts. "
           "It includes historical fitting, inherited forecasts, support, query, retention prices, "
           "restart and scoring. Independent replay, supplementary analyses and earlier donor state "
           "construction are separate. [Table timing](tables.json) covers public audit and analysis.","",
           f"The sandbox used {d['steps_with_wake']:,} neuron steps, including {d['wake']['steps']:,} "
           "for the seed 16 restart after support byte 81. The remaining 952 native forecasts and "
           "synchronized state agreed. The gate charges 5,504 program bits and 51,200 steps at "
           "1/65,536 bit per step per visit. It waives additional model fitting, inference, support, "
           "storage and selection costs. Set and Local match the historical exposure and fitting "
           "budget by design. This screen cannot establish an equal-compute transfer result.","",
           "One transferable vector has 120 signed 16-bit coordinates. A recipient can keep up to "
           "4,864 private examples across 152 width and position pairs, plus context, width evidence "
           "and temporary storage. Replay optimizes from initialization on six disclosed prefixes "
           "per fragment. Online carries moments and takes one step at each boundary. The work "
           "counts below include inherited controls and overlapping operations.","",
           "| Physical work | Count |","|---|---:|"]
    out.extend(row(k.replace("_"," ").capitalize(),f"{v:,}") for k,v in d["physical"].items())
    out += ["","[Order sensitivity](ORDER.md) · [Retention](RETENTION.md) · "
            "[Selection bounds](ENVELOPE.md) · [Registration](../SCREEN.md)",""]
    return out


def report(d,a):
    full = a["costs"][:,:,1,:,2]
    return "\n".join(selection(d,full)+training(a)+adaptation(a)+visits(d,full)+work(d))


def pin():
    return {p:digest(Path(p)) for p in FILES}


def calculate():
    start,used = time.monotonic(),cpu()
    pinned = pin()
    d,a = verify.audit()
    result = retention.analyze(a["retention"],a["retention_tags"],a["policy"])
    pages = {"RESULTS":report(d,a),"RETENTION":retention_report(result),
             "ENVELOPE":"# Selecting among 135 transferred set functions\n\n"+envelope.render(a,a)}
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
