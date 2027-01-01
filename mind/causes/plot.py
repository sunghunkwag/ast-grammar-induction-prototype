"""Reproduce the transfer chart using only public receipts and price archives."""

from hashlib import sha256
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
import numpy as np

from causes import contrast as c


DEST = Path(__file__).with_name("results")
PAIRS = ((c.MIXTURE,c.STAGE), (c.JOINT,c.STAGE),
         (c.MIXTURE,c.MATCHED), (c.MIXTURE,c.THRESHOLD))
INK, MUTED, GRID = "#142F43", "#495F71", "#D9E2E8"
TEAL, RUST = "#006D70", "#A64425"


def effects():
    summary = json.loads((DEST/"summary.json").read_text())
    extra = json.loads((DEST/"objectives.json").read_text())
    for filename,digest in (("paths.npz",summary["evidence"]["paths.npz"]),
                            ("objectives.npz",extra["sha256"])):
        if sha256((DEST/filename).read_bytes()).hexdigest()!=digest:
            raise ValueError(f"Changed evidence in {filename}")
    with (np.load(DEST/"paths.npz",allow_pickle=False) as primary,
          np.load(DEST/"objectives.npz",allow_pickle=False) as supplement):
        _,costs,_ = c._controls(primary,supplement)
        query = costs[:,:,1]
        # Stage is the original Growth rule. Each donor panel occurs twice.
        repeated = primary["costs"][:,:,1,summary["labels"].index("growth")]
        for block in np.split(repeated,2):
            np.testing.assert_array_equal(block.swapaxes(0,1),query[:,:,c.STAGE])
    windows = []
    for name,control in (("threshold",c.THRESHOLD),("one",c.NEVER)):
        delta = query[:,:,control]-query[:,:,c.STAGE]
        rates = np.diff(delta,axis=2,prepend=0.)/[25,75,100]
        estimates = [c.panel(x) for x in rates.transpose(2,0,1)]
        archived = [[r["seed"]["mean"],r["panel"]["lower"],r["panel"]["upper"]]
                    for r in summary["windows"][name]]
        np.testing.assert_allclose(estimates,archived,rtol=0,atol=1e-12)
        windows.append(estimates)
    whole = [c.panel((query[:,:,j,2]-query[:,:,i,2])/200) for i,j in PAIRS]
    return windows,whole


def point(ax,y,estimate,color,marker):
    mean,lo,hi = estimate
    ax.errorbar(mean,y,xerr=[[mean-lo],[hi-mean]],fmt=marker,color=color,
                elinewidth=2.2,capthick=1.5,capsize=4,ms=7,zorder=3)
    label = "≈0.000" if abs(mean)<.0005 else f"{mean:+.3f}".replace("-","−")
    ax.text(1.24,y,label,transform=ax.get_yaxis_transform(),ha="right",va="center",
            color=color,size=11,weight="bold")


def main():
    windows,whole = effects()
    plt.rcdefaults()
    fig = plt.figure(figsize=(13.5,6.2),facecolor="white")
    a = fig.add_axes([.124,.225,.235,.405])
    b = fig.add_axes([.674,.225,.235,.405])
    fig.text(.04,.902,"A better fit still lagged the private threshold",color=INK,weight="bold",size=21)
    fig.text(.04,.837,"Stage (Growth) learns when to add a second cause. Mixture fits the same decision rule to the loss of the online predictor.",
             color=MUTED,size=11.6)
    fig.add_artist(Line2D([.04,.96],[.786,.786],transform=fig.transFigure,color=GRID,lw=1.2))
    fig.text(.04,.715,"Stage across query windows",color=INK,weight="bold",size=14)
    fig.text(.495,.715,"Alternative fits over all 200 bytes",color=INK,weight="bold",size=14)
    fig.text(.495,.657,"Positive savings favor the first method.",color=MUTED,size=10.8)
    for ax in (a,b):
        ax.set_xlim(-.093,.073)
        ax.set_xticks([-.08,-.04,0,.04],["−0.08","−0.04","0","+0.04"])
        ax.tick_params(length=0,labelsize=10.5,pad=8,labelcolor=MUTED)
        ax.set_axisbelow(True)
        ax.grid(axis="x",color=GRID,lw=.9)
        ax.axvline(0,color=MUTED,lw=1.25)
        for spine in ax.spines.values():
            spine.set_visible(False)
    a.set_yticks([2,1,0],["Bytes 1–25","26–100","101–200"])
    a.set_ylim(-.52,2.52)
    legend = []
    for rates,offset,label,color,marker in zip(windows,(.185,-.185),("vs Threshold","vs One cause"),
                                               (RUST,TEAL),("D","o"),strict=True):
        legend.append(Line2D([],[],ls="",color=color,marker=marker,ms=7,label=label))
        for i,rate in enumerate(rates):
            point(a,2-i+offset,rate,color,marker)
    fig.legend(handles=legend,ncol=2,loc="center left",bbox_to_anchor=(.04,.667),
               frameon=False,borderaxespad=0,borderpad=0,labelcolor=MUTED,fontsize=10.8,
               handlelength=1.1,handletextpad=.45,columnspacing=1.6)
    b.set_yticks([3,2,1,0],[f"{c.NAMES[i]} vs {c.NAMES[j]}" for i,j in PAIRS])
    b.set_ylim(-.5,3.5)
    for k,((_,control),estimate) in enumerate(zip(PAIRS,whole,strict=True)):
        color,marker = (RUST,"D") if control==c.THRESHOLD else ("#355881","o")
        point(b,3-k,estimate,color,marker)
    fig.text(.04,.098,"Mean query savings in bits per byte",color=INK,weight="bold",size=11)
    fig.text(.04,.046,"Whiskers show descriptive 95% t intervals over eight paired donor panels. Each panel averages the same nine familiar streams.",
             color=MUTED,size=10.5)
    fig.savefig(DEST/"transfer.png",dpi=135,metadata={"Software":"Matplotlib"})
    plt.close(fig)


if __name__=="__main__":
    main()
