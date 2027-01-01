"""Plot descriptive timing differences after support-only selection."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from innovation.score import MENUS,group
from innovation.screen import DEST
from innovation.windows import WINDOWS,windows


def main():
    with np.load(DEST/"paths.npz",allow_pickle=False) as archive:
        paths=archive["costs"].reshape(144,2,24,3)
    def rate(name):
        ids=np.asarray(MENUS[name])
        selected=ids[paths[:,0,:,2][:,ids].argmin(axis=1)]
        return windows(paths[np.arange(144),1,selected].reshape(16,9,3))
    base=rate("identity")
    ink,muted="#182F43","#435D70"
    fig=plt.figure(figsize=(10.6,4.9),facecolor="white")
    fig.text(.065,.88,"The initial benefit faded as the recipient learned",color=ink,
             fontsize=18,weight="bold")
    fig.text(.065,.802,"Bits saved per byte against unchanged input   /   Higher is better",
             color=muted,fontsize=11)
    ax=fig.add_axes([.12,.249,.82,.47])
    ax.set_axisbelow(True)
    ax.grid(axis="y",color="#dfebef")
    ax.axhline(0,color=muted,linewidth=1)
    for label,method,shift,col in (("Local","local",-.10,"#13776e"),
                                   ("Transferred","foreign",.10,"#aa4b23")):
        diff=base-rate(method)
        for j in range(3):
            ci=group(diff[:,:,j].mean(axis=1).tolist())
            x=j+shift
            y=diff[:,:,j].mean()
            ax.plot([x,x],[ci["lower"],ci["upper"]],lw=1.8,color=col,marker="_",ms=9)
            ax.scatter(x,y,color=col,s=56,zorder=4)
            ax.text(x+(-.055 if shift<0 else .055),y,f"{y:+.3f}",color=col,va="center",
                    ha="right" if shift<0 else "left",fontsize=10.5)
    ax.set(xticks=range(3),xticklabels=[f"Bytes {n}" for n in WINDOWS],
           xlim=(-.52,2.52),ylim=(-.235,.49),yticks=[-.2,0,.2,.4])
    ax.tick_params(length=0,pad=10,colors=muted,labelsize=10.5)
    for s in ax.spines.values():
        s.set_visible(False)
    fig.text(.64,.802,"●  Local",color="#13776e",fontsize=11,weight="bold")
    fig.text(.746,.802,"●  Transferred",color="#aa4b23",fontsize=11,weight="bold")
    fig.text(.065,.079,"Post hoc analysis on nine familiar streams. Lines show paired 95% intervals over eight donor panels.",
             color=muted,fontsize=10)
    fig.savefig(DEST/"windows.png",dpi=125)
    plt.close(fig)


if __name__=="__main__":
    main()
