"""Tables from published receipts. No private inputs."""
import numpy as np

from hiring.controls import check
from innovation.report import HOMES, interval
from renewal import score
from renewal.screen import DEST
from renewal.verify import verify


def menus(doc, module):
    p = doc["pooled"]
    out = ["## Support-selected forecasts","",
           "Each row gives cumulative query loss in raw bits per byte. Lower is better. A choice uses the entire preceding 200-byte support. It stays fixed through all query prefixes. Solo paths exclude the two native mixtures. Base is the reference. Full adds the foreign rule and Null adds its shuffled control.","",
           "| Menu | 25 bytes | 100 bytes | 200 bytes |","| --- | ---: | ---: | ---: |"]
    def name(k):
        return k.replace("_"," ").capitalize()
    for k in module.MENUS:
        vals = " | ".join(f"{p[k+'_bpb'+str(n)]:.6f}" for n in module.PREFIX)
        out.append(f"| {name(k)} | {vals} |")
    out.extend(["","## Matched savings in percent of the original charge","",
                "Positive savings favor the first menu. The point estimate pools bits. Student intervals use 16 paired differences or eight means of seed pairs sharing their historical training segments. Omission ranges drop each destination once. Wins count strictly positive seed differences. Changed counts compare support-selected forecasts across 144 queries by their full wire digests. The same nine destinations recur. These exploratory intervals lack multiplicity adjustment and do not measure variation on unseen kinds.",""])
    for kind,title in (("forward","Frozen on support"),("oracle","Cheapest feasible path in hindsight")):
        forward = kind=="forward"
        out.extend([f"### {title}","","| Comparison | Savings | Seed 95% | Panel 95% | Drop one home | Wins |"+(" Changed |" if forward else ""),
                    "| --- | ---: | ---: | ---: | ---: | ---: |"+(" ---: |" if forward else "")])
        for a,b in module.PAIRS:
            key = f"{kind}_{a}_vs_{b}_pct"
            ci = doc["paired_95"][key]
            lo,hi = doc["omit_ranges"][key]
            suffix = f" {p[a+'_changed_'+b]} |" if forward else ""
            out.append(f"| {name(a)} vs {name(b)} | {p[key]:+.6f} | {interval(ci)} | {interval(doc['grouped_95'][key])} | [{lo:+.5f}, {hi:+.5f}] | {ci['wins']} |{suffix}")
        out.append("")
    return out


def render(doc,a):
    p = doc["pooled"]
    z = doc["history"]
    k = "opportunity_pct"
    out = ["# Timing a reset","","The [only gate](../SCREEN.md) adds the three unrestricted schedule optima to the reference. All comparisons marked Full use the adaptive foreign rule. No hindsight schedule is available to the forward menus.","",
           f"**Opportunity was {p[k]:.6f}%** with a paired seed interval of {interval(doc['paired_95'][k])} and a panel interval of {interval(doc['grouped_95'][k])} percent. Hindsight reduced the reference by {p['gain_bits']:.3f} bits on a denominator of {p['paid_bits']:.3f} charged bits. {p['improved']} of 144 queries improved.","",
           "## Query resets and optimal costs","",
           "The three unrestricted optima have separate schedules. For every other row, one schedule produces all three forecasts. Counts are averages per 99 opportunities. Each loss is at 200 bytes, in bits per byte.","",
           "| Schedule | Resets | Solo | With pooled delayed | With fresh delayed |","| --- | ---: | ---: | ---: | ---: |"]
    resets = a["resets"][:,:,1].mean(axis=(0,1))
    loss = a["costs"][:,:,1,7:,2].mean(axis=(0,1)).reshape(-1,3)/200
    for j,rule in enumerate((*score.GROUPS,"Hindsight")):
        n = f"{resets[j]:.2f}" if j<10 else " / ".join(f"{r:.2f}" for r in resets[10:])
        out.append(f"| {rule.capitalize()} | {n} | "+" | ".join(f"{rate:.6f}" for rate in loss[j])+" |")
    out.extend(["","## Extra training segments from other homes","",
                "Adaptive standalone predictions only, with the identical query each round. Mean is the equally weighted average across prefix rates. The final three controls use constant history. Changed counts are differences in reset decisions relative to the preceding round out of 891. The last column drops each home once.","",
                "| Rule | 25 | 100 | 200 | Mean | Resets | Changed | Savings | Omission range |",
                "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |"])
    for j,rule in enumerate(("Round 1","Round 2","Round 3","Round 4","Private","Never","Hindsight")):
        counts = z["resets"][j] if j<4 else int(a["resets"][0,:,1,(5,0,10)[j-4]].sum())
        more = "— | — | —"
        if 0<j<4:
            more = f"{z['switches'][j-1]} | {z['adjacent'][j-1]:+.6f} | [{z['omit_min'][j-1]:+.6f}, {z['omit_max'][j-1]:+.6f}]"
        vals = " | ".join(f"{v:.6f}" for v in z['prefixes'][j])
        out.append(f"| {rule} | {vals} | {z['means'][j]:.6f} | {counts} | {more} |")
    out.extend(["","## By destination","","First two columns are charged savings in percent. Subsequent columns give standalone prefix means in bits per byte.","",
                "| Home | Opportunity | Full vs Base | R1 | R2 | R3 | R4 | Private | Never | Hindsight |",
                "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |"])
    for name,row,rates in zip(HOMES,doc["homes"],z["homes"],strict=True):
        vals = " | ".join(f"{v:.5f}" for v in rates)
        out.append(f"| {name} | {row[k]:.5f} | {row['forward_full_vs_base_pct']:+.5f} | {vals} |")
    out.extend(["",*menus(doc,score),"[Study](../README.md) · [Summary](summary.json) · [Evidence](paths.npz)"])
    return "\n".join(out)+"\n"


def write(path,text):
    if path.exists():
        check(path.read_text()==text,"Changed tables")
    else:
        path.write_text(text)


if __name__=="__main__":
    doc = verify()
    with np.load(DEST/"paths.npz",allow_pickle=False) as a:
        write(DEST/"RESULTS.md",render(doc,a))
