"""Separate width quality, hindsight selection and deployment cost on public totals."""
import re

import numpy as np

from hiring.controls import check
from innovation.report import HOMES

# The common price archive also contains an overlapping 96-byte window in slot
# zero. The registered study reports the complete query and its disjoint parts.
WINDOWS = ("1–200","1–25","26–100","101–200")
BYTES = np.array([200,25,75,100])
METHODS = ("Mean width loss","Best fixed width","Actual mixture","Mixing excess")
CONTROLS = ("Fixed","Local","Mean","Memoryless")


def _primary(a,key):
    """Match panels across all 16 seeds. Only Step, Mean and Memoryless vary."""
    v = a[key][:,:,1]
    blocks = []
    for col in (258,260,261):
        check(np.array_equal(v[:8,:,col],v[8:,:,col]),"Paired panel drift")
        blocks.append(v[:8,:,col].swapaxes(0,1))
    for col in (267,255):
        check((v[:,:,col]==v[:1,:,col]).all(),"Local or Fixed varies across seeds")
        blocks.append(v[0,:,col][:,None])
    check(np.array_equal(v[:,:,267],v[:,:,243]),"Fixed differs from Random")
    return np.concatenate(blocks,axis=1)


def validate(x,a):
    c,h = x["widths"],x["width_tags"]
    check(a["costs"].shape==(16,9,2,268,3) and a["costs"].dtype==np.float64
          and a["hashes"].shape==(16,9,2,268) and a["hashes"].dtype==np.dtype("S64")
          and a["member_tags"].shape==(9,9,16) and a["member_tags"].dtype==np.dtype("S64"),
          "Primary layout")
    check(c.shape==(9,26,17,5) and c.dtype==np.float64 and np.isfinite(c).all()
          and (c>0).all() and (c<=56*np.r_[96,BYTES]).all(),"Invalid width costs")
    check(np.allclose(c[...,1],c[...,2:].sum(axis=-1),rtol=0,atol=1e-9)
          and (c[...,0]<c[...,3]+c[...,4]).all()
          and (c[...,0]-c[...,3]>=-7*56).all()
          and (c[...,0]-c[...,3]<=28*56).all(),"Inconsistent width windows")
    check(h.shape==(9,26,16) and h.dtype==np.dtype("S64")
          and np.array_equal(h[:,:8],a["member_tags"][:,:8]),"Primary width digests")
    q = c[:,:,16]
    p = _primary(a,"costs")
    mixed = _primary(a,"hashes")
    check(np.array_equal(q[:,:,2],p[:,:,0]) and np.array_equal(q[:,:,1],p[:,:,2])
          and np.allclose(q[:,:,2]+q[:,:,3],p[:,:,1],rtol=0,atol=1e-9),
          "Deployed price mismatch")
    for w in range(9):
        seen,orders = {},{}
        for j in range(26):
            bank = tuple(h[w,j])
            tag = mixed[w,j]
            check(orders.setdefault(bank,tag)==tag,"Identical width banks disagree")
            for k,digest in enumerate((*bank,tag)):
                check(re.fullmatch(rb"[a-f0-9]{64}",digest) is not None,"Malformed forecast hash")
                row = c[w,j,k]
                check(np.array_equal(seen.setdefault(digest,row),row),"Forecast price alias")


def metrics(c):
    """Output indexed by home, policy, metric and reported window."""
    width = c[:,:,:16,1:]/BYTES
    choice = width[...,0].argmin(axis=2)
    best = np.take_along_axis(width,choice[:,:,None,None],axis=2)[:,:,0]
    mixed = c[:,:,16,1:]/BYTES
    return np.stack((width.mean(axis=2),best,mixed,mixed-best),axis=2)


def savings(v):
    """Match foreign donors by panel. Fixed and Local repeat within each home."""
    return {name:v[:,idx]-v[:,:8] for name,idx in zip(
        CONTROLS,(slice(24,25),slice(25,26),slice(8,16),slice(16,24)),strict=True)}


def _omit(homes):
    return np.stack([np.delete(homes,i,axis=0).mean(axis=0) for i in range(9)])


def interval(delta):
    check(delta.shape==(9,8) and np.isfinite(delta).all(),"Expected nine homes and eight panels")
    home,panel = delta.mean(axis=1),delta.mean(axis=0)
    m = home.mean()
    h = 2.306004135204166*home.std(ddof=1)/3
    p = 2.3646242515927844*panel.std(ddof=1)/np.sqrt(8)
    omit = _omit(home)
    return (f"{m:+.7f} | [{m-h:+.7f}, {m+h:+.7f}] | [{m-p:+.7f}, {m+p:+.7f}] | "
            f"[{omit.min():+.7f}, {omit.max():+.7f}] | {(home>0).sum()}")


def breakdown(c,delta):
    """Anchor to Fixed's winner and account for changing that winner after training."""
    width = c[:,:,:16,1]/200
    start = width[:,24].argmin(axis=1)
    finish = width[:,:8].argmin(axis=2)
    at_start = width[np.arange(9),:,start]
    held = at_start[:,24,None]-at_start[:,:8]
    reselect = at_start[:,:8]-width[:,:8].min(axis=2)
    check((reselect>=0).all() and np.allclose(held+reselect+delta[:,:,3,0],
          delta[:,:,2,0],atol=1e-12,rtol=0),"Width change accounting")
    rows = np.stack((delta[:,:,0,0],held,reselect,delta[:,:,3,0],delta[:,:,2,0]),axis=2)
    return start+2,(finish==start[:,None]).sum(axis=1),rows.mean(axis=1)


def render(x,a):
    validate(x,a)
    c = x["widths"]
    value = metrics(c)
    contrasts = savings(value)
    delta = contrasts["Fixed"]
    base = delta.mean(axis=1)[:,:,0]
    omits = _omit(base)
    avg,best,mix,excess = base.mean(axis=0)
    same_signs = avg>0 and mix<0 and (omits[:,0]>0).all() and (omits[:,2]<0).all()
    status = "repeated" if same_signs else "did not repeat"
    out = ["# Did learning an update help the strongest predictors?","",
           f"Relative to Fixed on the full query, Step saved **{avg:+.6f}** bits per byte "
           f"averaged across widths, **{best:+.6f}** comparing the best fixed widths and "
           f"**{mix:+.6f}** in deployment. Step improved the deployed mixture in "
           f"{(base[:,2]>0).sum()} of nine homes. It {status} the "
           "[earlier reversal](../../featurefit/results/OBJECTIVE.md) of positive average "
           "savings and negative deployed savings overall and under every single omission. "
           "The earlier queries covered a different period. This [diagnostic](../SCREEN.md) "
           "has no effect on eligibility.","",
           "## Prices on fresh home queries","",
           "All costs are raw bits per byte computed from wire forecasts. Mean width loss gives "
           "all 16 individual losses equal weight. Each policy's cheapest width over all 200 bytes "
           "is kept for every window, breaking ties toward the smallest width. That comparison "
           "uses hindsight. The actual mixture uses only previously disclosed bits. Mixing excess "
           "is its cost minus the selected width's cost and can be negative in a window.","",
           "| Policy | Bytes | Mean width loss | Best fixed width | Actual mixture | Mixing excess |",
           "|---|---|---:|---:|---:|---:|"]
    for name,v in zip(("Step",*CONTROLS),(value[:,:8],value[:,24:25],value[:,25:26],
                        value[:,8:16],value[:,16:24]),strict=True):
        for label,row in zip(WINDOWS,v.mean(axis=(0,1)).T,strict=True):
            out.append(f"| {name} | {label} | "+" | ".join(f"{n:.7f}" for n in row)+" |")
    out.extend(["","## Savings relative to each control","",
                "Positive differences favor Step. A positive difference in mixing excess means "
                "Step paid less relative to its own best width. Fixed and Local each use the same "
                "fit across panels. Mean trains with average width loss. Memoryless trains under "
                "mixture loss with both memory types disabled. Count each historical panel once. "
                "Report paired descriptive 95% Student intervals across nine home means and eight "
                "panel means. Each omission removes one destination from scoring. Repeated queries "
                "and overlapping donors limit inference.","",
                "| Step vs | Bytes | Measure | Mean | Home 95% | Panel 95% | Omission range | Wins / 9 |",
                "|---|---|---|---:|---:|---:|---:|---:|"])
    for name,v in contrasts.items():
        for j,label in enumerate(WINDOWS):
            for k,key in enumerate(METHODS):
                out.append(f"| {name} | {label} | {key} | {interval(v[:,:,k,j])} |")
    start,matches,rows = breakdown(c,delta)
    out.extend(["","## Did the best width change?","",
                "Compare with Fixed on the full query. Hold its winning width constant, then allow "
                "Step to reselect in hindsight. Savings at the original width plus the benefit of "
                "reselection plus the difference in mixing excess equal actual savings. The mean "
                "over all widths is shown separately. Width is in bits.","",
                "| Home | Fixed winner | Same winner / 8 | Width mean | Held | Reselect | Mixing | Actual |",
                "|---|---:|---:|---:|---:|---:|---:|---:|"])
    for name,k,n,row in zip(HOMES,start,matches,rows,strict=True):
        out.append(f"| {name} | {k} | {n} | "+" | ".join(f"{v:+.7f}" for v in row)+" |")
    out.extend([f"| All | — | {matches.sum()} / 72 | "+" | ".join(f"{v:+.7f}" for v in rows.mean(axis=0))+" |",
                "","## Full-query savings at each common width","",
                "Both policies use the same width in each row. This table is descriptive. "
                "No width is chosen for a new query.","",
                "| Width | Fixed | Local | Mean | Memoryless |","|---|---:|---:|---:|---:|"])
    columns = np.stack([v.mean(axis=(0,1)) for v in savings(c[:,:,:16,1]/200).values()],axis=1)
    for k,row in enumerate(columns,2):
        out.append(f"| {k} | "+" | ".join(f"{n:+.7f}" for n in row)+" |")
    out.extend(["","## Checks and costs","",
                "Per pass, 26 policies on nine queries cover 5,990,400 individual width forecasts "
                "and 374,400 mixture outputs. The public check compares 1,152 paired Step width "
                "digests with the primary archive and all policy mixture totals with the three "
                "primary prefixes. Identical forecast hashes must have identical prices within "
                "a query. Width tables reuse the diagnostic forecasts. No extra training or "
                "native steps. [Archive](diagnostic.npz) · [Receipt](diagnostic.json) · [Code](../widths.py)",""])
    return "\n".join(out)
