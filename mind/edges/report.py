"""Reproduce graph comparisons from audited prices without opening any streams."""
import numpy as np

from edges import score,screen
from innovation.report import HOMES,interval
from innovation.score import group
from pooling.report import destinations,history,opening
from renewal.report import menus,write
from roles.report import windows


def optima(doc,a):
    p = doc["pooled"]
    lo,hi = doc["omit_ranges"]["restriction_bpb200"]
    threshold = "reached" if doc["decision"]=="implement" else "missed"
    out = ["## How much could a fixed graph rule save?","",
           f"The [registered decision](../SCREEN.md) **{threshold} the 2% threshold**. Each query starts with "
           "the cheapest entire trajectory from Base or a fixed control at its best width. The expansion adds "
           "Graph and the best table at any single width, keeping the original choice for free if needed. "
           f"The resulting saving was {p['raw_opportunity_pct']:.6f}% of raw pooled loss.","",
           "The fixed search compares seven controls at each width. The table search minimizes the exact cost of "
           "each of 48 cells independently at each width. This covers all 5⁴⁸ tables because the action cannot "
           "alter future proposal counts or ranks. Both searches have access to the whole fragment. Neither "
           "can be chosen on support for use on a query.","",
           f"Without fallback the best fixed control cost {p['fixed_bpb200']:.6f} bits per byte and the best "
           f"table cost {p['optimal_bpb200']:.6f}. Fixed loss minus table loss was {p['restriction_bpb200']:+.6f} bits per "
           f"byte, with range [{lo:+.6f}, {hi:+.6f}] when dropping one home at a time. "
           "The fixed control can use Matching and Positive as well as the five constant actions. The table "
           "cannot explicitly choose Matching. The two searches need not order the same way on each fragment.","",
           "Widths range from 2 through 33. Ties prefer a smaller width and then the earlier action. "
           "Prices are raw bits per byte. All seeds repeat the same 18 private search problems.","",
           "| Fragment | Home | Fixed choice | Width | Fixed loss | Table width | Table loss | Fixed minus table |",
           "| --- | --- | --- | ---: | ---: | ---: | ---: | ---: |"]
    indices = a["indices"]
    costs = a["costs"][0,:,:,47:49,2]/200
    for j,label in enumerate(("Support","Query")):
        for w,name in enumerate(HOMES):
            (i,k),(l,_) = indices[w,j].astype(int)
            fixed,table = costs[w,j]
            rule = score.LABELS[35+k].capitalize()
            out.append(f"| {label} | {name} | {rule} | {i+2} | {fixed:.6f} | {l+2} | "
                       f"{table:.6f} | {fixed-table:+.6f} |")
    aligned = np.count_nonzero((indices[:,1,:,0]+2)%8==0,axis=0)
    out.extend(["",f"The best query width was divisible by eight on {aligned[0]} of nine fixed choices and "
                f"{aligned[1]} of nine table choices. This comparison cannot separate encoding from process dynamics."])
    return out


def structure(doc,a):
    methods = ("Online","Graph","Shuffle graph","Local graph")
    rules = a["rules"][:,:,1]
    counts = a["usage"].sum(axis=(0,1))
    shapes = a["structure"].sum(axis=(0,1))
    out = ["## What the graph learned and used","",
           "The first table counts actions stored in 144 tables of 48 cells each. Empty cells choose Marginal "
           "by the tie rule. The second table counts actions actually invoked for every candidate width, before "
           "averaging widths. Each row has 144 × 1,600 × 32 decisions. The repeated seeds share observations.","",
           "| Stored rule | Distinct tables | Marginal | Winner | Runner | Nearest | Half |",
           "| --- | ---: | ---: | ---: | ---: | ---: | ---: |"]
    for i,name in enumerate(methods[1:]):
        rule = rules[:,:,i].reshape(-1,48)
        freq = np.bincount(rule.ravel(),minlength=5)
        out.append(f"| {name} | {len(np.unique(rule,axis=0))} | "+" | ".join(f"{v:,}" for v in freq)+" |")
    out.extend(["","| Fragment | Rule | Marginal | Winner | Runner | Nearest | Half |",
                "| --- | --- | ---: | ---: | ---: | ---: | ---: |"])
    for label,phase in zip(("Support","Query"),counts,strict=True):
        for name,row in zip(methods,phase,strict=True):
            out.append(f"| {label} | {name} | "+" | ".join(f"{v:,}" for v in row)+" |")
    transitions = 144*sum(1600-s for s in range(2,34))
    out.extend(["","### Changes in active dependencies","",
                "Lag one counts every use of the nearest parent, including by rank and through Half. "
                f"Each row permits {transitions:,} comparisons of consecutive visits to the same node. "
                "An addition activates an edge, a removal returns to the marginal and a replacement changes "
                "the parent while staying active. These events ignore changes in blend alone.","",
                "| Fragment | Rule | Lag one | All changes | Additions | Removals | Replacements |",
                "| --- | --- | ---: | ---: | ---: | ---: | ---: |"])
    for label,phase in zip(("Support","Query"),shapes,strict=True):
        for name,row in zip(methods,phase,strict=True):
            out.append(f"| {label} | {name} | "+" | ".join(f"{v:,}" for v in row)+" |")
    h = a["hashes"][:,:,1]
    collision = np.any(h[:,:,:43]==h[:,:,43:44],axis=-1).sum()
    out.extend(["",f"Graph reproduced a Base path on {collision} of 144 queries. A match requires the same "
                f"digest over 1,600 wire codes. Among {doc['distinct_query']+doc['duplicate_query']:,} eligible "
                f"query trajectories, {doc['duplicate_query']:,} repeated an earlier trajectory within the visit. "
                f"Across both fragments, {doc['duplicate_causal']:,} of {doc['distinct_causal']+doc['duplicate_causal']:,} "
                f"eligible forecasts repeated. Including both hindsight options the count was {doc['duplicate_within']:,} "
                f"of {doc['distinct_within']+doc['duplicate_within']:,}. Marginal, XOR and Memory0 agree by design."])
    return out


def exclusions(a):
    out = ["## What happens if four widths are removed?","",
           "Each exclusion drops every width with one remainder modulo eight. The 28 survivors start at equal "
           "weight. The graph tables and private action choices are held fixed. Rates are cumulative raw losses "
           "in bits per byte. Positive changes mean higher loss after removal. Brackets give ranges after dropping "
           "each destination once. The final column compares Graph with Online at 200 bytes on the same surviving "
           "widths. Positive savings favor Graph. The interval uses the eight training panels.",""]
    costs = a["costs"][:8,:,1]
    # The archive keeps a single Online path and the eight Graph panels.
    omitted = a["removed"]/score.PREFIX
    online = np.broadcast_to(omitted[:,0],(8,9,8,3))
    graph = omitted[:,1:].transpose(1,0,2,3)
    complete = costs[:,:,[42,43]]/score.PREFIX
    all_rows = [np.concatenate((complete[:,:,k:k+1],rows),axis=2)
                for k,rows in enumerate((online,graph))]
    savings = (all_rows[0]-all_rows[1])[:,:,:,-1].mean(axis=1)
    out.extend(["| Remainder | Removed widths | Online 25 | 100 | 200 | Graph 25 | 100 | 200 | Saving at 200 with panel 95% |",
                "| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |"])
    for j,r in enumerate(("All",*range(8))):
        widths = "None" if j==0 else ", ".join(str(s) for s in range(2,34) if s%8==r)
        rates = np.concatenate([row[:,:,j].mean(axis=(0,1)) for row in all_rows])
        gain = savings[:,j]
        out.append(f"| {r} | {widths} | "+" | ".join(f"{v:.6f}" for v in rates)
                   +f" | {gain.mean():+.6f} {interval(group(gain.tolist()*2))} |")
    out.extend(["","| Rule | Removed remainder | Change at 25 | Change at 100 | Change at 200 |",
                "| --- | ---: | ---: | ---: | ---: |"])
    for name,row in zip(("Online","Graph"),all_rows,strict=True):
        delta = (row[:,:,1:]-row[:,:,:1]).mean(axis=0)
        for r in range(8):
            x = delta[:,r]
            omit = (x.sum(axis=0)-x)/8
            rates = [f"{m:+.6f} [{lo:+.5f}, {hi:+.5f}]" for m,lo,hi in
                     zip(x.mean(axis=0),omit.min(axis=0),omit.max(axis=0),strict=True)]
            out.append(f"| {name} | {r} | "+" | ".join(rates)+" |")
    out.extend(["","Retained widths can still use some of the same parent lags. The intervention removes "
                "whole width models from the final mixture. It leaves the evidence used to fit the rules unchanged."])
    return out


def accounting(doc,a):
    w = doc["physical"]
    wake = doc["wake"]
    stored = sum(a[k].nbytes for k in ("training","grid","prices","indices"))
    return ["## Work and restart checks","",
            f"Historical fitting, support, search, query evaluation, history and exclusion diagnostics and the "
            f"native restart used **{doc['cpu_s']:.2f} CPU seconds** and **{doc['elapsed_s']:.2f} elapsed seconds**. "
            "A mixture term is one member forecast entering a weighted output. The timing covers the run as a whole.",
            "",
            f"* The sandbox ran {w['native_visits']:,} native visits. The judge compared {w['compared_packets']:,} "
            f"complete packets across two schedules. Seed 16 resumed after support byte 81 and matched all "
            f"{wake['next_predictions']:,} remaining packets and the synchronized state. Native work totaled "
            f"{doc['steps_with_wake']:,} neuron steps including {wake['steps']:,} restart steps.",
            f"* Across {w['training_segments']} historical segments and {w['recipient_segments']} private fragments "
            f"the judge evaluated and updated {w['valid_edges']:,} valid edges. Vectorization processed "
            f"{w['padded_edges']:,} slots including discarded padding. The valid ticks produced {w['marginal']:,} "
            f"marginal forecasts and {w['actions']:,} action forecasts per layout.",
            f"* Historical and private online updates priced {w['training_prices']:,} and {w['online_prices']:,} "
            f"action predictions. The run records {w['graph_fits']:,} graph fits and {w['shuffles']:,} permutations. "
            "Constructing the history summary repeats 36 table fits. Offline audits also repeat calculations.",
            f"* The two retrospective searches priced {w['grid_prices']:,} choices, minimizing over {w['search_cells']:,} "
            f"cells across widths. The independent cell check priced {w['audit_prices']:,} proposals and the two "
            f"winning paths required {w['winner_prices']:,} predictions for verification.",
            f"* The private and fitted graph comparisons used {w['private_graph_terms']:,} and "
            f"{w['fitted_graph_terms']:,} mixture terms. Growing histories used {w['history_terms']:,} terms "
            f"and {w['history_prices']:,} final prices. Width exclusions used {w['removed_terms']:,} terms and "
            f"{w['removed_prices']:,} final prices. The judge also priced {w['external_prices']:,} external outputs "
            "on paired support and query fragments.",
            f"* Recurrence controls used {w['recurrence_bank']:,} width predictions yielding {w['recurrence_rules']:,} "
            f"rule forecasts. They used {w['recurrence_private_terms']:,} private and {w['recurrence_fitted_terms']:,} "
            f"fitted mixture terms, with {w['recurrence_fits']:,} prior fits using [archived historical prices]"
            "(../../carry/results/RESULTS.md). Their original training cost is separate.",
            f"* Position controls generated {w['channel_codes']:,} forecasts. The ranked lag control generated "
            f"{w['top_bank_terms']:,} lag forecasts, reindexed {w['top_reindexed']:,} earlier entries and used "
            f"{w['top_suffix_codes']:,} suffix predictions.",
            f"* One stored graph rule occupies 48 bytes. The training totals, width grid, cell prices and optimal "
            f"indices occupy {stored:,} bytes before compression. A 1,600-tick graph bank with both layouts, "
            f"cell IDs, two controls and two parent ranks uses {1600*32*15*4:,} bytes of int32 outputs before "
            "temporary arrays and other state.",
            "* The exploratory gate charges raw pooled loss plus 5,504 program bits and 51,200 steps at 1/65,536 bit "
            "per step per query. It waives additional support, search, fitting, storage and evaluation costs. The "
            "repeated home comparison cannot establish matched-compute superiority, retention or unseen transfer.",""]


def render(doc,a):
    p = doc["pooled"]
    names = ("R1","R2","R3","R4","Online","Positive","Nearest","Private")
    body = menus(doc,score)
    body[2] = ("Each entry is cumulative raw loss in bits per byte. Lower is better. A menu takes the first "
               "cheapest trajectory over all 200 support bytes and keeps that index for every query prefix. "
               "Native contains the seven original choices. Previous includes columns 0 through 34. Base extends "
               "Previous through Online. Full adds Graph. Null adds Shuffle graph. Restricted menus exclude the "
               "first six native options and retain neutral. No retrospective search enters a forward menu.")
    curves = [line.replace("Adapt","Graph").replace("_graph"," graph") for line in windows(doc)]
    out = ["# Learning which dependencies to activate","",opening(doc),"",
           f"Earlier support chose Graph on {p['full_graph_selected']} of 144 visits and on "
           f"{p['restricted_full_graph_selected']} without native paths. The corresponding counts for Shuffle graph "
           f"were {p['null_shuffle_graph_selected']} and {p['restricted_null_shuffle_graph_selected']}. Adding Graph "
           f"changed {p['full_changed_base']} whole forecast paths across 144 queries and saved "
           f"{p['forward_full_vs_base_pct']:+.6f}% of the original charge. At 200 bytes Graph cost "
           f"{p['graph_bpb200']:.6f} bits per byte, Online {p['online_bpb200']:.6f}, Local graph "
           f"{p['local_graph_bpb200']:.6f} and Random graph {p['random_graph_bpb200']:.6f}.","",
           *optima(doc,a),"","## Reading the controls","",
           "At each position the recipient predicts whether the bit changed from the preceding group. Each proposed "
           "parent is an earlier change bit. Every visit updates all conditional counts after disclosure, even if "
           "an edge was inactive. The recipient ranks candidates by earlier savings over the marginal. The leading "
           "parent's rank evidence, count support, disagreement with the marginal and proximity select a rule cell. "
           "Each graph policy averages widths 2 through 33 using earlier wire losses.","",
           "Marginal ignores parents. Winner and Runner use the first two ranks respectively. Nearest uses the preceding "
           "tick. Half averages Winner with Marginal. Matching uses the same position in the preceding group. "
           "Positive uses Winner only when its earlier advantage is positive. Online updates its table from earlier "
           "disclosures across all widths of this fragment, starting empty.","",
           "Graph fits a table on eight 128-byte segments, one from each other home. Shuffle graph permutes the "
           "table. Local graph fits on eight segments from the destination. Random graph rotates selected parents "
           "without changing the cell, action, degree or blend. Earlier [recurrence controls](../../carry/SCREEN.md) "
           "occupy columns 0 through 34, including Private and the foreign recurrence mixture Adapt. Marginal at "
           "column 35 duplicates XOR at 11. Memory6 uses transition program 60.","",
           *curves,"",*structure(doc,a),"",*exclusions(a),"",
           "## Expanding the history","",
           "Each round adds two earlier 128-byte fragments from each other home. It keeps the same query. Cell "
           "changes count differing actions across nine tables of 48 entries. Forecast changes count differing "
           "wire outputs across 14,400 ticks. The final four controls stay fixed. These repeated observations "
           "cannot establish sustained transfer across generations.","",
           *history(doc["history"],names,"Changed cells"),"",*destinations(doc,names),"",*body,
           *accounting(doc,a),
           "[Design](../SCREEN.md) · [Receipt](summary.json) · [Costs and digests](paths.npz) · [Generator](../report.py)"]
    return "\n".join(out)+"\n"


if __name__=="__main__":
    from edges.verify import verify
    doc = verify()
    with np.load(screen.DEST/"paths.npz",allow_pickle=False) as a:
        write(screen.DEST/"RESULTS.md",render(doc,a))
