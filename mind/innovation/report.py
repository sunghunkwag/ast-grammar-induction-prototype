"""Reproduce the public tables from the verified archives."""
import json

from innovation.diagnostic import RECEIPT
from innovation.screen import DEST
from innovation.verify import verify

HOMES=("Speech","ECG","EEG","Weather","Microscopy","Astronomy","Seismogram","Satellite","Multilingual")
METHODS=(("pool","Pool"),("delayed","Delayed AdaGrad"),("native","Original four"),
         ("identity","Untransformed"),("local","Local filters"),("foreign","Transferred filters"),
         ("permuted","Shuffled filters"),("base","Reference"),("full","Expanded"),
         ("null","Matched shuffle"),("fresh_base","Fresh reference"),
         ("fresh_full","Fresh expanded"),("fresh_null","Fresh matched shuffle"))
PAIRS=(("full","base"),("full","null"),("full","pool"),("full","delayed"),("full","native"),
       ("foreign","local"),("foreign","permuted"),("foreign","identity"),("local","identity"),
       ("permuted","identity"),("foreign","delayed"),("fresh_full","fresh_base"),
       ("fresh_full","fresh_null"))


def interval(record):
    return f"[{record['lower']:+.5f}, {record['upper']:+.5f}]"


def render(d,signs):
    p=d["pooled"]
    lines=["# Invertible prediction study","","The [protocol](../SCREEN.md) defines one gate. All comparisons here are exploratory. Lower raw bits per byte are better. Positive savings favor the first method. The [study guide](../README.md) explains the candidate sets and controls.","",
           "## Cumulative loss after choosing on earlier support","","| Choice | 25 bytes | 100 bytes | 200 bytes |",
           "| --- | ---: | ---: | ---: |"]
    for k,name in METHODS:
        values=" | ".join(f"{p[k+'_bpb'+str(n)]:.5f}" for n in (25,100,200))
        lines.append(f"| {name} | {values} |")
    lines.extend(["","## Savings as a percentage of the original charged cost","",
                  "The point estimate pools all costs. The 95% Student intervals use 16 paired seed percentages or eight means over seeds sharing the same donor panel. Panels share destinations and the same nine kinds. Dropping each destination once gives a descriptive range. None of these intervals quantify uncertainty on completely new kinds. Seed wins count strictly positive differences. No correction for exploratory comparisons is applied."])
    names=dict(METHODS)
    for prefix,heading in (("oracle","Whole-query hindsight"),("forward","Frozen on support")):
        lines.extend(["",f"### {heading}","","| Comparison | Savings | Seed interval | Panel interval | Drop one home | Seed wins |",
                      "| --- | ---: | ---: | ---: | ---: | ---: |"])
        for a,b in PAIRS:
            key=f"{prefix}_{a}_vs_{b}_pct"
            seeds=d["paired_95"][key]
            panels=d["grouped_95"][key]
            low,high=d["omit_ranges"][key]
            lines.append(f"| {names[a]} vs {names[b]} | {p[key]:+.5f}% | {interval(seeds)} | {interval(panels)} | [{low:+.5f}, {high:+.5f}] | {seeds['wins']} |")
    lines.extend(["","## Home sensitivity","","The final three savings columns use support selection. Changed queries compare decoded predictions of the expanded and reference choices over 16 seeds.","",
                  "| Destination | Opportunity | Expanded vs reference | Transferred vs local | Transferred vs identity | Changed queries |",
                  "| --- | ---: | ---: | ---: | ---: | ---: |"])
    for name,row in zip(HOMES,d["homes"],strict=True):
        vals=" | ".join(f"{row[k+'_pct']:+.5f}%" for k in
                        ("opportunity","forward_full_vs_base","forward_foreign_vs_local","forward_foreign_vs_identity"))
        lines.append(f"| {name} | {vals} | {row['full_changed_vs_base']} |")
    lines.extend(["","## What a single count can learn","","The [sign analysis](../DIAGNOSTIC.md) compares the probability assigned by one private count with that of a fresh native recipient's delayed readout. Each row is one fixed transformation averaged across all paired queries. The last two columns measure how often sign decisions differ from the corresponding one-lag filter and how many entire query switch sequences match it exactly.","",
                  "| Source | Lags | Error rate | Count bits/byte | Native bits/byte | Native savings vs identity, bits/byte | Sign changes | Exact matches |",
                  "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |"])
    q=signs["results"]["query"]
    for i,(source,depth) in enumerate([("Identity",0)]+[(k,n) for k in ("Local","Transferred","Shuffled") for n in (1,4,16)]):
        extra=f"{100*q['changed_vs_first'][i]:.2f}% | {q['identical_to_first'][i]}" if i else "— | —"
        lines.append(f"| {source} | {depth} | {100*q['error_rate'][i]:.2f}% | {q['count_bpb'][i]:.5f} | {q['native_bpb'][i]:.5f} | {q['native_savings'][i]:+.5f} | {extra} |")
    history=signs["results"]["growing"]
    lines.extend(["","## Accumulating foreign observations","","Each filter uses all available earlier donor segments through that generation, excluding the destination. One deterministic sequence per depth. Only the private count predicts the error bits here. Each mean weighs three cumulative prefix rates equally. A positive change means the rate decreased. Omission ranges remove one destination at a time.","",
                  "| Lags | Generation | Error rate | 25 bytes | 100 bytes | 200 bytes | Mean | Improvement | Drop one home | Sign changes |",
                  "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |"])
    for j,n in enumerate((1,4,16)):
        for i in range(4):
            rates=" | ".join(f"{x:.5f}" for x in history["bpb"][i][j])
            delta="— | — | —"
            if i:
                low,high=[history[k][i-1][j] for k in ("omit_min","omit_max")]
                delta=f"{history['gains'][i-1][j]:+.5f} | [{low:+.5f}, {high:+.5f}] | {history['sign_changes'][i-1][j]*100:.2f}%"
            lines.append(f"| {n} | {i+1} | {100*history['error_rate'][i][j]:.2f}% | {rates} | {history['means'][i][j]:.5f} | {delta} |")
    lines.extend(["","### Per-home prefix means","","| Destination | Lags | G1 | G2 | G3 | G4 |","| --- | ---: | ---: | ---: | ---: | ---: |"])
    for name,values in zip(HOMES,history["homes"],strict=True):
        for j,n in enumerate((1,4,16)):
            columns=" | ".join(f"{g[j]:.5f}" for g in values)
            lines.append(f"| {name} | {n} | {columns} |")
    return "\n".join(lines)+"\n"


if __name__=="__main__":
    report=render(verify(),json.loads(RECEIPT.read_text()))
    path=DEST/"RESULTS.md"
    if path.exists():
        if report!=path.read_text():
            raise ValueError("Tables differ")
    else:
        path.write_text(report)
