"""Decompose the extra raw cost of choosing a single foreign program."""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from innovation.report import HOMES


def main():
    root = Path(__file__).parent/"results"
    receipt = json.loads((root/"sources.json").read_text())
    rows = np.array(receipt["summary"]["endpoint"])
    remaining = rows[:,5]-rows[:,6]
    choice = rows[:,3]-rows[:,5]
    if not (np.all(remaining>0) and np.all(choice>=0)):
        raise ValueError("Chart interpretation changed")
    fig,ax = plt.subplots(figsize=(9.1,5.7),facecolor="white")
    fig.subplots_adjust(left=.19,right=.94,top=.75,bottom=.19)
    ink = "#192f43"
    fig.text(.045,.915,"Choosing a better donor closes little of the gap",size=17,
             color=ink,weight="bold")
    fig.text(.045,.85,"Extra bits per byte over the tree fitted on the destination’s own history. Smaller is better.",
             color=ink,size=10.2)
    y = np.arange(9)
    ax.barh(y,remaining,height=.55,color="#236381",label="Cost remaining with perfect donor choice",zorder=3)
    ax.barh(y,choice,left=remaining,height=.55,color="#db7c2e",label="Cost of imperfect selection",zorder=3)
    ax.set_yticks(y,HOMES)
    ax.invert_yaxis()
    ax.margins(y=.02)
    ax.set_xlim(0,(remaining+choice).max()*1.15)
    ax.grid(axis="x",color="#e2e7ec",linewidth=.7)
    ax.tick_params(length=0,labelsize=9.4,colors=ink,pad=6)
    for i,v in enumerate(remaining+choice):
        ax.text(v+.012,i,f"{v:.3f}",va="center",color=ink,size=9)
    for edge in ax.spines.values():
        edge.set_visible(False)
    ax.legend(loc="lower left",bbox_to_anchor=(-.2,1.01),frameon=False,ncol=2,
              labelcolor=ink,fontsize=9.6,handlelength=1.3)
    fig.text(.045,.077,"All trees used 1,024 historical bytes. The selection rule used 200 earlier local bytes to choose among eight donors.",
             color=ink,size=8.9)
    fig.text(.045,.029,"Each bar uses a 200-byte query from a familiar home. Perfect donor choice uses hindsight and is diagnostic only.",
             color=ink,size=8.9)
    fig.savefig(root/"donors.png",dpi=144,metadata={"Software":"Matplotlib"})
    plt.close(fig)


if __name__=="__main__":
    main()
