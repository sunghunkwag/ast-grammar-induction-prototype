"""Plot the fixed removal experiment from the verified contrast receipt."""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from innovation.report import HOMES


def main():
    dest = Path(__file__).parent/"results"
    data = json.loads((dest/"alignment.json").read_text())["results"]
    loss = np.asarray(data["excess"])[2]
    refit = data["contrasts"][2][2]
    homes = np.array(refit["homes"])
    gap = loss[0]-loss[1:].mean()
    if not np.allclose([gap,homes.mean()],refit["mean"],rtol=0,atol=1e-10):
        raise ValueError("Contrast mismatch")
    navy,grey,teal,warm,light = "#132e44","#4b6174","#11736c","#b34422","#dae4ea"
    fig,(left,right) = plt.subplots(1,2,figsize=(12,6.65),gridspec_kw={"width_ratios":[1,1]})
    fig.subplots_adjust(left=.09,right=.928,bottom=.25,top=.746,wspace=.52)
    fig.text(.043,.917,"Which lag exclusions hurt prediction most?",size=19,
             weight="bold",color=navy)
    fig.text(.043,.86,"Eight matched exclusions, each followed by refitting. Loss after 200 bytes in bits per byte.",
             color=grey,size=12)
    for ax,title in ((left,"Cost of each exclusion"),(right,"Extra cost of removing multiples of eight")):
        ax.set_title(title,loc="left",pad=15,color=navy,fontsize=12,weight="bold")
        ax.tick_params(length=0,pad=6,labelsize=10,labelcolor=grey)
        ax.set_axisbelow(True)
        for spine in ax.spines.values():
            spine.set_visible(False)
    left.grid(axis="y",color=light)
    left.axhline(0,color=navy,lw=1)
    left.bar(np.arange(8),loss,color=[warm]+[teal]*7,width=.72)
    left.set_xticks(range(8))
    left.set_xlabel("Remainder of excluded lag divided by 8",labelpad=9,color=grey)
    left.set_ylabel("Loss above the full ranking",color=grey,labelpad=8)
    left.set_ylim(-.13,1.30)
    for i,x in enumerate(loss):
        if abs(x)<.01:
            continue
        left.text(i,x+(.034 if x>=0 else -.033),f"{x:.3f}".replace("-","−"),
                  color=warm if i==0 else navy,fontsize=9,weight="bold" if i==0 else "normal",
                  ha="center",va="bottom" if x>=0 else "top")
    left.text(.22,.79,"Group 0 removes lags\n8, 16, 24, …, 64.",transform=left.transAxes,
              color=warm,size=11,weight="bold",va="top")
    right.grid(axis="x",color=light)
    right.set_xlim(0,3.35)
    right.set_xticks([0,1,2,3])
    right.set_xlabel("Loss above the other seven exclusions’ mean",labelpad=9,color=grey)
    y = np.arange(10)
    right.set_yticks(y,(*HOMES,"Mean"))
    right.invert_yaxis()
    right.axhspan(8.5,9.5,color="#f8ede8")
    right.set_ylim(9.6,-.5)
    for i,x in enumerate([*homes,gap]):
        color = teal if i<9 else warm
        right.hlines(i,0,x,color=color,lw=2)
        right.scatter(x,i,color=color,s=38,marker="D" if i==9 else "o",zorder=3)
        right.text(x+.1,i,f"{x:.3f}",ha="left",va="center",color=navy,size=9.5,
                   weight="bold" if i==9 else "normal")
    lo,hi = (refit["panel"][k] for k in ("lower","upper"))
    fig.text(.043,.094,f"Mean excess over the seven other exclusions was {gap:.3f} bits per byte. The paired 95% interval across eight donor panels was [{lo:.3f}, {hi:.3f}].",
             size=10,color=navy)
    fig.text(.043,.053,"These 16 seeds repeat the same nine homes. Encoding and genuine periodicity can both create this pattern.",
             size=10,color=grey)
    fig.savefig(dest/"alignment.png",dpi=128,metadata={"Software":"Matplotlib"})
    plt.close(fig)


if __name__=="__main__":
    main()
