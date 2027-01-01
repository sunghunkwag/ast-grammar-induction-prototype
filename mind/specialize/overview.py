"""Render the four registered decisions and the separate history intervention."""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter

ROOT=Path(__file__).resolve().parents[1]
INK="#182F43"
NOTE="#435D70"
TEAL="#117B75"
RED="#A34026"
PALE="#E3EAEF"


def read(study,receipt="summary"):
    return json.loads((ROOT/study/"results"/(receipt+".json")).read_text())


def main():
    data=[read(k) for k in ("specialize","graft","neighborhood","coalition")]
    labels=["Whole-bank tree","Individual neurons","Private retrieval","Source subsets"]
    fig=plt.figure(figsize=(11.6,5.5),facecolor="white")
    fig.text(.045,.903,"Shared knowledge and private specialization",color=INK,
             fontsize=19,weight="bold")
    fig.text(.045,.84,"Nine familiar streams   /   16 paired native seeds   /   Exploratory tests only",
             fontsize=11,color=NOTE)
    a=fig.add_axes([.205,.275,.335,.36])
    b=fig.add_axes([.665,.275,.285,.36])
    for ax in (a,b):
        for edge in ax.spines.values():
            edge.set_visible(False)
        ax.tick_params(length=0,labelsize=10,colors=NOTE,pad=8)
        ax.set_axisbelow(True)
    fig.text(.045,.704,"Charged savings with hindsight",fontsize=13,color=INK,weight="bold")
    fig.text(.61,.704,"Effect of later experience",fontsize=13,color=INK,weight="bold")
    a.grid(axis="x",color=PALE)
    a.axvline(2,color=RED,ls="--",lw=1.5)
    a.text(2,3.51,"2% cutoff",color=RED,ha="center",fontsize=10)
    for i,d in enumerate(data):
        y=3-i
        pct=d["pooled"]["opportunity_pct"]
        ci=d["paired_95"]["opportunity_pct"]
        a.barh(y,pct,.50,color=TEAL)
        a.plot([ci["lower"],ci["upper"]],[y,y],color=INK,lw=1.6,marker="|",ms=7)
        a.text(ci["upper"]+.07,y,f"{pct:.3f}%",va="center",fontsize=10.5,color=INK)
    a.set(xlim=(0,2.16),ylim=(-.52,3.52),xticks=[0,.5,1,1.5,2],yticks=range(4),
          yticklabels=labels[::-1])
    a.xaxis.set_major_formatter(PercentFormatter(100,decimals=1))
    y=read("neighborhood","history")["scores"]["fixed"]["average"]
    b.grid(axis="y",color=PALE)
    b.plot([1,2,3,4],y,color=TEAL,marker="o",ms=8,lw=2.2)
    b.set(xlim=(.76,4.32),ylim=(6.011,6.068),xticks=[1,2,3,4],xticklabels=["G1","G2","G3","G4"],
          yticks=[6.02,6.04,6.06])
    for i,v in enumerate(y,1):
        b.text(i,v+(-.006 if i==1 else .004),f"{v:.4f}",ha="center",color=INK,fontsize=10)
    fig.text(.045,.12,"Bars show additional savings over each study’s own reference.",fontsize=9.6,color=NOTE)
    fig.text(.045,.071,"Intervals reflect seed variation on fixed fragments.",fontsize=9.6,color=NOTE)
    fig.text(.61,.12,"Mean bits per byte at 25, 100 and 200 bytes.",fontsize=9.6,color=NOTE)
    fig.text(.61,.071,"One distinct distance trajectory. Lower is better.",fontsize=9.6,color=NOTE)
    fig.savefig(ROOT/"specialize"/"overview.png",dpi=140)
    plt.close(fig)


if __name__=="__main__":
    main()
