"""Show paired raw savings by destination for each memory intervention."""
from hashlib import sha256
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
import numpy as np

from hiring.controls import check
from innovation.report import HOMES

DEST = Path(__file__).with_name("results")
ARM = (266,265,259,264,261)
LABELS = ("No prior\nsurprise","No direct\nmomentum","Scrambled\ngradients",
          "Memory off\nat deployment","Retrained\nwithout memory")


def paired(cost):
    check(cost.shape==(16,9,2,268,3) and np.isfinite(cost).all(),"Price inventory")
    prices = cost[:,:,1,:,-1]
    d = (prices[:,:,ARM]-prices[:,:,258,None])/200
    check(np.array_equal(d[:8],d[8:]),"Unpaired panels")
    return d[:8].mean(axis=0)


def read():
    path = DEST/"paths.npz"
    doc = json.loads((DEST/"summary.json").read_text())
    check(sha256(path.read_bytes()).hexdigest()==doc["evidence"]["paths.npz"],"Archive drift")
    with np.load(path,allow_pickle=False) as p:
        v = paired(p["costs"])
    for j,col in enumerate(ARM):
        windows = doc["windows"][doc["labels"][col]]
        reconstructed = np.array([w["homes"] for w in windows]).T@[.125,.375,.5]
        check(np.allclose(reconstructed,v[:,j],atol=1e-12,rtol=0),"Price increment drift")
    return v


def plot(x):
    ink,muted = "#132e43","#42596b"
    fig = plt.figure(figsize=(11.8,8),facecolor="white")
    fig.text(.055,.92,"Which parts of memory helped?",weight="bold",fontsize=23,color=ink)
    fig.text(.055,.864,"Bits saved per byte by the full update against each control, over 200 bytes.",
             color=muted,fontsize=13)
    fig.text(.055,.813,"Positive favors the full update",color="#006658",weight="bold",fontsize=11)
    fig.text(.435,.813,"Negative favors the control",color="#a13a20",weight="bold",fontsize=11)
    data = np.vstack((x,x.mean(axis=0)))
    ax = fig.add_axes([.203,.199,.751,.516])
    cmap = LinearSegmentedColormap.from_list("effect",["#a13a20","#f5f6f8","#006658"])
    bound = max(.001,np.max(np.abs(data)))
    ax.imshow(data,vmin=-bound,vmax=bound,cmap=cmap,aspect="auto")
    ax.set_xticks(np.arange(5),LABELS)
    ax.set_yticks(np.arange(10),list(HOMES)+["Mean"])
    ax.xaxis.tick_top()
    ax.tick_params(length=0,pad=9,colors=ink,labelsize=11)
    ax.get_yticklabels()[-1].set_weight("bold")
    for spine in ax.spines.values():
        spine.set_visible(False)
    for y in np.arange(.5,9.5):
        ax.axhline(y,color="white",lw=4 if y==8.5 else 1)
    for col in np.arange(.5,4.5):
        ax.axvline(col,color="white",lw=2)
    for (i,j),v in np.ndenumerate(data):
        text = f"{v:+.4f}".replace("-","−") if abs(v)>=.00005 else "0.0000"
        ax.text(j,i,text,va="center",ha="center",color="white" if abs(v)>.575*bound else ink,
                fontsize=11,weight="bold" if i==9 else "normal",fontfamily="DejaVu Sans Mono")
    for j,n in enumerate((x>0).sum(axis=0)):
        ax.text(j,10.1,f"{n} of 9",va="center",ha="center",fontsize=11,color=ink,weight="bold")
    fig.text(.191,.168,"Homes improved",ha="right",va="center",color=ink,fontsize=11,weight="bold")
    fig.text(.055,.092,"Each row averages eight historical panels. The first four controls change only how private memory is used.",
             color=muted,fontsize=10.5)
    fig.text(.055,.055,"The last control was trained separately without memory. These are exploratory comparisons on familiar domains.",
             color=muted,fontsize=10.5)
    fig.savefig(DEST/"effects.png",dpi=125,metadata={"Software":"Matplotlib"})
    plt.close(fig)


if __name__=="__main__":
    plot(read())
