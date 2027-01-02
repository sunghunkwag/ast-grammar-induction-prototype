"""Localize the observed change in mixed loss using only archived prices."""
from time import monotonic
import matplotlib
matplotlib.use("Agg")
from matplotlib import pyplot as plt
from matplotlib.ticker import FuncFormatter,MultipleLocator
import numpy as np

from compare import cpu
from featurefit import objective
from hiring.controls import check
from innovation.report import HOMES
from renewal.report import write

DEST = objective.DEST


def terms(cost):
    """Positive is always a saving. Each control's winner anchors the comparison."""
    rates = objective.metrics(cost)
    width = cost[:,:,:16,1]/200
    candidate = width[:,:8]
    ref = width[:,16]
    k = ref.argmin(axis=1)
    m = candidate.argmin(axis=2)
    anchor = np.take_along_axis(candidate,k[:,None,None],axis=2).squeeze(2)
    init = ref.min(axis=1)[:,None]
    fixed = init-anchor
    new = anchor-candidate.min(axis=2)
    residual = ((rates[:,16,2,1]-rates[:,16,1,1])[:,None] -
                (rates[:,:8,2,1]-rates[:,:8,1,1]))
    actual = rates[:,16,2,1,None]-rates[:,:8,2,1]
    check(np.all(new>=0) and np.allclose(actual,fixed+new+residual,rtol=0,atol=1e-12),
          "Mixture accounting identity failed")
    mean = (ref[:,None]-candidate).mean(axis=2)
    delta = np.stack((mean,fixed,new,residual,actual),axis=2)
    check(np.allclose(delta.mean(axis=1)[:,[0,4]],
                      objective.contrasts(rates)[0][:,[0,2],1],rtol=0,atol=1e-12),
          "Different paired differences")
    return k+2,m+2,delta


def prefix(cost):
    """Freeze each winning width after the first window and cross-score the rest."""
    f = cost[:,:8,:16]
    r = np.broadcast_to(cost[:,16:17,:16],f.shape)
    def choose(row,which):
        return np.take_along_axis(row,which[:,:,None,None],axis=2)[:,:,0]
    fr,rr = f[:,:,:,2].argmin(axis=2),r[:,:,:,2].argmin(axis=2)
    return np.stack([choose(r,rr)-choose(f,rr),choose(r,fr)-choose(f,fr),
                     choose(r,rr)-choose(f,fr),cost[:,16:17,16]-cost[:,:8,16]],axis=2)


def accounting(cost):
    c = cost[:,:8,:16,1]
    low = c.min(axis=2)
    check(np.all(low>=0),"Negative cumulative price")
    exact = low+4-np.log2(np.exp2(low[:,:,None]-c).sum(axis=2))
    check(np.all((exact>=low-1e-9)&(exact<=low+4+1e-9)),"Ideal mixture inequality")
    discrepancy = np.abs(cost[:,:8,16,1]-exact).max()
    gap = (low-cost[:,16:17,16,1]).mean()/200
    return float(discrepancy),float(gap)


def extra(cost):
    discrepancy,gap = accounting(cost)
    out = ["","## Could perfect width selection fix this?","",
           f"The trained map with its own best fixed width costs {gap:+.7f} bits per byte "
           "more than the deployed Random mixture. At a uniform prior over 16 widths, the ideal "
           "mixture costs at most four bits more per query than the best width. Recompute this "
           "ideal cost by summing the 16 complete likelihoods and dividing by 16. The largest "
           f"absolute discrepancy from the actual rounded Feature mixture is {discrepancy:.7f} "
           "bits per query. This argument does not bound changing the predictors or switching "
           "widths within a query.","","## Choosing a width from earlier bytes","",
           "For every map, select the cheapest width using only bytes 1–25. Keep the same "
           "width for the rest of the query while the readouts continue updating. Compare "
           "the two maps at Random's choice, at Feature's choice and at their respective "
           "choices. The last comparison uses the original mixtures for reference. "
           "All differences are Random minus Feature in bits per byte. The 33–128 interval "
           "overlaps the two disjoint later windows. Intervals and omissions follow the "
           "[training proxy analysis](OBJECTIVE.md). These checks use the same observations.","",
           "| Selection | Bytes | Mean | Home 95% | Drop-one range |",
           "|---|---|---:|---:|---:|"]
    data = prefix(cost).mean(axis=1)
    for i,label in enumerate(("Both at Random","Both at Feature","Separate","Mixtures")):
        for j in (3,4,0):
            out.append(f"| {label} | {objective.LABELS[j]} | "
                       f"{objective.analysis.interval(data[:,i,j]/objective.LENGTH[j])} |")
    return out


def report(cost):
    k,m,delta = terms(cost)
    home = delta.mean(axis=1)
    out = ["# Where did the savings go?","",
           "Post hoc decomposition of the [full-query comparison](OBJECTIVE.md) to the untrained "
           "map. It reuses public totals only. Each destination has one 200-byte query, "
           "one untrained map and eight transferred fits.","",
           "1. Hold the untrained map's cheapest full-query width fixed. Measure its loss minus "
           "the trained map's loss at that same width.",
           "2. Credit any further savings from allowing each trained map to pick its own best width.",
           "3. Add the difference between the two costs of deploying a mixture instead of using "
           "the respective best widths. This last term includes rounding.","",
           "Steps 1–3 sum to the actual deployed savings before rounding. The mean across widths "
           "is separate. All amounts are raw bits per byte. The cheapest width is chosen in "
           "hindsight with ties to the smallest. It is never given to the learner. Widths count "
           "bits per hypothesized word.","",
           "| Destination | Initial best width | Unchanged / 8 | Mean over widths | 1. Fixed | "
           "2. Reselect | 3. Mixing | Actual |",
           "|---|---:|---:|---:|---:|---:|---:|---:|"]
    same = (k[:,None]==m).sum(axis=1)
    for name,j,n,row in zip(HOMES,k,same,home,strict=True):
        out.append(f"| {name} | {j} | {n} | "+" | ".join(f"{x:+.7f}" for x in row)+" |")
    out.append("| All | — | "+str(same.sum())+" / 72 | "+" | ".join(f"{x:+.7f}" for x in home.mean(axis=0))+" |")
    out.extend(extra(cost))
    out.extend(["","![Savings by destination and deployment criterion](reversal.png)","",
                "The paired means need not describe any specific home. Different private readouts "
                "at a fixed width can have different histories. This accounting does not identify "
                "which update caused the loss. See [costs and checks](../REPRODUCE.md).",""])
    return "\n".join(out)


def draw(cost):
    _,_,delta = terms(cost)
    rows = delta.mean(axis=1)
    a,b = rows[:,0],rows[:,4]
    ink,muted,teal,red = "#142f45","#4a6374","#007e76","#b04524"
    with plt.rc_context({"font.family":"DejaVu Sans","font.size":11}):
        fig = plt.figure(figsize=(12,7.2),facecolor="white")
        fig.text(.052,.929,"Training helped the average predictor",color=ink,fontsize=23,weight="bold")
        fig.text(.052,.872,f"The deployed mixture improved in {(b>0).sum()} of nine domains. Each point averages eight transferred maps.",
                 color=muted,fontsize=13)
        ax = fig.add_axes([.172,.19,.61,.59])
        col = [.84,.938]
        for x,t in zip(col,("Average","Deployed"),strict=True):
            fig.text(x,.815,t,ha="center",color=ink,fontsize=11,weight="bold")
        y = np.arange(9,0,-1)
        ax.axvline(0,color=ink,lw=1.2)
        ax.set_axisbelow(True)
        ax.set(ylim=(-.9,9.7),yticks=[*y,-.25],yticklabels=[*HOMES,"Mean"])
        bound = max(.2,np.ceil(np.abs(rows[:,[0,4]]).max()*10)/10)
        ax.set_xlim(-bound,bound)
        ax.xaxis.set_major_locator(MultipleLocator(.1))
        ax.xaxis.set_major_formatter(FuncFormatter(lambda v,_:"0" if abs(v)<1.e-6 else f"{v:+.1f}".replace("-","−")))
        ax.grid(axis="x",color="#dae3e9",lw=.8)
        ax.axhline(.37,color="#bccbd5",lw=.7)
        ax.tick_params(length=0,pad=8,colors=ink)
        ax.get_yticklabels()[-1].set_weight("bold")
        for spine in ax.spines.values():
            spine.set_visible(False)
        ax.hlines(y,a,b,color="#adc0ce",lw=2)
        for v,x,label,c,marker in zip((a,b),col,("Average across widths","Deployed mixture"),
                                       (teal,red),("o","D"),strict=True):
            ax.scatter(v,y,s=65,c=c,marker=marker,label=label,edgecolors="white",zorder=3)
            err = 2.306004135204166*v.std(ddof=1)/3
            ax.errorbar(v.mean(),-.25,xerr=err,color=c,marker=marker,ms=8,mec="white",capsize=4,lw=2.2)
            for p,n in zip([*y,-.25],[*v,v.mean()],strict=True):
                fig.text(x,.19+.59*(p+.9)/10.6,f"{n:+.3f}".replace("-","−"),color=c,
                         fontfamily="DejaVu Sans Mono",ha="center",va="center",
                         weight="bold" if p<0 else "normal")
        ax.legend(ncol=2,frameon=False,loc="lower center",bbox_to_anchor=(.5,1.012),
                  borderaxespad=0,handletextpad=.3,labelcolor="linecolor")
        ax.set_xlabel("Bits saved per byte against the untrained map",color=ink,labelpad=11)
        fig.text(.052,.045,"Full 200-byte queries. Positive values favor transfer. Mean bars show descriptive 95% intervals across domains.",
                 color=muted,fontsize=10.5)
        fig.savefig(DEST/"reversal.png",dpi=125,metadata={"Software":"Matplotlib"})
        plt.close(fig)


if __name__=="__main__":
    start,used = monotonic(),cpu()
    _,cost = objective.audit()
    write(DEST/"DECOMPOSITION.md",report(cost))
    draw(cost)
    print("CPU and elapsed seconds",cpu()-used,monotonic()-start)
