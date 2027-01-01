"""Recompute the two generations' paired development estimates without a learner."""
import csv
from pathlib import Path
from statistics import fmean, stdev
import json
import math

from checkpoint import load
from compare import LATEST, JOBS, MANIFEST, MODES, WIDTH

SEEDS=tuple(range(1,17))
GROUPS={"first_six":range(6), "donors":range(9), "newcomers":range(9,15)}
DEST=Path("results")


def interval(values):
    if len(values)!=16 or not all(map(math.isfinite, values)):
        raise ValueError("Expected 16 finite paired means")
    center=fmean(values)
    error=2.13145*stdev(values)/4
    return dict(mean=center,lower=center-error,upper=center+error,
                wins=sum(v>0 for v in values),pairs=values)


def render(sample):
    return f'{sample["mean"]:+.5f} [{sample["lower"]:+.5f}, {sample["upper"]:+.5f}]'


def flatten(jobs):
    expected=[(seed,MODES[mode],generation) for seed,mode,generation in JOBS]
    if [(j["seed"],j["mode"],j["generation"]) for j in jobs]!=expected:
        raise ValueError("Incomplete or out-of-order experiment")
    output=[]
    for j in jobs:
        if [r["world"] for r in j["rows"]]!=list(range(15)):
            raise ValueError("Missing or duplicate stream")
        for row in j["rows"]:
            n=256 if row["world"]<9 else 200
            steps=16*WIDTH*n
            bill=row["raw_bits"]+128*WIDTH+steps/65536
            if (row["bytes"]!=n or row["steps"]!=steps or row["program_bits"]!=128*WIDTH
                    or row["charged_bits"]!=bill or not 0<=row["raw_bits"]<=128*n):
                raise ValueError("Mismatched budget or invalid loss")
            if n==200 and not 0<=row["prefix25"]<=row["prefix100"]<=row["raw_bits"]:
                raise ValueError("Bad learning curve")
            output.append(dict(seed=j["seed"],generation=j["generation"],mode=j["mode"],**row))
    return output


def summarize(rows):
    index={(r["generation"],r["seed"],r["mode"],r["world"]):r for r in rows}
    def mean(g,s,m,worlds,n=None,charged=False):
        def price(w):
            r=index[g,s,m,w]
            count=n or r["bytes"]
            raw=r["raw_bits"] if count==r["bytes"] else r["prefix"+str(count)]
            return (raw+(128*WIDTH+count*16*WIDTH/65536 if charged else 0))/count
        return fmean(price(w) for w in worlds)
    result={}
    for name,worlds in GROUPS.items():
        data={}
        for g in (1,2):
            metrics={m:dict(raw=fmean(mean(g,s,m,worlds) for s in SEEDS),
                          charged=fmean(mean(g,s,m,worlds,charged=True) for s in SEEDS))
                     for m in MODES}
            for m in MODES[1:]:
                metrics[m+"_minus_shared"]=interval([mean(g,s,m,worlds,charged=True)
                                -mean(g,s,"shared",worlds,charged=True) for s in SEEDS])
            if name=="newcomers":
                metrics["curve"]={m:{str(n):[fmean(mean(g,s,m,worlds,n,c) for s in SEEDS)
                                            for c in (False,True)] for n in (25,100,200)} for m in MODES}
                metrics["individual"]={str(w):interval([mean(g,s,"independent",[w])
                    -mean(g,s,"shared",[w]) for s in SEEDS]) for w in worlds}
            data[str(g)]=metrics
        data["generation_gain"]=interval([mean(1,s,"shared",worlds)-mean(2,s,"shared",worlds)
                                          for s in SEEDS])
        result[name]=data
    return result


def report(d, names, jobs):
    a=d["newcomers"]
    lines=["# Development results", "",
           "No sealed kind was tested. No formal gate or leap can be claimed from this study.","",
           "## Limitations and failed checks first","",
           "These are newly defined byte trials. The historical implementation and data were unavailable. "
           "The comparison can test a direction of effect, but cannot verify the historical numbers. "
           "The second pass revisits private donor memory and uses new donor bytes. "
           "The two passes are consecutive windows of a lifetime, not independent replications.",""]
    for g in ("1","2"):
        test=a[g]["independent_minus_shared"]
        if test["lower"]<=0:
            lines.append(f"Generation {g} did not establish a positive newcomer advantage over independent training.")
        else:
            lines.append(f"Generation {g} cleared the descriptive interval check on these development streams.")
    if a["generation_gain"]["lower"]<=0:
        lines.append("The later donor state did not demonstrate improved newcomer performance.")
    lines+=["","## Cumulative bits per byte","",
            "Lower is better. Each entry gives raw loss followed by charged loss. "
            "Positive savings favor sharing. Intervals are paired 95% Student intervals over 16 seed means "
            "conditional on the same six development newcomer streams.","",
            "| Window | Generation | Shared | Independent | Lottery | Independent minus shared |",
            "| --- | ---: | ---: | ---: | ---: | ---: |"]
    for group in GROUPS:
        for g in ("1","2"):
            m=d[group][g]
            scores=" | ".join(f'{m[k]["raw"]:.4f} / {m[k]["charged"]:.4f}' for k in MODES)
            lines.append(f'| {group} | {g} | {scores} | {render(m["independent_minus_shared"])} |')
    lines+=["","The first six are a subset of the nine donors. Their numbers are descriptive.",
            "",f'Donor savings from the later state were {render(d["donors"]["generation_gain"])}. '
            f'Newcomer savings were {render(a["generation_gain"])}. '
            f'The latter were positive for {a["generation_gain"]["wins"]} of 16 seeds.',
            "", "## Newcomer learning curves", "",
            "| Generation | Bytes | Shared | Independent | Lottery |", "| --- | ---: | ---: | ---: | ---: |"]
    for g in ("1","2"):
        for n in ("25","100","200"):
            scores=" | ".join("%.4f / %.4f"%tuple(a[g]["curve"][m][n]) for m in MODES)
            lines.append(f"| {g} | {n} | {scores} |")
    lines+=["","The program tariff is paid at birth in each stream. A 25-byte prefix carries 40.96 program "
            "bits per byte, compared with 5.12 at 200 bytes. Equal-length comparisons cancel this common cost.",
            "", "## Savings against independent training by kind", "",
            "| Development kind | Generation 1 | Generation 2 |", "| --- | ---: | ---: |"]
    for i in range(9,15):
        lines.append(f'| {names[i]} | {render(a["1"]["individual"][str(i)])} | {render(a["2"]["individual"][str(i)])} |')
    lines+=["",f'Lottery minus shared on newcomers was {render(a["1"]["lottery_minus_shared"])} '
            f'in generation 1 and {render(a["2"]["lottery_minus_shared"])} in generation 2.',
            "", "## Work counted", ""]
    for m in MODES:
        subset=[j for j in jobs if j["mode"]==m]
        for name, ids in (("training",range(9)),("newcomer evaluation",range(9,15))):
            subset_rows=[r for j in subset for r in j["rows"] if r["world"] in ids]
            lines.append(f'- {m}, {name} used {sum(r["bytes"] for r in subset_rows):,} bytes and '
                         f'{sum(r["steps"] for r in subset_rows):,} neuron steps including speculative learning.')
        lines.append(f'- {m} used {sum(j["cpu_seconds"] for j in subset):.2f} CPU seconds and '
                     f'{sum(j["wall_seconds"] for j in subset):.2f} elapsed seconds in the serial comparison.')
    lines+=["","Timings include replaying a frozen state into separate test processes and external scoring. "
            "They exclude data download, checkpoint publication, diagnostic runs and the prior independent AST study. "
            "Each job class gets the same neuron-step budget. The independent arm cannot redirect the donor "
            "budget into target-only practice. Timing is reported separately from logical computation.","",
            "The [per-stream table](paired.csv) contains cumulative losses and charges. "
            "[The summary](summary.json) retains all seed contrasts and file digests."]
    return "\n".join(lines)+"\n"


def main():
    state,meta=load(LATEST)
    jobs=meta["jobs"]
    rows=flatten(jobs)
    names={int(r["id"]):r["kind"] for r in csv.DictReader(MANIFEST.read_text().splitlines(),delimiter="\t")}
    d=summarize(rows)
    d.update(files=meta["files"], state_bytes=len(state),
             jobs=[{k:v for k,v in j.items() if k!="rows"} for j in jobs])
    with (DEST/"paired.csv").open("w",newline="") as output:
        writer=csv.DictWriter(output,fieldnames=list(rows[-1]),lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    (DEST/"summary.json").write_text(json.dumps(d,indent=2,allow_nan=False)+"\n")
    (DEST/"RESULTS.md").write_text(report(d,names,jobs))


if __name__=="__main__":
    main()
