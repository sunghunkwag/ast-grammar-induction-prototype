"""Regenerate the comparisons from the published evidence."""
import json
from pathlib import Path

from coupled.stats import ARMS, GENERATIONS, METHODS, REQUIRED, SEEDS
from coupled.run import DEST


def interval(v, adj=False):
    suffix = "_adj" if adj else ""
    return f'{v["mean"]:+.5f} [{v["lower"+suffix]:+.5f}, {v["upper"+suffix]:+.5f}]'


def figure(s):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.ticker import MaxNLocator
    fig,(a,b) = plt.subplots(1,2,figsize=(12,5.5),gridspec_kw={"width_ratios":[1.14,1]})
    fig.subplots_adjust(left=.085,right=.96,top=.77,bottom=.23,wspace=.33)
    navy = "#112b42"
    fig.text(.05,.9,"Does each generation learn faster?",fontsize=19,weight="bold",color=navy)
    fig.text(.05,.841,"Six development streams   •   16 paired seeds   •   Four donor generations",
             fontsize=11,color="#425865")
    colors=["#006e78","#cb5324","#6349a7","#495a68"]
    for ax in (a,b):
        ax.spines[["top","right","left","bottom"]].set_visible(False)
        ax.tick_params(length=0,pad=6,labelcolor=navy)
        ax.grid(axis="y",color="#dce4e5",linewidth=.8)
        ax.set_axisbelow(True)
    for i,m in enumerate((*METHODS,"pool")):
        costs = [s["generations"][str(g)]["arms"][m]["learning_cost"] for g in GENERATIONS]
        a.plot(GENERATIONS,costs,marker="o",color=colors[i],label=m,lw=2,
               linestyle="--" if m=="pool" else "-")
        if m=="pool":
            continue
        for j,(g,h) in enumerate(((1,2),(2,3),(3,4))):
            d = s["learning"][m]["savings"][f"{g}->{h}"]
            b.errorbar(j+(i-1)*.18,d["mean"],yerr=d["mean"]-d["lower_adj"],
                       color=colors[i],capsize=4,fmt="o",lw=1.7)
    a.set_xticks(GENERATIONS,["G1","G2","G3","G4"])
    a.set_title("Mean learning cost  ·  lower is better",loc="left",fontsize=11,weight="bold",color=navy,pad=12)
    a.set_ylabel("Bits per fresh byte",color=navy)
    a.yaxis.set_major_locator(MaxNLocator(6))
    b.axhline(0,color=navy,linewidth=1)
    b.set_xticks([0,1,2],["G1 → G2","G2 → G3","G3 → G4"])
    b.set_title("Savings  ·  above zero favors later",loc="left",fontsize=11,weight="bold",color=navy,pad=12)
    b.yaxis.set_major_locator(MaxNLocator(6))
    a.legend(ncol=4,frameon=False,bbox_to_anchor=(-.06,-.1),loc="upper left",columnspacing=1,fontsize=10)
    fig.text(.548,.105,"Bars show paired 98⅓% intervals across seeds.",color=navy,fontsize=10)
    fig.text(.05,.032,"Each cost averages the 25-, 100- and 200-byte prefix rates. The gate requires positive, nonshrinking gains in the same 12 seeds.",fontsize=9,color="#425865")
    fig.savefig(DEST/"learning.png",dpi=156)
    plt.close(fig)


def main():
    d=json.loads((DEST/"evidence.json").read_text())
    s=d["results"]
    final=s["generations"]["4"]
    out=["# Conditional interaction study", "",
         "The gate requires positive nonshrinking savings on each of three transitions in the same 12 or more seeds. Each seed weights three cumulative prefix rates and six streams equally. Positive values favor the later generation or the tested method. Intervals are paired Student intervals across 16 seeds on fixed development data. The wider 98⅓% bounds govern the decision across three methods. Repeated exploration on these streams still limits generalization.", "",
         "![Paired learning curves and savings](learning.png)", ""]
    def table(head, rows):
        out.append("| "+" | ".join(head)+" |")
        out.append("| --- |"+" ---: |"*(len(head)-1))
        for r in rows:
            out.append("| "+" | ".join(map(str,r))+" |")
        out.append("")
    out+=["## Successive savings in bits per byte",""]
    for adjusted in (True,False):
        out.append("### Adjusted 98⅓% intervals" if adjusted else "### Descriptive 95% intervals")
        out.append("")
        table(["Method","Seeds","1 → 2","2 → 3","3 → 4","1 → 4"],
              [[m,str(v["qualifying_count"])+"/16"]+[interval(k,adjusted) for k in v["savings"].values()]
               for m in (*METHODS,"pool") for v in [s["learning"][m]]])
    out+=["## Final generation and adaptation","",
          "Raw cumulative rates use fresh observations only. Charged rates include historical steps and matched program padding. The last column averages all three raw rates. The prices on controls here reflect the matched protocol.",""]
    table(["Method","25 bytes","100 bytes","200 bytes","Charged at 200","Mean learning cost"],
          [[m]+[f"{v:.5f}" for v in (*r["raw_bpb"].values(),r["charged_bpb"],r["learning_cost"])]
           for m in ARMS for r in [final["arms"][m]]])
    for m in METHODS:
        q=s["learning"][m]["qualifying_seeds"]
        out.extend([f"## {m}","","The complete decision "+("passed." if m in s["qualified"] else "failed."),
                    "Seeds meeting the three-gain shape were "+(", ".join(map(str,q)) if q else "absent")+".",
                    "The frozen comparison is descriptive. All other controls require strictly positive adjusted lower bounds.",""])
        table(["Control","Savings [95%]","Savings [98⅓%]","Seed wins"],
              [[k,interval(v),interval(v,True),v["wins"]] for k in (*REQUIRED[m],m+"_frozen")
               for v in [final["minus"][m][k]]])
        table(["Seed","G1","G2","G3","G4","G1 − G2","G2 − G3","G3 − G4"],
              [[seed]+[f"{v[seed-1]:.5f}" for v in s["learning"][m]["cost_by_generation"].values()]
               +[f'{v["pairs"][seed-1]:+.5f}' for v in list(s["learning"][m]["savings"].values())[:3]]
               for seed in SEEDS])
    out.extend(["## Familiar prefix retention","",
                "Each probe conditions on a fresh fork of its donor state and a previously seen 200-byte prefix. Costs may reflect memorization. Final minus best earlier is computed separately for each seed and home. Positive values there indicate regression. The last column counts home means that deteriorated from G1 to G4.",""])
    table(["Head","G1","G2","G3","G4","Savings [95%]","Final minus best earlier","Worse homes"],
          [[m]+[f"{x:.5f}" for x in v["costs"]]+[interval(v["savings"]),f'{v["final_minus_best_prior"]:+.5f}',v["worlds_worse"]]
           for m,v in d["retention"].items()])
    out.extend(["## Physical work",""])
    table(["Stage","Neuron steps","CPU seconds"],
          [[k,f"{steps:,}",f'{d["cpu_s"][k]:.2f}'] for k,steps in d["steps"].items()]+
          [["Total",f'{d["total_steps"]:,}',f'{d["total_cpu_s"]:.2f}']])
    out.extend(["The total includes both opportunity experiments, controls, training, search, target evaluation, retention, replay, the remote reconstruction and the speed fixture. It excludes compilation, unit tests, offline reporting, downloads and storage. The step tariff counts core neurons. The CPU receipts include the additional readouts. The memory tariff is incomplete.","",
                "[All visit scores](targets.csv) · [Original and expanded trace hashes](traces.csv) · [Training](homes.csv) · [Retention](retention.csv) · [Stage receipts](work.csv) · [Checkpoint hashes](states.csv) · [Machine-readable evidence](evidence.json)"])
    (DEST/"RESULTS.md").write_text("\n".join(out)+"\n")
    figure(s)


if __name__=="__main__":
    main()
