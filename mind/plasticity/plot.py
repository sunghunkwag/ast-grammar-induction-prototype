"""Show adjacent savings and sensitivity to omitting each destination."""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np


def main():
    root = Path(__file__).parent
    history = json.loads((root/"results/history.json").read_text())["summary"]["fixed"]
    pointer = json.loads((root.parent/"cursor/results/summary.json").read_text())["history"]
    data = [("Learning rates",history,"gains"),("Copy reliability",pointer,"adjacent")]
    fig, axes = plt.subplots(2,1,figsize=(9,4.8),sharex=True,facecolor="white")
    fig.subplots_adjust(left=.26,right=.94,bottom=.21,top=.76,hspace=.52)
    ink = "#182c41"
    fig.text(.045,.905,"More donor history did not sustain improvement",size=17,
             weight="bold",color=ink)
    fig.text(.045,.84,"Change in mean prediction cost on nine familiar streams. Positive values mean savings.",
             color=ink,size=10)
    for ax,(name,row,field) in zip(axes,data,strict=True):
        v,lo,hi = [1000*np.asarray(row[k][:3]) for k in (field,"omit_min","omit_max")]
        ax.set_title(name,loc="left",x=-.313,color=ink,size=11,weight="bold",pad=5)
        ax.set_yticks([2,1,0],["Round 1 → 2","Round 2 → 3","Round 3 → 4"])
        ax.set_xlim(-41,15)
        ax.set_ylim(-.5,2.5)
        ax.set_xticks([-40,-30,-20,-10,0,10])
        ax.grid(axis="x",color="#e0e5eb",linewidth=.7)
        ax.tick_params(labelsize=9,length=0,colors=ink,pad=7)
        ax.axvline(0,color=ink,lw=1)
        for y,mid,left,right in zip([2,1,0],v,lo,hi,strict=True):
            color = "#087666" if mid>0 else "#b54722"
            ax.plot([left,right],[y,y],lw=2,color=color,solid_capstyle="round")
            ax.plot(mid,y,"o",ms=7,color=color,mec="white",mew=.8)
            ax.text(right+.95,y,f"{mid:+.2f}",va="center",size=9,color=color,weight="bold")
        for side in ax.spines.values():
            side.set_visible(False)
    fig.text(.60,.087,"Savings in thousandths of a bit per byte",ha="center",size=10,color=ink)
    fig.text(.045,.025,"Lines show the range after dropping one home at a time. Each point averages the 25, 100 and 200 byte prefixes.",
             size=8.6,color=ink)
    fig.savefig(root/"results/rounds.png",dpi=150,metadata={"Software":"Matplotlib"})
    plt.close(fig)


if __name__=="__main__":
    main()
