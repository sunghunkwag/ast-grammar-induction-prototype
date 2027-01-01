"""Reproduce the descriptive decomposition on the three archived query prefixes."""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from innovation.score import group
from interleave import score
from hiring.controls import check

DEST = Path(__file__).parent/"results"


def numbers():
    doc = json.loads((DEST/"summary.json").read_text())
    with np.load(DEST/"paths.npz",allow_pickle=False) as f:
        cost = f["costs"][:,:,1]
    methods = ("phase","split","private","adapt")
    ids = [score.MENUS["solo_"+k][0] for k in methods]
    means = (cost[:,:,ids]/[25,100,200]).mean(axis=1)
    check(np.array_equal(means[:8],means[8:]),"Panel mismatch")
    expected = [[doc["pooled"][f"solo_{k}_bpb{n}"] for n in (25,100,200)] for k in methods]
    check(np.allclose(means.mean(axis=0),expected,rtol=0,atol=1e-12),"Prefix prices changed")
    steps = -np.diff(means,axis=1)
    x = steps[:,-1]
    ci = [group(row.tolist()) for row in x.T]
    return steps.mean(axis=0),np.array([[r["lower"],r["upper"]] for r in ci])


def main():
    savings,ci = numbers()
    ink,grey,light = "#122f49","#465e73","#d9e3ea"
    colors = ("#22736a","#567bb0","#b84e23")
    fig,(left,right) = plt.subplots(1,2,figsize=(12,6.4),gridspec_kw={"width_ratios":[1.14,1]})
    fig.subplots_adjust(left=.094,right=.955,bottom=.263,top=.705,wspace=.31)
    fig.text(.045,.912,"Where did the prediction savings come from?",color=ink,size=19,weight="bold")
    fig.text(.045,.851,"Cumulative raw bits saved per byte on nine familiar streams. Each step keeps the changes from the preceding step.",
             color=grey,size=11)
    for ax in (left,right):
        ax.set_axisbelow(True)
        ax.grid(axis="y",color=light)
        ax.tick_params(length=0,pad=7,labelsize=10,labelcolor=grey)
        for spine in ax.spines.values():
            spine.set_visible(False)
        ax.set_xlim(-.54,2.54)
        ax.set_xticks([0,1,2],["25 bytes","100 bytes","200 bytes"])
        ax.axhline(0,lw=1,color=grey)
    left.set_title("Savings over phase counts",color=ink,fontsize=13,loc="left",pad=19,weight="bold")
    left.set_ylabel("Bits per byte",color=grey,labelpad=8)
    left.set_ylim(0,.82)
    totals = np.zeros(3)
    for row,color,label in zip(savings,colors,("Ordered history","Private switching","Foreign prior"),strict=True):
        left.bar(range(3),row,bottom=totals,width=.52,label=label,color=color)
        totals += row
    for j,v in enumerate(totals):
        left.text(j,v+.023,f"{v:.3f}",ha="center",weight="bold",color=ink,fontsize=11)
    left.legend(frameon=False,fontsize=9.5,bbox_to_anchor=(-.01,1.01),loc="upper left",labelcolor=ink)
    right.set_title("Savings from the foreign prior alone",color=ink,fontsize=13,loc="left",pad=19,weight="bold")
    right.set_ylabel("Bits per byte",color=grey,labelpad=6)
    right.set_ylim(0,.04)
    right.set_yticks([0,.01,.02,.03,.04],["0","0.01","0.02","0.03","0.04"])
    right.errorbar(range(3),savings[2],yerr=np.abs(ci.T-savings[2]),fmt="o",capsize=6,
                   color=colors[2],ms=8,elinewidth=2,capthick=1.8)
    for j,v in enumerate(savings[2]):
        right.text(j,ci[j,1]+.0025,f"{v:.4f}",ha="center",color=colors[2],weight="bold",fontsize=11)
    fig.text(.045,.142,"Each method predicts from earlier bits only. Transfer changes the starting weights of the same 25 switching rules.",
             color=ink,size=10.5)
    fig.text(.045,.088,"The right panel uses a finer scale. Whiskers show descriptive 95% t intervals over eight donor panels, each used twice in 16 seeds.",
             color=grey,size=10)
    fig.savefig(DEST/"steps.png",dpi=130,metadata={"Software":"Matplotlib"})
    plt.close(fig)


if __name__=="__main__":
    main()
