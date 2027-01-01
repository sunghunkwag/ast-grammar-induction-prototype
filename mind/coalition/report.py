"""Regenerate compact forward and hindsight tables from independently audited receipts."""
from coalition.screen import DEST
from coalition.verify import verify

NAMES=("Speech","ECG","EEG","Weather","Microscopy","Astronomy","Seismogram",
       "Satellite","Multilingual")
EFFECTS=(
    ("Additional subsets vs reference","opportunity"),
    ("Additional subsets vs matched shuffle","oracle_vs_null"),
    ("Matched shuffle vs reference","null_vs_ref"),
    ("Additional subsets vs pool","oracle_vs_pool"),
    ("Additional subsets vs delayed AdaGrad","oracle_vs_ada_delay"),
    ("Eight foreign vs all nine sources","foreign_vs_all_nine"),
    ("Eight foreign vs destination alone","foreign_vs_self"),
    ("Retrieval alone, subsets vs reference","external_vs_external_ref"),
)
FORWARD=(
    ("Additional subsets vs reference","forward_vs_ref_fwd"),
    ("Additional subsets vs matched shuffle","forward_vs_null_fwd"),
    ("Additional subsets vs native selection","forward_vs_native"),
    ("Additional subsets vs pool","forward_vs_pool"),
    ("Additional subsets vs delayed AdaGrad","forward_vs_ada_delay"),
    ("Retrieval alone, subsets vs reference","external_fwd_vs_external_ref_fwd"),
    ("Eight foreign vs all nine sources","foreign_fwd_vs_all_nine_fwd"),
    ("Eight foreign vs destination alone","foreign_fwd_vs_self_fwd"),
    ("Eight foreign vs private metric","foreign_fwd_vs_private_fwd"),
    ("Eight foreign vs uniform metric","foreign_fwd_vs_uniform_fwd"),
    ("Eight foreign vs pool","foreign_fwd_vs_pool"),
    ("Eight foreign vs delayed AdaGrad","foreign_fwd_vs_ada_delay"),
)


def report(d):
    p=d["pooled"]
    lines=["# Source sharing results","","See the [study](../README.md) for definitions. All percentages use the original charged denominator. Positive savings favor the first procedure. The omission range drops each destination once from the final aggregate. The paired 95% Student intervals describe seed variation conditional on these nine streams. Seed variation in a comparison of two deterministic retrieval paths comes only from the native charge denominator. The omission range gives a more informative sensitivity check in that case.",""]
    for title,measures in (("Hindsight",EFFECTS),("Earlier support only",FORWARD)):
        lines.extend(["## "+title,"","| Comparison | Savings | Seed interval | Omission range |",
                      "| --- | ---: | ---: | ---: |"])
        for label,k in measures:
            k+="_pct"
            interval=d["paired_95"][k]
            omitted=[r[k] for r in d["omit_destination"]]
            lines.append(f"| {label} | {p[k]:+.5f}% | [{interval['lower']:+.5f}, {interval['upper']:+.5f}] | [{min(omitted):+.5f}, {max(omitted):+.5f}] |")
        lines.append("")
    lines.extend(["## Per-home comparisons","","The first column is the gate in hindsight. The remaining columns use only the earlier support, with a separate choice for every home. The retrieval-only comparison removes the native paths from both sides.","",
                  "| Home | Opportunity | Subsets vs reference | Retrieval only, subsets vs reference | Eight foreign vs nine |",
                  "| --- | ---: | ---: | ---: | ---: |"])
    for w,name in enumerate(NAMES):
        row=d["homes"][str(w)]
        cells=[row[k+"_pct"] for k in ("opportunity","forward_vs_ref_fwd",
                                       "external_fwd_vs_external_ref_fwd","foreign_fwd_vs_all_nine_fwd")]
        lines.append("| "+name+" | "+" | ".join(f"{x:+.5f}%" for x in cells)+" |")
    lines.extend(["","## Private retrieval without the native readout","",
                  "Raw bits per byte at the 200-byte endpoint. Lower is better. Each column uses an earlier support to choose its kernel. Only the two searches can also change their membership choice, including the choice of uniform or private retrieval. Each home has only one distinct retrieval result per column across all seeds.","",
                  "| Home | Private | Uniform | Destination | All nine | Eight foreign | Reference search | Full search |",
                  "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |"])
    for w,name in enumerate((*NAMES,"All")):
        row=d["homes"][str(w)] if w<9 else p
        cols=("private","uniform","self","all_nine","foreign","external_ref","external")
        lines.append("| "+name+" | "+" | ".join(f"{row[k+'_fwd_bpb']:.5f}" for k in cols)+" |")
    lines.extend(["","## Work","","| Item | Count |","| --- | ---: |",
                  f"| Native steps including restart | {d['steps_with_wake']:,} |",
                  f"| Distinct distance schedules summed across destinations | {sum(d['unique_schedules']):,} |",
                  f"| Distinct retrieval trajectories summed across fragments | {sum(map(sum,d['distinct'])):,} |",
                  f"| Eligible historical pairs | {d['used_pairs']:,} |",
                  f"| Distances including vectorized padding | {d['computed_pairs']:,} |",
                  f"| Weighted histogram terms | {d['kernel_terms']:,} |",
                  f"| Retrieval forecasts | {d['retrieval_forecasts']:,} |",
                  f"| CPU seconds | {d['cpu_s']:.2f} |",
                  f"| Elapsed seconds | {d['elapsed_s']:.2f} |"])
    return "\n".join(lines)+"\n"


if __name__=="__main__":
    target=DEST/"RESULTS.md"
    content=report(verify())
    if target.exists():
        if content!=target.read_text():
            raise ValueError("Report drift")
    else:
        target.write_text(content)
