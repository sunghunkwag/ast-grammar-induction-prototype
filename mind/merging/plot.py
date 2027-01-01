"""Draw the registered home history and the same fits over the final 100 bytes."""
from hashlib import sha256
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FormatStrFormatter
import numpy as np


DEST = Path(__file__).with_name("results")
INK, TEXT, GRID = "#112E44", "#476278", "#DAE3E9"
LEARNED, PRIVATE, LOCAL = "#145DA0", "#007567", "#B3451C"


def rates():
    """Rebuild the rates from costs and verify the independently replayed control."""
    receipt = json.loads((DEST/"veto.json").read_text())
    for name in ("summary.json","paths.npz","veto.npz"):
        digest = sha256((DEST/name).read_bytes()).hexdigest()
        expected = receipt["sha256"] if name=="veto.npz" else receipt["files"]["merging/results/"+name]
        if digest!=expected:
            raise ValueError(f"Changed evidence in {name}")
    doc = json.loads((DEST/"summary.json").read_text())
    with np.load(DEST/"paths.npz",allow_pickle=False) as a, np.load(DEST/"veto.npz",allow_pickle=False) as b:
        rounds = a["trace"][np.arange(9)[:,None],1,a["grown_masks"]]
        controls = [doc["labels"].index(k) for k in ("validation","local_merge")]
        refs = np.take(a["costs"][:,:,1],controls,axis=2)
        if not np.all(refs==refs[:1]) or not np.array_equal(refs[0,:,0,2],b["costs"][:,2].astype(float)/2**49):
            raise ValueError("Control prices do not match the replay")
        costs = np.concatenate((rounds,refs[0]),axis=1)
    means = (costs/[25,100,200]).mean(axis=2).mean(axis=0)
    late = ((costs[:,:,2]-costs[:,:,1])/100).mean(axis=0)
    if not np.allclose(means,np.take(doc["history"]["means"],[0,1,2,3,6,8]),rtol=0,atol=1e-12):
        raise ValueError("Mean prefix losses changed")
    return means,late


def panel(ax,loss,ticks,title,caption):
    ax.set(xlim=(.63,4.37),ylim=(ticks[0]-.001,ticks[-1]+.001),xticks=range(1,5),yticks=ticks)
    ax.yaxis.set_major_formatter(FormatStrFormatter("%.3f"))
    ax.tick_params(colors=TEXT,length=0,pad=8,labelsize=10.5)
    ax.spines[:].set_visible(False)
    ax.grid(axis="y",linewidth=.8,color=GRID)
    ax.text(0,1.21,title,transform=ax.transAxes,color=INK,fontsize=15,weight="bold")
    ax.text(0,1.095,caption,transform=ax.transAxes,color=TEXT,fontsize=11)
    ax.set_xlabel("History round",labelpad=7,fontsize=11,color=TEXT)
    # Stagger the reference dashes because the two means nearly coincide.
    for i,(name,color) in enumerate((("Private validation",PRIVATE),("Historical local",LOCAL))):
        value = loss[4+i]
        ax.axhline(value,color=color,lw=2,ls=(6*i,(5,7)))
        y = -.30-.11*i
        ax.plot([0,.105],[y,y],transform=ax.transAxes,clip_on=False,color=color,lw=2,ls=(0,(5,7)))
        ax.text(.135,y,name,transform=ax.transAxes,va="center",color=color,weight="bold",fontsize=11)
        ax.text(1,y,f"{value:.5f}",transform=ax.transAxes,va="center",ha="right",
                color=color,weight="bold",fontsize=11)
    ax.plot(range(1,5),loss[:4],color=LEARNED,lw=2.6,marker="o",ms=9,mec="white",mew=1.4)
    for k,value in enumerate(loss[:4],1):
        ax.annotate(f"{value:.5f}",(k,value),xytext=(0,15 if k==2 else 11),textcoords="offset points",
                    ha="center",color=LEARNED,weight="bold",fontsize=10.5)


def main():
    avg,late = rates()
    fig = plt.figure(figsize=(14,7.7),facecolor="white")
    fig.text(.041,.922,"Average loss fell three times but stayed above both private controls",
             fontsize=21.5,weight="bold",color=INK)
    fig.text(.042,.86,"The blue line shows the transferred merge rule. Loss is measured in bits per byte. Lower is better.",
             color=TEXT,fontsize=13)
    panel(fig.add_axes([.096,.355,.374,.378]),avg,[5.404,5.408,5.412,5.416,5.420],
          "Mean across query prefixes","The third gain was smaller than either earlier gain.")
    panel(fig.add_axes([.58,.355,.374,.378]),late,[5.080,5.084,5.088,5.092,5.096],
          "Final 100 query bytes","Late loss rose in round four.")
    fig.text(.042,.102,"Each round adds 256 earlier bytes per donor. The same nine home queries are scored in all four rounds.",
             fontsize=11.5,color=TEXT)
    fig.text(.042,.054,"The left panel gives equal weight to the 25, 100 and 200-byte prefixes. Both panels use the same vertical scale with different ranges.",
             fontsize=11.5,color=TEXT)
    fig.savefig(DEST/"curve.png",dpi=128,metadata={"Software":"Matplotlib"})
    plt.close(fig)


if __name__=="__main__":
    main()
