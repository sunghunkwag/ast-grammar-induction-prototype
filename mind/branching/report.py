"""Generate tables exclusively from the audited public prices and structures."""
import numpy as np

from branching import score
from branching.screen import DEST
from branching.verify import verify
from innovation.report import HOMES,interval
from renewal.report import menus,write


def render(doc,a):
    p = doc["pooled"]
    z = doc["history"]
    key = "opportunity_pct"
    out = ["# Conditional questions about earlier bits","",
           "The [gate](../SCREEN.md) compares the best fixed set with the best conditional tree, both with free fallback to the seven original options. All later support comparisons use only feasible choices. Lower raw cost and higher savings are better.","",
           f"**Opportunity was {p[key]:.6f}%** with a paired seed interval of {interval(doc['paired_95'][key])} and panel interval of {interval(doc['grouped_95'][key])} percent. Hindsight saved {p['gain_bits']:.3f} bits against {p['paid_bits']:.3f} charged bits on {p['improved']} of 144 queries. Removing fallback gave {p['isolated_pct']:.6f}% on the same denominator.","",
           "## How much of the tree did recipients use?","",
           "A unique program counts a distinct ordered tree encoded by the internal lag indices. Columns count distinct programs across 144 queries, distinct forecasts summed over homes after deduplicating seeds, and means per visit. The largest leaf reports a mean number of ticks. Query losses use 200 bytes. The last two rows use hindsight.","",
           "| Rule | Programs | Forecasts | Internal nodes | Occupied leaves | Largest leaf | Bits per byte |",
           "| --- | ---: | ---: | ---: | ---: | ---: | ---: |"]
    for j,k in enumerate(score.LABELS[7:]):
        codes = a["programs"][:,:,1,j].reshape(-1,15)
        paths = sum(len(set(col)) for col in a["hashes"][:,:,1,j+7].T)
        occ,peak = a["occupancy"][:,:,1,j].mean(axis=(0,1))
        loss = a["costs"][:,:,1,j+7,2].mean()/200
        out.append(f"| {k} | {len(np.unique(codes,axis=0))} | {paths} | {(codes!=0).sum(axis=1).mean():.3f} | {occ:.3f} | {peak:.2f} | {loss:.6f} |")
    out.extend(["","## Adding donor segments","",
                "Rounds share destination observations and initial private state. Each round adds two historical segments per source. The mean gives each cumulative prefix equal weight. Changed trees count destinations with a changed program relative to the prior round. Changed ticks count distinct wire predictions from that transition out of 14,400 paired ticks. The omission range drops each destination once.","",
                "| Method | 25 bytes | 100 bytes | 200 bytes | Mean | Changed trees | Changed ticks | Savings | Omission range |",
                "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |"])
    for j,k in enumerate(("Round 1","Round 2","Round 3","Round 4","Support tree","Historical local","Hindsight set","Hindsight tree")):
        extra = "— | — | — | —"
        if 0<j<4:
            extra = f"{z['switches'][j-1]} | {z['changes'][j-1]} | {z['adjacent'][j-1]:+.6f} | [{z['omit_min'][j-1]:+.6f}, {z['omit_max'][j-1]:+.6f}]"
        vals = " | ".join(f"{v:.6f}" for v in z["prefixes"][j])
        out.append(f"| {k} | {vals} | {z['means'][j]:.6f} | {extra} |")
    out.extend(["","## Destination sensitivity","","Opportunity and the support-selected Full vs Base comparison use charged percentages. Rounds and controls give mean prefix loss in raw bits per byte.","",
                "| Home | Opportunity | Full vs Base | R1 | R2 | R3 | R4 | Support | Local | Best set | Best tree |",
                "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |"])
    for name,row,rates in zip(HOMES,doc["homes"],z["homes"],strict=True):
        vals = " | ".join(f"{v:.5f}" for v in rates)
        out.append(f"| {name} | {row[key]:.5f} | {row['forward_full_vs_base_pct']:+.5f} | {vals} |")
    body = menus(doc,score)
    body[2] = ("Each row gives cumulative query loss in raw bits per byte. Lower is better. The 200-byte support determines each menu choice. Base includes native and suffix paths and three support fits. Full adds Adapt, the exact foreign tree. Null adds its lag permutation instead. The support fits can win in-sample on support itself. Restricted menus exclude all three of them.")
    out.extend(["",*body,"[Study](../README.md) · [Summary](summary.json) · [Evidence](paths.npz)"])
    return "\n".join(out)+"\n"


if __name__=="__main__":
    doc = verify()
    with np.load(DEST/"paths.npz",allow_pickle=False) as a:
        write(DEST/"RESULTS.md",render(doc,a))
