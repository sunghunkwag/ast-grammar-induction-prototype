"""Rebuild paired summaries and the isolated history comparison."""
import numpy as np

from hiring.controls import check
from innovation.report import HOMES, interval
from pooling import score
from pooling.screen import DEST
from pooling.verify import verify
from renewal.report import menus,write


def opening(doc):
    p = doc["pooled"]
    k = "opportunity_pct"
    low,high = doc["omit_ranges"][k]
    return (f"**Hindsight saved {p[k]:.6f}%** of {p['paid_bits']:.2f} charged bits. The paired seed interval was "
            f"{interval(doc['paired_95'][k])} and the paired panel interval {interval(doc['grouped_95'][k])} percent. "
            f"Dropping each home once gave [{low:+.6f}, {high:+.6f}] percent. The expanded class improved "
            f"{p['improved']} of 144 queries for a total of {p['gain_bits']:.3f} bits.")


def history(z,names,headers):
    out = ["## Accumulating foreign observations","",
           "One deterministic trajectory per home. The mean gives equal weight to the three raw prefix losses in bits per byte. Positive adjacent savings indicate lower cost. Sensitivity ranges drop one destination at a time.","",
           f"| Rule | 25 bytes | 100 bytes | 200 bytes | Mean | {headers} | Changed forecasts | Savings | Drop one home |",
           "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |"]
    for i,label in enumerate(names):
        vals = " | ".join(f"{v:.6f}" for v in z["prefixes"][i])
        extra = "— | — | — | —"
        if 0<i<4:
            j = i-1
            extra = f"{z['switches'][j]} | {z['changes'][j]} | {z['adjacent'][j]:+.6f} | [{z['omit_min'][j]:+.6f}, {z['omit_max'][j]:+.6f}]"
        out.append(f"| {label} | {vals} | {z['means'][i]:.6f} | {extra} |")
    return out


def destinations(doc,names):
    out = ["## Destination differences","",
           "The first two numbers are percentages of the original charge. Remaining numbers are mean prefix losses.","",
           "| Home | Opportunity | Full vs Base | "+" | ".join(names)+" |",
           "| --- | ---: | ---: |"+" ---: |"*len(names)]
    for name,row,rates in zip(HOMES,doc["homes"],doc["history"]["homes"],strict=True):
        vals = " | ".join(f"{v:.5f}" for v in rates)
        out.append(f"| {name} | {row['opportunity_pct']:.5f} | {row['forward_full_vs_base_pct']:+.5f} | {vals} |")
    return out


def render(doc,a):
    out = ["# Sharing evidence between paired contexts","",opening(doc),"",
           "The [gate](../SCREEN.md) adds every permitted fixed table for each setting. Full in the forward comparisons adds only the foreign fit. The oracle columns cannot be selected on support.","",
           "## Pooling decisions","",
           "Counts are summed over all 144 query visits, 1,600 ticks and eight candidate lags before choosing a trajectory. Both offsets use identical actions. Equal predictions can arise from different strengths.","",
           "| Rule | Separate | Quarter | Half | Three quarters | Merged |",
           "| --- | ---: | ---: | ---: | ---: | ---: |"]
    for k,row in zip(("Private","Foreign","Shuffled","Historical local"),a["usage"][:,:,1].sum(axis=(0,1)),strict=True):
        out.append(f"| {k} | "+" | ".join(f"{n:,}" for n in row)+" |")
    out.extend(["",f"Of {144*167:,} forward-eligible query forecasts, {doc['duplicate_query']:,} duplicate another trajectory within the same visit. This includes the eight equivalent lag choices for the separate predictor at each offset.","",
                "## Lags frozen for the history diagnostic","",
                "The first round selects each lag on earlier support. All comparisons in the next two tables are standalone. Changed cells are counted out of 576 per transition and changed forecasts out of 14,400.","",
                ", ".join(f"{k} {v}" for k,v in zip(HOMES,a['lags'],strict=True))+".",""])
    names = ("R1","R2","R3","R4","Bayesian","Private","Separate","Merged")
    out.extend([*history(doc["history"],names,"Changed cells"),"",*destinations(doc,names),""])
    body = menus(doc,score)
    body[2] = ("Each row gives cumulative query loss in raw bits per byte. Lower is better. Choose on all 200 support bytes and retain the index at each query prefix. Solo excludes the native mixture. Base includes the original choices, all constant strengths, Bayesian and private estimates. Full adds the foreign rule, Null its permutation. Restricted menus use only standalone predictions and neutral half.")
    out.extend([*body,"[Study](../README.md) · [Receipt](summary.json) · [Costs and digests](paths.npz)"])
    return "\n".join(out)+"\n"


if __name__=="__main__":
    doc = verify()
    with np.load(DEST/"paths.npz",allow_pickle=False) as a:
        write(DEST/"RESULTS.md",render(doc,a))
