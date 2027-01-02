"""Show how the retrospective savings ceiling changes with the allowed switch count."""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter
import numpy as np

from compare import digest
from hiring.controls import check
from ridge import switches
from specialize.score import CHARGE

ROOT = Path("ridge/results")
INK,BLUE,RED,GREY = "#102C42","#1461A3","#A73F1E","#4C6779"


def data():
    meta = json.loads((ROOT/"switches.json").read_text())
    check(meta["files"]==switches.pin() and digest(ROOT/"switches.npz")==meta["sha256"],
          "Switch input drift")
    with np.load(ROOT/"paths.npz",allow_pickle=False) as a, \
            np.load(ROOT/"switches.npz",allow_pickle=False) as s, \
            np.load(ROOT/"diagnostic.npz",allow_pickle=False) as x:
        bound,_,rows = switches.evaluate(s["curves"],a,x)
        bits = a["costs"][:,:,1,:,2]
    # Plot each integer cap. Check against the exact rational threshold
    # and the registered reporting grid before rendering.
    floor = bound/switches.S*219/220-.038
    benefit = np.maximum(0,bits[:,:,:233].min(axis=2)[:,:,None]-floor).sum(axis=0)
    charge = (bits[:,:,0]+CHARGE).sum(axis=0)
    values = [100*benefit.sum(axis=0)/charge.sum()]
    values.extend(100*(benefit.sum(axis=0)-benefit)/(charge.sum()-charge)[:,None])
    for v,r in zip(values,rows,strict=True):
        first = np.flatnonzero(v>=2)
        check(np.allclose(v[list(switches.CAPS)],list(map(float,r["curve"])),atol=1.e-10,rtol=0)
              and len(first) and first[0]==r["k"] and np.all(np.diff(v)>=-1e-12),"Curve mismatch")
    return np.stack(values),rows[0]["k"]


def draw(v,k):
    y = v[0]
    x = np.arange(len(y))
    fig = plt.figure(figsize=(12.6,6.8),facecolor="white")
    fig.text(.07,.908,"How often would the setting need to change?",fontsize=21,
             color=INK,weight="bold")
    fig.text(.071,.848,"Hindsight ceiling on charged savings across nine previously scored queries",
             fontsize=13,color=GREY)
    ax = fig.add_axes([.09,.25,.85,.53])
    ax.fill_between(x,v[1:].min(axis=0),v[1:].max(axis=0),color="#DBEAF6",
                    label="Range after omitting any one domain")
    ax.plot(x,y,color=BLUE,lw=2.8,label="All domains")
    ax.axhline(2,ls="--",lw=1.5,color=RED)
    ax.text(len(y)-2,1.935,"2% threshold",ha="right",va="top",fontsize=11,color=RED)
    ax.vlines(k,0,y[k],lw=1.1,color=BLUE,linestyles=":")
    ax.scatter([k],[y[k]],color=BLUE,edgecolor="white",lw=1.3,s=85,zorder=3)
    ax.annotate(f"Ceiling crosses 2% at {k} switches",xy=(k,y[k]-.06),xytext=(k+86,1.36),
                fontsize=12,weight="bold",color=BLUE,arrowprops=dict(arrowstyle="-",color=BLUE))
    ax.annotate(f"Ceiling  {y[-1]:.3f}%",xy=(x[-1],y[-1]),xytext=(-5,26),
                textcoords="offset points",ha="right",va="bottom",color=BLUE,weight="bold",fontsize=11)
    ax.set_xlim(0,len(y)-1)
    ax.set_ylim(0,3.05)
    ax.set_xticks([0,200,400,600,800,1000,1200,1400,1598])
    ax.yaxis.set_major_formatter(PercentFormatter(xmax=100,decimals=1))
    ax.tick_params(axis="both",colors=GREY,length=0,pad=8,labelsize=11)
    for spine in ax.spines.values():
        spine.set_visible(False)
    ax.set_axisbelow(True)
    ax.grid(axis="y",color="#DEE6EC")
    ax.set_xlabel("Allowed switches per 1,600-bit query at each width",labelpad=10,color=INK,fontsize=12)
    handles,labels = ax.get_legend_handles_labels()
    ax.legend(handles[::-1],labels[::-1],loc="lower right",frameon=False,labelcolor=INK,fontsize=11)
    fig.text(.071,.077,"Each choice sees the answer. The calculation grants the best width and free fallback.",
             fontsize=11,color=GREY)
    fig.text(.071,.039,"The observed transfer rule saved 0%. The shaded range measures sensitivity to the domains included.",
             fontsize=11,color=GREY)
    fig.savefig(ROOT/"switches.png",dpi=120,metadata={"Software":"Matplotlib"})
    plt.close(fig)


if __name__=="__main__":
    draw(*data())
