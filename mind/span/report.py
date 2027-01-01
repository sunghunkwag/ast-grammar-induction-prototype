"""Render the verified group change experiment from archived prices and fits."""
from collections import Counter

import numpy as np

from innovation.report import HOMES, interval
from pooling.report import destinations, history, opening
from renewal.report import menus, write
from roles.report import windows
from span import score, screen


def _name(i):
    return score.LABELS[i].replace("_"," ").capitalize()


def _summary(pairs):
    counts = Counter(pairs)
    return ", ".join(f"{_name(i)} / {s} × {n}" for (i,s),n in sorted(counts.items()))


def optima(doc,a):
    p = doc["pooled"]
    k = "restriction_bpb200"
    low,high = doc["omit_ranges"][k]
    result = "reached" if doc["decision"]=="implement" else "missed"
    out = ["## What did the retrospective searches add?","",
           f"The [registered search](../SCREEN.md) **{result} the 2% threshold**. The reference takes the "
           "cheapest complete query from Base and the first fixed-width search. The expansion adds the four "
           "foreign strengths with online width averaging and the second fixed-width search, retaining free "
           f"fallback. This saved {p['raw_opportunity_pct']:.6f}% relative to raw pooled loss.","",
           "The first search compares Static, Refit, Arrival, Reverse, Random and Independent in that order. "
           "The second compares Span at full, quarter, half and three-quarter strength. Each method has 32 "
           "widths from 2 through 33. Ties prefer the earlier method and then the smaller width. Both searches "
           "use the answers for the entire fragment. Neither result enters forward selection.","",
           f"Without fallback the first search cost {p['fixed_bpb200']:.6f} raw bits per byte and the second "
           f"{p['optimal_bpb200']:.6f}. First minus second was {p[k]:+.6f}, with paired seed interval "
           f"{interval(doc['paired_95'][k])} and panel interval {interval(doc['grouped_95'][k])}. "
           f"Dropping one home gave [{low:+.6f}, {high:+.6f}]. A negative difference favors the first search. "
           "The sets of methods differ, so this signed difference can disagree with the gate.","",
           "Each winner entry gives the method / width × number of visits across 16 seeds. Costs are means "
           "in raw bits per byte. Seeds eight apart reuse the same historical segments.","",
           "| Fragment | Home | Reference winners | Loss | Foreign winners | Loss | First minus second |",
           "| --- | --- | --- | ---: | --- | ---: | ---: |"]
    grid = a["grid"]
    costs = a["costs"][:,:,:,57:59,2].mean(axis=0)/200
    methods = ((44,45,46,47,48,49),(50,54,55,56))
    for j,label in enumerate(("Support","Query")):
        for w,name in enumerate(HOMES):
            indices = []
            for data,labels in zip((grid[:,w,j,:6],grid[:,w,j,6:]),methods,strict=True):
                method,width = divmod(data.reshape(16,-1).argmin(axis=1),32)
                indices.append(_summary((labels[i],s+2) for i,s in zip(method,width,strict=True)))
            left,right = costs[w,j]
            out.append(f"| {label} | {name} | {indices[0]} | {left:.6f} | {indices[1]} | "
                       f"{right:.6f} | {left-right:+.6f} |")
    return out


def dynamics(doc,a):
    labels = ("Independent","Span","Shuffle span","Local span","Random span")
    fitted = a["matrices"][:,:,1]
    out = ["## What moved between homes?","",
           "Each matrix maps a distribution over the previous completed group's relative span to a distribution "
           "over the next group's relative span. Q1 is the lowest quartile of historical span mass. A tied span "
           "can occupy several quartiles. A receiver starts each fragment with uniform quartiles.","",
           "The first five fits average the 144 query matrices. Counts of distinct matrices compare stored "
           "binary64 entries. Diagonal mass is the mean of four diagonal entries. Dependence is the mean total "
           "variation distance between a row and its matrix's average row. This describes variation in the learned "
           "rule before consulting a private prefix. These diagnostics give all previous quartiles equal weight.","",
           "| Fit | Distinct matrices | Diagonal mass | Dependence |",
           "| --- | ---: | ---: | ---: |"]
    for j,label in enumerate(labels):
        x = fitted[:,:,j].reshape(-1,4,4)
        independent = x.mean(axis=1,keepdims=True)
        variation = np.abs(x-independent).sum(axis=2).mean()/2
        distinct = len(np.unique(x.reshape(-1,16),axis=0))
        out.append(f"| {label} | {distinct} | {np.trace(x,axis1=1,axis2=2).mean()/4:.6f} | {variation:.6f} |")
    out.extend(["","### Mean transition probabilities","",
                "R1 through R4 use nested histories and average the nine destination-specific matrices. "
                "These rounds are separate from the paired seed fits. Row sums can differ from one by rounding.","",
                "| Fit | Previous | Next Q1 | Next Q2 | Next Q3 | Next Q4 |",
                "| --- | --- | ---: | ---: | ---: | ---: |"])
    matrices = np.concatenate((fitted.mean(axis=(0,1)),doc["history"]["matrices"]))
    for label,matrix in zip((*labels,"R1","R2","R3","R4"),matrices,strict=True):
        for previous,row in enumerate(matrix,1):
            out.append(f"| {label} | Q{previous} | "+" | ".join(f"{v:.6f}" for v in row)+" |")
    return out


def repeats(doc,a):
    h = a["hashes"][:,:,1]
    duplicate = np.any(h[:,:,:50]==h[:,:,50:51],axis=2).sum()
    return ["## Repeated predictions","",
            f"Span matched a Base trajectory on {duplicate} of 144 queries. A match requires the same digest "
            f"of all 1,600 wire predictions. Among the {doc['distinct_query']+doc['duplicate_query']:,} "
            f"feasible query paths, {doc['duplicate_query']:,} repeated an earlier path within their visit. "
            f"Across support and query {doc['duplicate_causal']:,} of "
            f"{doc['distinct_causal']+doc['duplicate_causal']:,} feasible paths repeated. With both retrospective "
            f"searches included, {doc['duplicate_within']:,} of {doc['distinct_within']+doc['duplicate_within']:,} "
            "repeated. The reference preserves earlier duplicates such as Marginal, XOR and Memory0. "
            "Choosing the minimum cannot improve the result by adding another copy of the same trajectory."]


def accounting(doc,a):
    w = doc["physical"]
    wake = doc["wake"]
    stored = sum(a[k].nbytes for k in ("training","grid","matrices"))
    return ["## Work and restart checks","",
            f"The run used **{doc['cpu_s']:.2f} CPU seconds** and **{doc['elapsed_s']:.2f} elapsed seconds** "
            "for historical fitting, controls, support, both searches, query evaluation, the four history rounds "
            "and the native restart. An input to one weighted forecast counts as one mixture term.","",
            f"* The sandbox ran {w['native_visits']:,} native visits and compared {w['compared_packets']:,} "
            "full packets across two schedules. Waking seed 16 after support byte 81 reproduced all "
            f"{wake['next_predictions']:,} remaining packets and the synchronized state. Native work totaled "
            f"{doc['steps_with_wake']:,} neuron steps including {wake['steps']:,} restart steps.",
            f"* Across {w['training_segments']} historical segments with two layouts and {w['recipient_segments']} "
            f"recipient fragments with four, the span calculation used {w['full_groups']:,} completed groups "
            f"and {w['transitions']:,} consecutive pairs. The two raw outcome likelihoods used "
            f"{w['likelihood_terms']:,} span and quartile contributions including discarded padding.",
            f"* The paired and growing fits used {w['prior_fits']:,} transition fits and {w['shuffles']:,} "
            "column permutations. The history summary reconstructs another 36 fits. Each fit also computes "
            "the independent control. Offline verification and rendering perform additional calculations.",
            f"* Private and fixed-order forecasts generated {w['private_width_codes']:,} width predictions. "
            f"The historical fits and their controls generated {w['fitted_width_codes']:,}. Growing histories "
            f"generated {w['history_width_codes']:,} width predictions and {w['history_prices']:,} final prices. "
            f"The two searches used {w['grid_prices']:,} width prices and independently repriced "
            f"{w['repriced']:,} winning predictions. The judge priced {w['external_prices']:,} external outputs "
            "across all paired fragments.",
            f"* The [graph control](../../edges/results/RESULTS.md) considered {w['graph_edges']:,} eligible "
            f"edges in {w['graph_padded']:,} vectorized slots, priced {w['graph_private_prices']:,} "
            f"actions privately, and used {w['graph_fits']:,} fits and {w['graph_terms']:,} mixture terms. "
            f"The [recurrence controls](../../carry/results/RESULTS.md) used {w['recurrence_bank']:,} width "
            f"predictions, {w['recurrence_terms']:,} rule mixture terms and {w['recurrence_fits']:,} prior fits. "
            "Both reused their original historical prices. Original training and [G4 donor training]"
            "(../../coupled/README.md) are separate from this run.",
            f"* The channel controls used {w['channel_codes']:,} forecasts. The ranked control used "
            f"{w['top_bank_terms']:,} lag forecasts, {w['top_reindexed']:,} reindexed entries and "
            f"{w['top_suffix_codes']:,} suffix predictions.",
            f"* One matrix uses 128 bytes in binary64. The stored historical counts, matrices and search grids "
            f"use {stored:,} bytes before compression. A 1,600-tick bank of joint likelihoods for one layout "
            f"uses {1600*32*4*2*8:,} bytes before other state and temporary arrays.",
            "* Each query contributes raw pooled loss plus 5,504 program bits and 51,200 steps at 1/65,536 "
            "bit per step to the denominator. Extra fitting, support, search, storage and evaluation are free "
            "at this exploratory gate. These comparisons cannot establish equal-compute superiority, retention "
            "or transfer to unseen domains.",""]


def render(doc,a):
    p = doc["pooled"]
    names = ("R1","R2","R3","R4","Static","Refit","Arrival","Reverse","Random","Local span")
    body = menus(doc,score)
    body[2] = ("Each entry gives cumulative query loss in raw bits per byte. Lower is better. The first "
               "cheapest trajectory over all 200 support bytes determines the choice for every query prefix. "
               "Native includes the original seven choices. Previous includes columns 0 through 43. Base adds "
               "the six methods through Independent. Full adds Span at full strength only. Null adds Shuffle "
               "span to Base. Restricted menus drop the first six native options and retain neutral. "
               "Neither fixed-width search enters a forward menu.")
    curves = [line.replace("Adapt","Span").replace("_span"," span") for line in windows(doc)]
    rounds = doc["history"]
    display = dict(rounds,switches=[f"{v:.6f}" for v in rounds["switches"]])
    out = ["# Learning the dynamics of a group of changes","",opening(doc),"",
           f"Earlier support selected Span on {p['full_span_selected']} of 144 visits and on "
           f"{p['restricted_full_span_selected']} with the first six native options removed. The corresponding "
           f"counts for Shuffle span were {p['null_shuffle_span_selected']} and "
           f"{p['restricted_null_shuffle_span_selected']}. Adding Span changed {p['full_changed_base']} "
           f"query trajectories and saved {p['forward_full_vs_base_pct']:+.6f}% of the original charge. "
           f"At 200 bytes Span cost {p['span_bpb200']:.6f} bits per byte, Static {p['static_bpb200']:.6f}, "
           f"Refit {p['refit_bpb200']:.6f} and Local span {p['local_span_bpb200']:.6f}.","",
           *optima(doc,a),"","## Reading the controls","",
           "A change is a bit differing from the same position one group earlier, using zero when missing. "
           "Rank positions by decreasing historical change count before each group, breaking ties in arrival "
           "order. The span is the largest changed rank or zero. For a given positive span, the last rank "
           "in the span must change, earlier ranks change with probability one half and higher ranks stay "
           "fixed. Predictions condition on the group's observed prefix in arrival order. Each standalone "
           "method averages 32 widths using only earlier wire losses.","",
           "Static uses uniform quartiles with private ranks and a private span histogram. Refit learns "
           "transitions from earlier complete groups at each width. Arrival, Reverse and Random keep "
           "uniform quartiles and fix the position ordering. Independent shares a historical distribution "
           "with identical rows. Span learns the transition matrix from one 128-byte fragment per other home. "
           "Shuffle span permutes destination quartiles. Local span uses eight historical fragments of the "
           "destination. Random span learns foreign transitions with a fixed random rank order. Quarter, "
           "Half strength and Three quarters blend the indicated fraction of Span's quartile distribution "
           "with uniform before conditioning on the prefix. The [previous menu](../../edges/SCREEN.md) "
           "retains the native, recurrence and graph controls.","",
           *curves,"",*dynamics(doc,a),"",*repeats(doc,a),"",
           *history(display,names,"Matrix movement"),"",
           "Each round adds two earlier 128-byte fragments from every other home. Matrix movement sums "
           "absolute changes over all 16 entries and then averages over nine destinations. Forecast changes "
           "count differing wire codes out of 14,400 on the same nine queries. The last six controls stay "
           "fixed. These deterministic rounds cannot establish sustained learning across generations.","",
           *destinations(doc,names),"",*body,*accounting(doc,a),
           "[Design](../SCREEN.md) · [Receipt](summary.json) · [Costs and digests](paths.npz) · [Generator](../report.py)"]
    return "\n".join(out)+"\n"


if __name__=="__main__":
    from span.verify import verify
    doc = verify()
    with np.load(screen.DEST/"paths.npz",allow_pickle=False) as a:
        write(screen.DEST/"RESULTS.md",render(doc,a))
