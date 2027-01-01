"""Tables from public calibration receipts, including controls and sensitivity."""
from calibration.score import MENUS, PAIRS, PREFIX
from calibration.screen import DEST
from calibration.verify import verify
from innovation.report import HOMES,interval

NAMES=dict(zip(MENUS,("Pool","Delayed AdaGrad","Native","Reference","Expanded","Matched shuffle",
       "Fresh reference","Fresh expanded","Fresh shuffle","Confidence only","Local","Two local",
       "Foreign","Local and foreign","Permuted","Local and permuted"),strict=True))


def render(doc):
    p=doc["pooled"]
    lines=["# Reliability and disagreement","","Use the [protocol](../SCREEN.md) and [interpretation](../README.md) with these numbers. All data are from the same nine familiar streams. Raw cumulative rates favor lower values. Every support selection is frozen before any query observation.","",
           "## Support-selected raw loss in bits per byte","","| Options | 25 bytes | 100 bytes | 200 bytes |","| --- | ---: | ---: | ---: |"]
    for k,label in NAMES.items():
        rates=" | ".join(f"{p[k+'_bpb'+str(n)]:.5f}" for n in PREFIX)
        lines.append(f"| {label} | {rates} |")
    lines.extend(["","## Savings relative to the charged pool denominator","",
                  "Positive estimates favor the first procedure. Intervals use Student t on 16 paired seed percentages or eight means of seeds sharing the same foreign training segments. The sensitivity range drops each destination once. These intervals condition on the homes and do not account for repeated exploration."])
    for kind,title in (("oracle","Choosing with hindsight"),("forward","Choosing on the earlier support")):
        lines.extend(["","### "+title,"","| Pair | Savings | Seed interval | Panel interval | Drop one home | Seed wins |",
                      "| --- | ---: | ---: | ---: | ---: | ---: |"])
        for a,b in PAIRS:
            k=kind+"_"+a+"_vs_"+b+"_pct"
            seed=doc["paired_95"][k]
            group=doc["grouped_95"][k]
            lo,hi=doc["omit_ranges"][k]
            lines.append(f"| {NAMES[a]} vs {NAMES[b]} | {p[k]:+.6f}% | {interval(seed)} | {interval(group)} | [{lo:+.5f}, {hi:+.5f}] | {seed['wins']} |")
    lines.extend(["","## Destinations","","The first savings column is the implementation gate in hindsight. The remaining savings use earlier support only. The final count compares complete decoded trajectories chosen from the expanded and reference sets.","",
                  "| Home | Opportunity | Expanded vs reference | Fresh expanded vs reference | Local and foreign vs two local | Changed |",
                  "| --- | ---: | ---: | ---: | ---: | ---: |"])
    for home,r in zip(HOMES,doc["homes"],strict=True):
        rates=" | ".join(f"{r[k]:+.6f}%" for k in
                ("opportunity_pct","forward_full_vs_base_pct","forward_fresh_full_vs_fresh_base_pct",
                 "forward_both_vs_two_local_pct"))
        lines.append(f"| {home} | {rates} | {r['full_changed_base']} |")
    return "\n".join(lines)+"\n"


if __name__=="__main__":
    path=DEST/"RESULTS.md"
    output=render(verify())
    if path.exists():
        if path.read_text()!=output:
            raise ValueError("Calibration tables differ")
    else:
        path.write_text(output)
