"""Optional summary plot of the verified numeric study. Requires matplotlib."""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FormatStrFormatter

ROOT = Path(__file__).parent / "results"
INK, SLATE, GRID = "#12273b", "#526578", "#dfe6e9"
GREEN, BLUE, ORANGE = "#007768", "#385c98", "#b1522e"


def draw():
    data = json.loads((ROOT/"study.json").read_text())
    plt.rcParams.update({"font.family":"DejaVu Sans","font.size":10,"text.color":INK,
                         "axes.labelcolor":SLATE,"xtick.color":SLATE,"ytick.color":SLATE,
                         "axes.spines.top":False,"axes.spines.right":False,"axes.spines.left":False,
                         "axes.spines.bottom":False,"axes.axisbelow":True})
    fig = plt.figure(figsize=(12,5.7),facecolor="white")
    fig.text(.055,.926,"A better starting point for new learners",size=20,weight="bold")
    fig.text(.055,.861,"Six public development streams    /    16 matched seeds    /    Four donor generations",
             color=SLATE,size=11)
    a,b = fig.add_axes([.088,.24,.346,.445]),fig.add_axes([.674,.24,.284,.445])
    fig.text(.055,.752,"How quickly did newcomers learn?",weight="bold",size=13)
    fig.text(.55,.752,"Did learning accelerate?",weight="bold",size=13)
    for key,label,color in [("joint","Prior trust",BLUE),("recent","Latest donor",ORANGE),
                            ("pool","Pooled donors",GREEN)]:
        series = [v["arms"][key]["learning_cost"] for v in data["generations"].values()]
        a.plot(range(1,5),series,marker="o",ms=6,lw=2.3,color=color)
        a.annotate(label,(1,series[0]),xytext=(2,15),textcoords="offset points",
                   color=color,size=10,weight="bold")
        a.annotate(f"{series[-1]:.3f}",(4,series[-1]),xytext=(8,-3),textcoords="offset points",
                   color=color,weight="bold")
    a.set(xticks=[1,2,3,4],ylim=(6.70,7.275),xlim=(.88,4.61),xlabel="Generation",
          ylabel="Learning cost  ·  bits per byte")
    a.yaxis.set_major_formatter(FormatStrFormatter("%.1f"))
    a.grid(axis="y",color=GRID)
    a.tick_params(length=0,pad=6)
    b.axvline(0,color=SLATE,ls="--",lw=1)
    b.grid(axis="x",color=GRID)
    savings = data["learning"]["pool"]["savings"]
    for i,key in enumerate(("1->2","2->3","3->4","1->4")):
        v = savings[key]
        b.errorbar(v["mean"],3-i,xerr=v["upper"]-v["mean"],fmt="o",ms=7,
                   lw=2,capsize=4,color=GREEN if i<3 else INK)
        b.text(v["mean"],3-i+.24,f'{v["mean"]:+.4f}',ha="center",size=9,weight="bold",bbox={"facecolor":"white","edgecolor":"none","pad":.5})
    b.set(ylim=(-.5,3.67),yticks=range(4),yticklabels=["1 → 4 overall","3 → 4","2 → 3","1 → 2"],
          xlim=(-.061,.061),xticks=[-.05,0,.05],xlabel="Pooled savings  ·  positive is better")
    b.tick_params(length=0,pad=7)
    b.axhline(.53,color=GRID,lw=1)
    fig.text(.055,.093,"Lower cost means faster learning. Each point averages prediction costs at 25, 100 and 200 bytes.",color=SLATE,size=10)
    fig.text(.055,.046,"All three adjacent 95% paired intervals include zero. No pooled seed met the three-gain rule.",color=INK,size=10,weight="bold")
    fig.savefig(ROOT/"learning.png",dpi=150,metadata={"Software":"Intelligence Research Project"})
    plt.close(fig)


if __name__=="__main__":
    draw()
