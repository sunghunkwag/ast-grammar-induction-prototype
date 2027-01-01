"""Rebuild public tables from aggregate receipts without opening the streams."""
import numpy as np

from cursor.score import GROUPS, MENUS, PAIRS, PREFIX
from cursor.screen import DEST
from cursor.verify import verify
from hiring.controls import check
from innovation.report import HOMES, interval


def render(d,usage):
    p = d["pooled"]
    lines = ["# Reliability of moving pointers","",
             "See the [design](../SCREEN.md) for the single gate and the [interpretation](../README.md) for limitations. Lower loss is better. Positive savings favor the first method. The denominator includes original program and step charges for every comparison.","",
             "## Cumulative query loss","","The choice uses only earlier support, including for the shortest query. Solo uses only the specified copy probability. All other copy groups also allow six combinations with the native delayed forecasts. Full expands Base by Adapt. Null expands Base by Shuffle.","",
             "| Method | 25 bytes | 100 bytes | 200 bytes |","| --- | ---: | ---: | ---: |"]
    def name(k):
        return k.replace("_"," ").capitalize()
    for k in MENUS:
        values = " | ".join(f"{p[k+'_bpb'+str(n)]:.5f}" for n in PREFIX)
        lines.append(f"| {name(k)} | {values} |")
    lines.extend(["","## Paired savings in percent","",
                  "The 95% Student intervals describe variation across the 16 seed differences and across eight paired donor panels. Seeds eight apart share their donor segments. Every panel shares nine homes. The omission range drops each destination once. No adjustment for exploratory comparisons. Changed counts compare full query wire trajectories selected on support, including equal predictions reached through different methods as unchanged. Wins count strictly positive seed differences.",""])
    for kind,title in (("forward","Support choice"),("oracle","Hindsight")):
        lines.extend([f"### {title}","","| Comparison | Savings | Seed interval | Panel interval | Omission range | Wins |"+(" Changed |" if kind=="forward" else ""),
                      "| --- | ---: | ---: | ---: | ---: | ---: |"+(" ---: |" if kind=="forward" else "")])
        for a,b in PAIRS:
            k = f"{kind}_{a}_vs_{b}_pct"
            lo,hi = d["omit_ranges"][k]
            seed = d["paired_95"][k]
            extra = f" {p[a+'_changed_'+b]} |" if kind=="forward" else ""
            lines.append(f"| {name(a)} vs {name(b)} | {p[k]:+.5f} | {interval(seed)} | {interval(d['grouped_95'][k])} | [{lo:+.5f}, {hi:+.5f}] | {seed['wins']} |{extra}")
        lines.append("")
    lines.extend(["## Destination differences","",
                  "Opportunity uses hindsight. Remaining columns are support choices in percent of the original charge or counts across 16 visits.","",
                  "| Home | Opportunity | Full vs Base | Adapt vs Private | Solo adapt vs Solo restart | Changed Full vs Base |",
                  "| --- | ---: | ---: | ---: | ---: | ---: |"])
    for home,row in zip(HOMES,d["homes"],strict=True):
        values = " | ".join(f"{row[k+'_pct']:+.5f}" for k in
                            ("opportunity","forward_full_vs_base","forward_adapt_vs_private",
                             "forward_solo_adapt_vs_solo_restart"))
        lines.append(f"| {home} | {values} | {row['full_changed_base']} |")
    lines.extend(["","## Which pointer won?","",
                  "Each row contains counts across 230,400 query ticks. Carried means the selected pointer was at least one tick old. Error means at least one mismatch in its checked past. Active requires confidence strictly over one half before mixing.","",
                  "| Group | Carried | With error | Active | Active carried | Active with error |",
                  "| --- | ---: | ---: | ---: | ---: | ---: |"])
    for group,row in zip(GROUPS,usage[:,:,1].sum(axis=(0,1)),strict=True):
        lines.append(f"| {name(group)} | "+" | ".join(f"{v:,}" for v in row)+" |")
    z = d["history"]
    lines.extend(["","## Adding two donor segments per round","",
                  "Standalone, deterministic, repeated queries. Each prefix is a mean over nine homes. Adjacent savings and the omission range use the unweighted mean of the three prefixes. Historical work increases each round. No independent replication is implied.","",
                  "| Method | Round | 25 bytes | 100 bytes | 200 bytes | Mean | Savings | Omission range |",
                  "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |"])
    for j,method in enumerate(("Adapt","Restart","Private")):
        for i in range(4 if j<2 else 1):
            rates = " | ".join(f"{rate:.6f}" for rate in z["prefixes"][i][j])
            delta = "— | —"
            if j==0 and i:
                delta = f"{z['adjacent'][i-1]:+.6f} | [{z['omit_min'][i-1]:+.6f}, {z['omit_max'][i-1]:+.6f}]"
            lines.append(f"| {method} | {i+1 if j!=2 else 'All'} | {rates} | {z['means'][i][j]:.6f} | {delta} |")
    lines.extend(["","| Home | Adapt 1 | Adapt 2 | Adapt 3 | Adapt 4 | Restart 4 | Private |",
                  "| --- | ---: | ---: | ---: | ---: | ---: | ---: |"])
    for home,row in zip(HOMES,z["homes"],strict=True):
        rates = [v[0] for v in row]+row[3][1:]
        lines.append(f"| {home} | "+" | ".join(f"{rate:.6f}" for rate in rates)+" |")
    lines.extend(["","[Full receipt](summary.json) · [Archive](paths.npz) · [Generator](../report.py)"])
    return "\n".join(lines)+"\n"


if __name__=="__main__":
    doc = verify()
    with np.load(DEST/"paths.npz",allow_pickle=False) as archive:
        text = render(doc,archive["usage"])
    path = DEST/"RESULTS.md"
    if path.exists():
        check(path.read_text()==text,"Published tables differ")
    else:
        path.write_text(text)
