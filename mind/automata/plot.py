"""Plot only the archived matched window comparisons and panel intervals."""
import json
from math import fsum, isclose
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt


DEST = Path(__file__).parent/"results"
ROWS = (("pooling","private","Transferred pooling vs private pooling","#146f6c"),
        ("automata","private","Transferred program prior vs private prior","#245e9e"),
        ("automata","beta","Transferred program prior vs simple Beta counts","#9d4b18"))
WINDOWS = ("First 25 bytes","Next 75 bytes","Last 100 bytes","All 200 bytes")


def main():
    results = json.loads((DEST/"windows.json").read_text())["results"]
    ink,muted = "#182d43","#455a6c"
    fig,ax = plt.subplots(figsize=(11.2,7.8),facecolor="white")
    fig.subplots_adjust(left=.218,right=.695,top=.805,bottom=.176)
    fig.text(.045,.925,"How much does transfer save as local evidence grows?",
             fontsize=18,weight="bold",color=ink)
    fig.text(.045,.873,"Paired raw loss savings in bits per byte. Positive values favor the transferred rule.",
             fontsize=11,color=muted)
    fig.text(.945,.818,"Mean     [95% panel interval]",ha="right",fontsize=10,weight="bold",color=ink)
    ax.set_xlim(-.25,.35)
    ax.set_ylim(15.65,-.58)
    ax.set_xticks([-.2,-.1,0,.1,.2,.3],["−0.2","−0.1","0","+0.1","+0.2","+0.3"])
    ax.set_yticks([])
    ax.tick_params(axis="x",length=0,pad=7,labelsize=10,labelcolor=muted)
    for spine in ax.spines.values():
        spine.set_visible(False)
    axis = ax.get_yaxis_transform()
    for j,(study,control,title,color) in enumerate(ROWS):
        records = results[study][control]["windows"]
        y0 = 5.55*j
        ax.text(-.362,y0,title,transform=axis,fontsize=11.4,weight="bold",color=color,va="center")
        ax.fill_between([-.25,.35],y0+3.56,y0+4.48,color="#edf2f6",lw=0)
        for x in ax.get_xticks():
            ax.vlines(x,y0+.55,y0+4.48,lw=1.25 if x==0 else .75,
                      color="#586c80" if x==0 else "#d9e0e6")
        for i,(label,row) in enumerate(zip(WINDOWS,records,strict=True)):
            y = y0+1+i
            panel = row["panel"]
            means = panel["means"]
            mean = fsum(means)/len(means)
            low,high = panel["lower"],panel["upper"]
            if (len(means)!=8 or row["seed"]["pairs"]!=means*2
                    or not isclose(mean,row["seed"]["mean"],abs_tol=1e-12)
                    or not -.25<low<=mean<=high<.35):
                raise ValueError("Window evidence or plotting range changed")
            weight = "bold" if i==3 else "normal"
            ax.text(-.05,y,label,transform=axis,ha="right",va="center",
                    color=ink,size=10,weight=weight)
            ax.hlines(y,low,high,color=color,lw=2,zorder=3)
            ax.vlines([low,high],y-.12,y+.12,color=color,lw=1.4,zorder=3)
            ax.plot(mean,y,"D" if i==3 else "o",ms=5.2,color=color,
                    markeredgecolor="white",markeredgewidth=.5,zorder=4)
            value = f"{mean:+.3f}  [{low:+.3f}, {high:+.3f}]".replace("-","−")
            ax.text(1.523,y,value,transform=axis,ha="right",va="center",
                    color=ink,fontfamily="DejaVu Sans Mono",size=10,weight=weight)
    fig.text(.045,.096,"Whiskers show 95% t intervals across eight donor panels. Each panel recurs twice across 16 seeds.",
             size=10,color=muted)
    fig.text(.045,.056,"Pairs share a setting chosen on earlier support. The two studies used different fragments of the same nine homes.",
             size=10,color=muted)
    fig.savefig(DEST/"windows.png",dpi=144,metadata={"Software":"Matplotlib"})
    plt.close(fig)


if __name__=="__main__":
    main()
