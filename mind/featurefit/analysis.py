"""Report the gap between historical optimization and prospective transfer."""
import numpy as np

from featurefit import consensus,envelope
from innovation.report import HOMES


def interval(v):
    """Treat each destination as one unit, including its repeated panels."""
    v = np.asarray(v,dtype=float)
    if v.shape != (9,) or not np.isfinite(v).all():
        raise ValueError("Expected nine destination means")
    gap = 2.306004135204166*v.std(ddof=1)/3
    m = v.mean()
    omit = (v.sum()-v)/8
    return f"{m:+.7f} | [{m-gap:+.7f}, {m+gap:+.7f}] | [{omit.min():+.7f}, {omit.max():+.7f}]"


def learning(d,a,x):
    hist = a["learning"]
    mean = hist.mean(axis=(0,1))
    out = ["# Fitting history and predicting later data","",
           "Each historical entry averages unrounded log loss in nats per bit over ticks "
           "256–1023 and 16 widths with fresh private readouts. Columns show the initial "
           "value and the objective after each update, before final matrix quantization. "
           "Detached updates the private readouts in the forward pass but stops the derivative "
           "through those updates. Each method has its own optimization trajectory.","",
           "| Steps | Feature | Detached | Detached minus Feature |",
           "|---:|---:|---:|---:|"]
    for k,(f,b) in enumerate(mean.T):
        out.append(f"| {k} | {f:.8f} | {b:.8f} | {b-f:+.8f} |")
    out.extend(["","| Home | Feature gain | Detached gain | Feature wins vs Detached / 8 |",
                "|---|---:|---:|---:|"])
    gains = hist[...,0]-hist[...,-1]
    for name,row in zip(HOMES,gains,strict=True):
        u,v = row.mean(axis=0)
        out.append(f"| {name} | {u:+.7f} | {v:+.7f} | {(row[:,0]>row[:,1]).sum()} |")
    wins = (gains>0).sum(axis=(0,1))
    out.extend(["",f"Loss decreased on {wins[0]}/72 segments for Feature and {wins[1]}/72 for Detached. "
                f"Feature finished below Detached on {(gains[...,0]>gains[...,1]).sum()}/72. "
                "These are in-sample differences.","",
                "| Historical savings (nats/bit) | Mean | Home 95% | Drop-one range |",
                "|---|---:|---:|---:|"])
    u,v = gains.mean(axis=1).T
    for name,row in (("Feature vs initial",u),("Detached vs initial",v),("Feature vs Detached",u-v)):
        out.append(f"| {name} | {interval(row)} |")
    out.extend(["","## Later, time-disjoint queries","",
                "Positive differences favor Feature. Report bits per byte after quantization and causal "
                "width mixing. Average the eight panels in each destination once. Seeds 9–16 repeat "
                "these maps. Each interval uses paired means across nine homes with a two-sided "
                "95% Student multiplier and eight degrees of freedom. Omit one home at a time "
                "from the summary only. Shared donor data and one query per home make these "
                "descriptive sensitivity measures. Historical and later objectives differ in units, "
                "aggregation and observations. No inference about unseen families follows.","",
                "| Feature vs | Bytes | Mean | Home 95% | Drop-one range | Homes positive |",
                "|---|---|---:|---:|---:|---:|"])
    price = a["costs"][:8,:,1].mean(axis=0)
    rate = np.concatenate((np.diff(price,axis=-1,prepend=0.),price[...,2:]),axis=-1)/[25,75,100,200]
    for column,name in ((248,"Detached"),(243,"Random"),(244,"Local"),(245,"Replay"),
                        (254,"Online"),(242,"Raw"),(247,"Displaced"),(249,"No prefix"),
                        (250,"No past"),(251,"Linear"),(252,"No update"),(253,"Permuted")):
        diff = rate[:,column]-rate[:,246]
        for window,row in zip(("1–25","26–100","101–200","1–200"),diff.T,strict=True):
            out.append(f"| {name} | {window} | {interval(row)} | {(row>0).sum()} |")
    out.extend(["","## Reproduction and cost","",
                "The diagnostic reconstructs all 13 added columns on both fragments, including "
                "the prefix replay checkpoints, and all acquisition paths on the query. "
                f"Exact integer products check {x['checked'].sum():,} mixed codes per pass within "
                "one unit. The two engines must agree exactly on the archived codes' hashes "
                "and prefix prices. See the [receipt](diagnostic.json) for source hashes and "
                "work by home. Private verification requires the original inputs.","",
                f"The first diagnostic pass including retention inputs, selection limits and voting "
                f"took {d['elapsed_s']:.3f} elapsed seconds and {d['cpu_s']:.3f} CPU seconds. "
                "The extra verification pass and primary study are accounted for separately."])
    return "\n".join(out)


def reports(d,a,x):
    docs = {"LEARNING.md":learning(d,a,x),
            "ENVELOPE.md":"# Limits of selecting learned maps\n\n"+envelope.render(x,a),
            "CONSENSUS.md":consensus.render(x,a)}
    return {k:v.strip()+"\n" for k,v in docs.items()}
