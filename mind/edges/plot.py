"""Plot matched windows and trace every changed forward choice back to its home."""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from hiring.controls import check
from innovation.report import HOMES
from innovation.score import group
from renewal.report import write


def analyze(study,control,start,end,contrast):
    dest = Path(study)/"results"
    d = json.loads((dest/"summary.json").read_text())
    with np.load(dest/"paths.npz",allow_pickle=False) as f:
        c = f["costs"]
    j = d["labels"].index(study if study=="span" else "graph")
    k = d["labels"].index(control)
    raw = c[:,:,1,k]-c[:,:,1,j]
    windows = np.diff(raw,axis=2,prepend=0)/[25,75,100]
    effects = []
    for x,record in zip(windows.transpose(2,0,1),d["windows"][control],strict=True):
        paired = group(x.mean(axis=1).tolist())
        check(paired==record["panel"],"Interval drift")
        effects.append([x.mean(),paired["lower"],paired["upper"]])
    seed,home = np.indices((16,9))
    support = c[:,:,0,:,2]
    before = support[:,:,:start].argmin(axis=2)
    after = support[:,:,:end].argmin(axis=2)
    savings = c[seed,home,1,before,2]-c[seed,home,1,after,2]
    check(abs(100*savings.sum()/d["pooled"]["paid_bits"]-d["pooled"][contrast])<1e-10,
          "Selection effect drift")
    rows = []
    for w,name in enumerate(HOMES):
        for new in sorted(set(after[:,w][before[:,w]!=after[:,w]])):
            keep = after[:,w]==new
            check(new>=start,"Expected an added path")
            rows.append((name,d["labels"][new],int(keep.sum()),float(savings[keep,w].sum())))
    return np.array(effects),rows


def main():
    graph,g = analyze("edges","online",43,44,"forward_full_vs_base_pct")
    span,s = analyze("span","refit",44,50,"forward_base_vs_previous_pct")
    out = ["# Where did the forward changes occur?", "",
           "This descriptive breakdown follows inspection of both screens. For each earlier support choose the "
           "least expensive whole trajectory with first ties. Compare that index with the one from the smaller menu. "
           "The numbers below account for every change. No query price determines selection. The two studies use "
           "different fragments of the same nine streams.", "",
           "| Expansion | Home | New path | Choices changed | Sum of query bits saved |",
           "| --- | --- | --- | ---: | ---: |"]
    for label,rows in (("Graph Base to Full",g),("Span Previous to Base",s)):
        for name,method,count,bits in rows:
            out.append(f"| {label} | {name} | {method} | {count} | {bits:+.6f} |")
        out.append(f"| {label} | All | | {sum(row[2] for row in rows)} | {sum(row[3] for row in rows):+.6f} |")
    out.extend(["","The second expansion includes six controls. Adding the foreign transition matrix to that menu "
                "changed no choice. The chart's left side isolates the foreign method against its own private updating "
                "control in each study, regardless of support selection. Each of eight donor panels appears twice. "
                "The intervals are descriptive. [Graph study](RESULTS.md) · [Span study](../../span/results/RESULTS.md) · "
                "[Calculation](../plot.py)","","![Changes over time and contributions by home](transfer.png)",""])
    write(Path("edges/results/CHOICES.md"),"\n".join(out))
    ink,muted,rule = "#122e44","#425c72","#d4dfe6"
    green,blue = "#126e64","#445eab"
    fig,(a,b) = plt.subplots(1,2,figsize=(12.5,6.25),gridspec_kw={"width_ratios":[1.16,1]})
    fig.subplots_adjust(left=.107,right=.94,bottom=.28,top=.703,wspace=.59)
    fig.text(.055,.91,"When did experience from other domains help?",weight="bold",size=19,color=ink)
    fig.text(.055,.848,"Two experiments on different fragments of nine familiar streams. Positive savings indicate lower prediction loss.",
             size=10.8,color=muted)
    for ax in (a,b):
        ax.set_axisbelow(True)
        ax.tick_params(length=0,labelcolor=muted,labelsize=10,pad=7)
        for spine in ax.spines.values():
            spine.set_visible(False)
    a.set_title("Savings over private online learning",loc="left",weight="bold",size=12.5,color=ink,pad=18)
    a.set_ylim(-.115,.117)
    a.set_xlim(-.45,2.45)
    a.set_yticks([-.1,-.05,0,.05,.1],["−0.10","−0.05","0","+0.05","+0.10"])
    a.set_ylabel("Bits per byte",labelpad=5,color=muted)
    a.set_xticks(range(3),["First 25 bytes","Next 75","Last 100"])
    a.grid(axis="y",color=rule)
    a.axhline(0,lw=1,color=muted)
    for rate,shift,label,color in ((graph,-.08,"Graph",green),(span,.08,"Span",blue)):
        mean,lo,hi = rate.T
        a.errorbar(np.arange(3)+shift,mean,yerr=(mean-lo,hi-mean),fmt="o",color=color,
                   capsize=5,ms=7,elinewidth=2,capthick=1.6,label=label)
        for i,m in enumerate(mean):
            a.text(i+shift,hi[i]+.009 if shift<0 else lo[i]-.014,f"{m:+.3f}",ha="center",
                   weight="bold",color=color,fontsize=10,bbox=dict(facecolor="white",edgecolor="none",pad=0.35))
    a.legend(loc="upper right",ncol=2,frameon=True,framealpha=1.,edgecolor="white",labelcolor=ink,columnspacing=.6,handletextpad=.2)
    b.set_title("Impact of added menu choices",loc="left",weight="bold",size=12.5,color=ink,pad=18)
    names = []
    for i,(home,method,count,bits) in enumerate(g+s):
        color = green if method=="graph" else "#815327"
        names.append(home+"\n"+("Graph" if method=="graph" else "Reverse order"))
        b.barh(i,bits,height=.48,color=color)
        b.text(max(bits,0)+24,i,f"{bits:+.1f}",va="center",weight="bold",color=color,size=10)
    b.set_yticks(np.arange(len(names)),names)
    b.invert_yaxis()
    b.set_xlim(-200,1170)
    b.set_xticks([0,250,500,750,1000])
    b.grid(axis="x",color=rule)
    b.axvline(0,lw=1,color=muted)
    b.set_xlabel("Total bits saved across 16 seeds",color=muted,labelpad=8)
    fig.text(.055,.13,"Left    Whiskers show 95% t intervals across eight donor panels. Each panel contributes two paired seeds.",size=10.2,color=muted)
    fig.text(.055,.075,"Right   Only four homes changed choices. Reverse order is a fixed control. The learned span transitions were never selected.",
             size=10.2,color=muted)
    fig.savefig("edges/results/transfer.png",dpi=130,metadata={"Software":"Matplotlib"})
    plt.close(fig)


if __name__=="__main__":
    main()
