"""Regenerate public tables for the exploratory replay from aggregate evidence."""
import argparse
from collections import Counter
import json
from pathlib import Path
import signal
import time

import numpy as np

from compare import cpu, digest, lock
from drift.report import WINDOWS, contrast, retention_report, row, windows
from pulse import capacity, score
from pulse.screen import DEST, ROUND
from hiring.controls import check
from hiring.run import interrupt
from metastep import retention
from renewal.report import write


HOMES = capacity.HOMES
OUT = DEST/"tables.json"
FILES = ("pulse/SCREEN.md","pulse/report.py","pulse/screen.py","pulse/score.py","pulse/verify.py",
         "pulse/capacity.py","pulse/results/paths.npz","pulse/results/summary.json",
         "lift/results/summary.json","lift/results/paths.npz","lift/score.py",
         "parse/results/summary.json","parse/results/paths.npz","parse/score.py",
         "factor/results/summary.json","factor/results/paths.npz","factor/score.py",
         "horizon/results/summary.json","horizon/results/paths.npz","horizon/score.py",
         "align/results/summary.json","align/results/paths.npz","align/score.py",
         "edits/results/summary.json","edits/results/paths.npz","edits/score.py","judge/pulse.py",
         "setread/results/paths.npz","setread/results/summary.json","setread/score.py",
         "drift/report.py","metastep/retention.py","partial/RETENTION.md","renewal/report.py",
         "tests/test_pulse_report.py")
PAIR = ((1,0),(1,2),(2,0),(4,3),(4,5),(5,3))
COMPARISONS = ("Pulse opportunity",*(f"{score.GROUPS[i]} vs {score.GROUPS[j]}" for i,j in PAIR))
CONTROLS = (377,378,382,383,327,385,386,387)


def method(k):
    label = score.LABELS[k]
    if k==291:
        return "Set"
    if k<299:
        return "Set "+label.removesuffix("_set").replace("_"," ").capitalize()
    if k==306:
        return "Edit"
    if k<312:
        return "Edit "+label.removesuffix("_edit").replace("_"," ").capitalize()
    if k==319:
        return "Align"
    if k<325:
        return "Align "+label.removesuffix("_align").replace("_"," ").capitalize()
    if k==332:
        return "Horizon"
    if k<338:
        return "Horizon "+label.removesuffix("_horizon").replace("_"," ").capitalize()
    if k==345:
        return "Factor"
    if k<351:
        return "Factor "+label.removesuffix("_factor").replace("_"," ").capitalize()
    if k==358:
        return "Parse"
    if k<364:
        return "Parse "+label.removesuffix("_parse").replace("_"," ").capitalize()
    if k==371:
        return "Lift"
    if k<377:
        return "Lift "+label.removesuffix("_lift").replace("_"," ").capitalize()
    return label.removesuffix("_pulse").replace("_"," ").capitalize()


def summary(d,a):
    """Support choices are fixed before querying. Charge ratios pool actual costs."""
    c = a["costs"]
    q = c[:,:,1]
    choice = np.asarray(d["selections"])
    check(choice.shape==(16,9,6) and choice.dtype.kind in "iu" and
          np.array_equal(choice,score.menus(c)),"Changed menu selection")
    s,h = np.indices((16,9))
    selected = q[s[:,:,None],h[:,:,None],choice]
    tags = a["hashes"][s[:,:,None],h[:,:,None],1,choice]
    full = q[...,2]
    paid = full[:,:,0]+score.CHARGE
    advantage = np.maximum(0.,full[:,:,:384].min(axis=2)-full[:,:,384])
    delta = np.stack([advantage,*[selected[:,:,j,2]-selected[:,:,i,2] for i,j in PAIR]],axis=-1)
    gains = delta.sum(axis=(0,1))
    pools = 100*gains/paid.sum()
    check(abs(pools[0]-d["pooled"]["opportunity_pct"])<1e-10,"Opportunity mismatch")
    per_seed = 100*delta.sum(axis=1)/paid.sum(axis=1)[:,None]
    homes = 100*delta.sum(axis=0)/paid.sum(axis=0)[:,None]
    panels = (per_seed[:8]+per_seed[8:])/2
    omit = 100*(gains-delta.sum(axis=0))/(paid.sum()-paid.sum(axis=0))[:,None]
    return dict(pooled=pools.tolist(),seed=per_seed.tolist(),home=homes.tolist(),
                panel=panels.tolist(),omit=omit.tolist(),labels=list(COMPARISONS),
                rates=(selected.mean(axis=(0,1))/score.PREFIX).tolist(),
                changed=[int((tags[:,:,i]!=tags[:,:,j]).sum()) for i,j in PAIR])


def band(x,critical):
    m = x.mean()
    radius = critical*x.std(ddof=1)/np.sqrt(len(x))
    return f"[{m-radius:+.7f}, {m+radius:+.7f}]"


def selection(d,a,s):
    p = d["pooled"]
    cap = d["history"]["capacity"]
    proceed = p["causal_threshold"] and not cap["below"]
    verdict = ("Both tests reached 2%. A separate preregistration on a fresh pair is required."
               if proceed else "Omit this family. The two required thresholds did not both clear 2%.")
    full = a["costs"][:,:,1,:,2]
    gap = full[:,:,384]-full[:,:,:384].min(axis=2)
    out = ["# Can a learned movement state help predict changes in another domain?","",f"**{verdict}** "
           "This exploratory [registered study](../SCREEN.md) reuses the spent [Lift pair]"
           "(../../lift/SCREEN.md) from nine familiar homes. No native learner or independent "
           "exam can qualify on these observations.","",
           f"The [complete-policy ceiling](CAPACITY.md) was {cap['bounds'][0][0]:.9f}% against the "
           "377 inherited paths. The causal Pulse policy added "
           f"**{p['opportunity_pct']:.9f}%** with free whole-query fallback against those paths "
           f"plus seven new references. It saved {p['gain_bits']:,.6f} bits and improved "
           f"{p['improved']} of 144 visits. Both tests require at least 2% before display rounding. "
           "Both choices of fallback use hindsight.","",
           f"The denominator was {p['paid_bits']:,.6f} bits including {p['pool_bits']:,.6f} "
           f"raw column-zero bits. The best complete Base path per visit cost {p['ref_bits']:,.6f} "
           f"bits in total. The threshold required {p['paid_bits']/7200:.6f} bits saved per visit "
           f"on average. Pulse minus best Base ranged from {gap.min():+.6f} to {gap.max():+.6f} "
           f"bits, averaging {gap.mean():+.6f}.","",
           "## Selecting on earlier support","",
           "Base includes columns 0–383. The Full menu adds Pulse and Null adds Shuffled. Restricted menus "
           "omit 0–5. Each selection minimizes loss on the 200 support bytes, breaking ties by "
           "first index. The chosen predictor starts empty on the query. Rates are raw bits per "
           "byte. The final column lists support winners and visit counts.","",
           "| Menu | 25 bytes | 100 bytes | 200 bytes | Choices |","|---|---:|---:|---:|---|"]
    choices = np.asarray(d["selections"])
    for i,label in enumerate(score.GROUPS):
        freq = Counter(choices[:,:,i].ravel())
        names = ", ".join(f"`{d['labels'][k]}` ({v})" for k,v in sorted(freq.items()))
        out.append(row(label,*[f"{x:.7f}" for x in s["rates"][i]],names))
    out += ["","### Charged savings","",
            "The first row grants free fallback. Subsequent rows compare support choices. Positive "
            "values favor the first menu. Changes count visits with different selected query forecast "
            "digests. Pooled percentages use summed charges. Descriptive 95% Student intervals "
            "use nine home percentages or eight means of paired seed percentages, so the centers "
            "can differ. Homes share donors and each panel sees the same queries.","",
            "| Comparison | Pooled % | Home 95% | Panel 95% | Drop one home | Changes |",
            "|---|---:|---:|---:|---:|---:|"]
    for i,label in enumerate(COMPARISONS):
        omit = np.asarray(s["omit"])[:,i]
        out.append(row(label,f"{s['pooled'][i]:+.7f}",band(np.asarray(s["home"])[:,i],2.306004135204166),
                       band(np.asarray(s["panel"])[:,i],2.3646242515927844),
                       f"[{omit.min():+.7f}, {omit.max():+.7f}]","—" if not i else s["changed"][i-1]))
    out += ["","### Destination omissions","",
            "Each row drops one destination from scoring with training held fixed. All entries are "
            "percentages of the remaining charge. Weather alone uses the verified later period.","",
            row("Dropped",*COMPARISONS),"|---|"+"---:|"*len(COMPARISONS)]
    for name,values in zip(HOMES,s["omit"],strict=True):
        out.append(row(name,*[f"{x:+.7f}" for x in values]))
    return out


def adaptation(a,old_correct):
    q = a["costs"][:,:,1]
    accuracy = np.concatenate((old_correct[:,:,1],a["correct"][:,:,1]),axis=2)
    check(accuracy.shape==(16,9,106,3) and np.array_equal(accuracy[:8],accuracy[8:]),
          "Different accuracy panels")
    tags = a["hashes"][:,:,1]
    out = ["","## Adaptation on the spent queries","",
           "The three cumulative costs are raw bits per byte. Accuracy uses the corresponding "
           "prefixes including the opening bits. A tie predicts one. The last column counts "
           "visits with complete forecast digests identical to Pulse. Shuffled changes the order of "
           "historical movements when estimating transitions. Independent filters a separate state "
           "for each coordinate. Reset ignores the previous state. Pooled combines both states "
           "and Shared combines all coordinates when fitting emission tables. The three private "
           "comparisons Scratch, Tied and Level learn from coordinate changes, pooled changes "
           "or raw values. Fixed uses preassigned movement probabilities. "
           "Earlier prices and accuracies come from [Lift](../../lift/results/RESULTS.md), "
           "[Parse](../../parse/results/RESULTS.md), "
           "[Factor](../../factor/results/RESULTS.md), "
           "[Horizon](../../horizon/results/RESULTS.md), [Align](../../align/results/RESULTS.md), "
           "[Edit](../../edits/results/RESULTS.md) and [Set](../../setread/results/RESULTS.md).","",
           "| Path | 25 bytes | 100 bytes | 200 bytes | Correct 25 % | Correct 100 % | Correct 200 % | Same as Pulse |",
           "|---|---:|---:|---:|---:|---:|---:|---:|"]
    indices = (*range(377,384),*range(385,390),*range(364,377),*range(351,364),*range(338,351),*range(325,338),*range(312,325),*range(299,312),*range(284,299))
    for k in (384,*indices):
        rate = q[:,:,k].mean(axis=(0,1))/score.PREFIX
        acc = accuracy[:,:,k-284].mean(axis=(0,1))/[2,8,16]
        out.append(row(method(k),*[f"{v:.7f}" for v in rate],*[f"{v:.4f}" for v in acc],
                       int((tags[:,:,k]==tags[:,:,384]).sum())))
    out += ["","### Paired savings over each control","",
            "Positive values mean Pulse saved raw bits per byte. The first three windows are "
            "disjoint. The full window overlaps them. Each comparison collapses repeated "
            "panels before computing descriptive 95% Student intervals across nine home means "
            "and eight historical panel means. Wins count homes with a positive mean. Shared "
            "data and repeated comparisons limit inference.","",
            "| Control | Bytes | Saving | Home 95% | Panel 95% | Omit one | Wins / 9 |",
            "|---|---|---:|---:|---:|---:|---:|"]
    for k in indices:
        for label,x in zip(WINDOWS,windows(q[:,:,k]-q[:,:,384]),strict=True):
            out.append(row(method(k),label,*contrast(x)))
    out += ["","### Accumulating historical evidence","",
            "Each round adds two 128-byte segments per donor. Each fit pools movement and "
            "transition counts over complete blocks at each width. Mean weights the three "
            "cumulative rates equally. Changes "
            "count revised forecast codes across 14,400 query positions. The final fit uses eight times "
            "the historical exposure of the paired Pulse fit. [Order analysis](ORDER.md) checks "
            "all 2,520 schedules and the registered early and late comparisons.","",
            "| Round | Bytes per donor | 25 bytes | 100 bytes | 200 bytes | Mean | Changes |",
            "|---:|---:|---:|---:|---:|---:|---:|"]
    for i,rates in enumerate(a["trace"][:,ROUND].mean(axis=0)/score.PREFIX):
        changed = "—" if i==0 else int(a["changes"][:,i-1].sum())
        out.append(row(i+1,(i+1)*256,*[f"{v:.7f}" for v in rates],f"{rates.mean():.7f}",changed))
    return out


def visits(a,s):
    full = a["costs"][:,:,1,:,2]
    out = ["","## Individual seeds","",
           "Forward gives charged savings of Full over Base. The last columns give raw "
           "200-byte rates and paired savings. Seeds eight apart repeat a historical panel.","",
           row("Seed","Panel","Opportunity %","Forward %","Pulse b/B",*["vs "+method(k) for k in CONTROLS]),
           "|---|"+"---:|"*(4+len(CONTROLS))]
    for i in range(16):
        loss = full[i].mean(axis=0)/200
        out.append(row(i+1,i%8+1,*[f"{v:+.7f}" for v in s["seed"][i][:2]],f"{loss[384]:.7f}",
                       *[f"{loss[k]-loss[384]:+.7f}" for k in CONTROLS]))
    out += ["","### Individual destinations","",
            "Best Base grants the cheapest complete trajectory per visit. Each other comparison "
            "shows Pulse savings in bits per byte.","",
            row("Home","Pulse","Best Base",*["vs "+method(k) for k in CONTROLS]),
            "|---|"+"---:|"*(2+len(CONTROLS))]
    for w,name in enumerate(HOMES):
        loss = full[:,w].mean(axis=0)/200
        best = full[:,w,:384].min(axis=1).mean()/200
        out.append(row(name,f"{loss[384]:.7f}",f"{best:.7f}",
                       *[f"{loss[k]-loss[384]:+.7f}" for k in CONTROLS]))
    return out


def aliases(d,a):
    keys = ("policy","rules","tags")
    check(all(a[k].shape==(9,136) and a[k].dtype==np.dtype("S64") for k in keys),
          "Invalid fit, width path or forecast digests")
    out = ["","## Distinct computations","",
           f"Among {144*390:,} query paths, {d['duplicate_query']:,} repeated a forecast digest "
           f"within the same visit. Including support the count was {d['duplicate_both']:,} "
           f"of {288*390:,}. Each row counts distinct digests across the 135 foreign fits "
           "for one destination. Compare the fitted parameters, their individual width "
           "forecasts and the final mixed path. Different parameters can give identical width "
           "forecasts. Different width paths can give the same mixed codes.","",
           "| Home | Fits | Width paths | Mixed forecasts |","|---|---:|---:|---:|"]
    for w,name in enumerate(HOMES):
        out.append(row(name,*[len(set(a[k][w,:135])) for k in keys]))
    return out


def work(d,old):
    sets,edits,align,horizon,factor,parse,lift = old
    out = ["","## Computation and restart","",
           f"The [primary receipt](summary.json) records {d['cpu_s']:,.3f} CPU seconds and "
           f"{d['elapsed_s']:,.3f} elapsed seconds, with {len(d['reused'])} reused seed receipts. "
           "This covers fitting, filtering, prefix marginalization, support, query, retention, "
           "the four fitted-policy envelopes, "
           "native replay and scoring. The 370 inherited non-native paths reuse prices from "
           f"[Set](../../setread/results/summary.json) ({sets['cpu_s']:,.3f} CPU seconds over "
           f"{sets['elapsed_s']:,.3f} seconds), [Edit](../../edits/results/summary.json) "
           f"({edits['cpu_s']:,.3f} CPU seconds over {edits['elapsed_s']:,.3f} seconds), "
           f"[Align](../../align/results/summary.json) ({align['cpu_s']:,.3f} CPU seconds over "
           f"{align['elapsed_s']:,.3f} seconds), [Horizon](../../horizon/results/summary.json) "
           f"({horizon['cpu_s']:,.3f} CPU seconds over {horizon['elapsed_s']:,.3f} seconds), "
           f"[Factor](../../factor/results/summary.json) ({factor['cpu_s']:,.3f} CPU seconds "
           f"over {factor['elapsed_s']:,.3f} seconds), [Parse](../../parse/results/summary.json) "
           f"({parse['cpu_s']:,.3f} CPU seconds over {parse['elapsed_s']:,.3f} seconds) "
           f"and [Lift](../../lift/results/summary.json) ({lift['cpu_s']:,.3f} CPU seconds over "
           f"{lift['elapsed_s']:,.3f} seconds). "
           "Those earlier screen costs are separate. The seven native and neutral paths were "
           "rechecked. Independent private verification, state bounds, "
           "first-appearance analysis, order checks, development, "
           "original donor construction and [table analysis](tables.json) are separate.","",
           f"The sandbox used {d['steps_with_wake']:,} neuron steps including {d['wake']['steps']:,} "
           "for the seed 16 restart after support byte 81. All 952 remaining native forecasts and "
           "the synchronized state agreed. The charge includes 5,504 program bits plus 51,200 steps "
           "at 1/65,536 bit per step per visit. The screen waives additional fitting, scoring, "
           "storage and search. Paired Pulse and Local each pool eight historical segments. Replay fits "
           "after each completed private block. Blend mixes Replay, Fixed, Scratch, "
           "Tied and Level. Only normalized donor parameters cross to a new recipient. "
           "This comparison cannot establish equal-compute native transfer.","",
           "Work categories overlap. The five private forecasts also contribute to Blend. "
           "The timing includes the work shared across these evaluations.","",
           "| Work | Count |","|---|---:|"]
    out.extend(row(k.replace("_"," ").capitalize(),f"{v:,}") for k,v in d["physical"].items())
    out += ["","[Order sensitivity](ORDER.md) · [Retention](RETENTION.md) · "
            "[Complete-policy ceiling](CAPACITY.md) · [Registration](../SCREEN.md) · [Figure](transfer.png)",""]
    return out


def report(d,a,s,old,correct):
    return "\n".join(selection(d,a,s)+adaptation(a,correct)+visits(a,s)+aliases(d,a)+work(d,old))


def pin():
    return {p:digest(Path(p)) for p in FILES}


def calculate():
    from pulse import verify
    start,used = time.monotonic(),cpu()
    pins = pin()
    d,a = verify.audit()
    old,accuracies = [],[]
    for group in ("setread","edits","align","horizon","factor","parse","lift"):
        base = Path(group)/"results"
        info = json.loads((base/"summary.json").read_text())
        check(info["evidence"]["paths.npz"]==pins[str(base/"paths.npz")],"Inherited prices changed")
        old.append(info)
        with np.load(base/"paths.npz",allow_pickle=False) as f:
            accuracies.append(f["correct"])
    correct = np.concatenate(accuracies,axis=3)
    check(tuple(d["labels"])==score.LABELS,"Changed label order")
    result = retention.analyze(a["retention"],a["retention_tags"],a["policy"])
    s = summary(d,a)
    inherited = a["costs"][:,:,1,:377,2]
    check(capacity.analyze(a["bounds"],inherited)==d["history"]["capacity"],"Changed capacity")
    text = retention_report(result).replace("averages every available fit",
                "normalizes pooled movement and transition counts at each width").replace(
                "initial bits and incomplete words","the opening bits and any incomplete final block").replace(
                "20,643,840 width forecasts",f"{1260*1024*3:,} width forecasts before mixing")
    pages = {"RESULTS":report(d,a,s,old,correct),
             "RETENTION":text.replace("\n\n","\n\nExploratory analysis on previously used historical segments. ",1),
             "CAPACITY":capacity.render(a["bounds"],inherited)}
    check(pin()==pins,"Changed table inputs")
    return dict(files=pins,retention=result,selection=s,elapsed_s=time.monotonic()-start,
                cpu_s=cpu()-used),pages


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
        check(all(doc[k]==prior[k] for k in ("files","retention","selection")) and
              all(0<prior[k]<float("inf") for k in ("cpu_s","elapsed_s")),"Changed tables")
    for name,text in pages.items():
        write(DEST/(name+".md"),text)
    print("Retention",doc["retention"]["checks"])


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run",action="store_true")
    publish(parser.parse_args().run)
