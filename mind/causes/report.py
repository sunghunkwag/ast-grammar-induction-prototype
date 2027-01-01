"""Render the registered cause-growth screen from the verified public arrays."""

import numpy as np

from causes import score, screen
from innovation.report import HOMES, interval
from pooling.report import destinations, history, opening
from renewal.report import menus, write
from roles.report import windows


def _winner(grid,labels):
    i,j = divmod(int(grid.argmin()),32)
    return f"{labels[i]} / {j+2}"


def searches(doc,a):
    p = doc["pooled"]
    k = "restriction_bpb200"
    lo,hi = doc["omit_ranges"][k]
    verdict = "reached" if doc["decision"]=="implement" else "missed"
    out = ["## Three retrospective searches","",
           f"The [registered gate](../SCREEN.md) **{verdict} 2%** using unrounded prices. Starting from "
           "Base plus the first search, we add Growth and the second and third searches with free fallback. "
           f"Total loss was {p['ref_bits']:.3f} bits before expansion and {p['oracle_bits']:.3f} after. Savings relative "
           f"to the raw pooled {p['pool_bits']:.3f} bits were {p['raw_opportunity_pct']:.6f}%. "
           "This optimistic comparison covers the declared birth schedules and rules only.","",
           "Fixed chooses a method and width from None, One, Immediate and Threshold. Optimal chooses a "
           "width and either no birth or a birth after 8, 16, 32 or 64 complete groups. An unavailable birth uses One. "
           "Both searches break ties by the listed order then smallest width. Exhaustive chooses one of "
           "4,096 common rules for the online width mixture, breaking ties by lowest mask. Bit zero controls "
           "the lowest residual bin at the first stage. All three searches see the whole fragment. "
           "All stay outside support selection.","",
           f"On queries Fixed cost {p['fixed_bpb200']:.6f}, Optimal {p['optimal_bpb200']:.6f} and Exhaustive "
           f"{p['exhaustive_bpb200']:.6f} raw bits per byte. Fixed minus Optimal was {p[k]:+.6f} with seed "
           f"interval {interval(doc['paired_95'][k])}, panel interval {interval(doc['grouped_95'][k])} "
           f"and home omission range [{lo:+.6f}, {hi:+.6f}]. The two fixed-width menus differ, so their "
           "signed difference can disagree with savings after fallback.","",
           "Each search runs once per fragment. The table gives winners, raw bits per byte, distinct "
           "32-width decision vectors among all masks and distinct 1,600-code trajectories among those vectors.","",
           "| Fragment | Home | Fixed / width | Loss | Optimal / width | Loss | Mask | Loss | Vectors | Paths |",
           "| --- | --- | --- | ---: | --- | ---: | ---: | ---: | ---: | ---: |"]
    grid,search = a["grid"],a["search"]
    costs = a["costs"][0,:,:,61:64,2]/200
    for j,fragment in enumerate(("Support","Query")):
        for w,name in enumerate(HOMES):
            fixed = _winner(grid[w,j,:4],("None","One","Immediate","Threshold"))
            optimal = _winner(grid[w,j,4:],("Never",*screen.STAGES))
            mask,vectors,paths = search[w,j]
            left,right,all_rules = costs[w,j]
            out.append(f"| {fragment} | {name} | {fixed} | {left:.6f} | {optimal} | {right:.6f} | "
                       f"{mask} | {all_rules:.6f} | {vectors} | {paths} |")
    return out


def births(doc,a):
    rules,choices,h = a["rules"],a["choices"],a["hashes"]
    stats,bins = a["stats"],a["bins"]
    out = ["## Which decisions changed?","",
           "Each fragment and method has 144 rules and 4,608 width decisions. The first five counts "
           "give birth frequencies. Distinct gives the number of unique 12-bit rules. Equal rules, changed width "
           "decisions and equal wire trajectories compare each method with Growth on the same visit. "
           "Equal trajectories require matching digests across all 1,600 predictions.","",
           "| Fragment | Method | Never | 8 | 16 | 32 | 64 | Distinct | Equal rules | Changed widths | Equal paths |",
           "| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |"]
    overlap = ["### Do the patterns overlap at birth?","",
               "Count positions with proposed probability at least one half for the new cause. Shared "
               "positions also have probability at least one half for the first cause just before birth. "
               "Identical gives the number of births with exactly equal probability vectors. Repeated visits contribute "
               "repeated counts. Overlap alone cannot establish that either latent variable is meaningful.","",
               "| Fragment | Method | Births | High positions | Shared | Births with overlap | Identical |",
               "| --- | --- | ---: | ---: | ---: | ---: | ---: |"]
    for j,fragment in enumerate(("Support","Query")):
        threshold = np.stack([screen.policies.picks(b,screen.PRIVATE) for b in bins[:,j]])
        for i,label in enumerate(("Threshold","Growth","Shuffle growth","Local growth")):
            if i:
                rule = rules[:,:,j,i-1]
                picked = choices[:,:,j,i-1]
            else:
                rule = np.broadcast_to(screen.PRIVATE,(16,9,12))
                picked = np.broadcast_to(threshold,(16,9,32))
            frequency = " | ".join(map(str,np.bincount(picked.ravel(),minlength=5)))
            unique = len(np.unique(rule.reshape(-1,12),axis=0))
            equal = np.all(rule==rules[:,:,j,0],axis=2).sum()
            changed = np.count_nonzero(picked!=choices[:,:,j,0])
            same = np.count_nonzero(h[:,:,j,54+i]==h[:,:,j,55])
            out.append(f"| {fragment} | {label} | {frequency} | {unique} | {equal} | {changed} | {same} |")
            seed,w,width = np.nonzero(picked)
            birth = picked[seed,w,width]-1
            size,shared,identical = stats[w,j,width,birth].T
            overlap.append(f"| {fragment} | {label} | {len(size)} | {size.sum()} | {shared.sum()} | "
                           f"{np.count_nonzero(shared)} | {identical.sum()} |")
    matches = np.any(h[:,:,1,:55]==h[:,:,1,55:56],axis=2).sum()
    out.extend(["",*overlap,"",
                f"Growth reproduced a Base prediction path on {matches} of 144 queries. Among feasible "
                f"options {doc['duplicate_query']:,} of {144*61:,} query trajectories and "
                f"{doc['duplicate_causal']:,} of {288*61:,} support and query trajectories repeated another "
                f"option within the same visit. Including the three searches, {doc['duplicate_within']:,} "
                f"of {h.size:,} repeated. Duplicating a path cannot reduce a minimum.","",
                "The [synthetic tests](../../tests/test_causes_bank.py) exchange the two cause labels "
                "and require identical wire codes, permuted posterior masses and matching parameter updates "
                "after undoing the exchange. The hard update resolves exact ties by the first configuration. "
                "A separate intervention changes future observations at birth boundaries and checks the "
                "forecast through the first changed bit."])
    return out


def sensitivity(doc):
    p = doc["other_seven"]
    out = ["## Excluding speech and satellite together","",
           f"Across the remaining 112 visits the opportunity was {p['opportunity_pct']:.6f}% "
           f"with {p['improved']} strict improvements. Support selected Growth {p['full_growth_selected']} "
           f"times. Full saved {p['forward_full_vs_base_pct']:+.6f}% against Base and "
           f"{p['forward_full_vs_null_pct']:+.6f}% against Null. These percentages use only the "
           "remaining homes' charges. Positive window savings in bits per byte favor Growth.","",
           "| Control | Charged savings | First 25 | Next 75 | Last 100 |",
           "| --- | ---: | ---: | ---: | ---: |"]
    for name,rows in doc["windows"].items():
        gain = p[f"forward_growth_vs_{name}_pct"]
        vals = " | ".join(f"{np.delete(r['homes'],[0,7]).mean():+.6f}" for r in rows)
        out.append(f"| {name.replace('_',' ').capitalize()} | {gain:+.6f}% | {vals} |")
    return out


def accounting(doc,a):
    w,wake = doc["physical"],doc["wake"]
    vectors = int(a["search"][:,:,1].sum())
    gram,pairs = 0,0
    for repeats,n in ((72,1024),(18,1600)):
        for width in range(2,34):
            for g in screen.STAGES:
                if g*width<n:
                    gram += repeats*g*width*width
                    pairs += repeats*width*(width-1)//2
    return ["## Work and restart checks","",
            f"The receipt records **{doc['cpu_s']:.2f} CPU seconds** and **{doc['elapsed_s']:.2f} elapsed "
            "seconds** for preparation, fitting, support, query, searches, history, restart and scoring. "
            f"The final invocation reused {len(doc['reused'])} seed checkpoints. Recorded CPU includes those "
            "seed measurements. Elapsed time covers the final invocation. Earlier donor training, offline "
            "verification, tests and rendering are separate. A mixture term is one input to one forecast.","",
            f"* The sandbox ran {w['native_visits']:,} native visits and checked {w['compared_packets']:,} "
            f"packets under two schedules. Waking seed 16 after support byte 81 reproduced the next "
            f"{wake['next_predictions']:,} predictions and synchronized state. The total was "
            f"{doc['steps_with_wake']:,} neuron steps including {wake['steps']:,} restart steps.",
            f"* The {w['training_segments']} training segments and {w['recipient_segments']} recipient "
            f"fragments used {w['candidate_codes']:,} latent forecasts, {w['configuration_terms']:,} "
            f"configuration terms, {w['complete_updates']:,} group updates, {w['background_codes']:,} "
            f"independent forecasts and {w['decision_points']:,} residual tests. "
            f"The Gram matrices used {gram:,} products and the selector compared {pairs:,} position pairs.",
            f"* Fitting used {w['historical_prices']:,} historical wire prices, {w['fits']:,} paired and "
            f"growing fits and {w['permutations']:,} rule permutations. The history summary repeated 36 fits. "
            f"Private mixtures and their consistency check used {w['private_terms']:,} terms, paired methods "
            f"{w['fitted_terms']:,} and growing histories {w['history_terms']:,} with "
            f"{w['history_prices']:,} history prices.",
            f"* Two fixed-width searches priced {w['grid_prices']:,} predictions. Across fragments "
            f"{w['masks']:,} masks used {w['masks']*32*4:,} width and stage decisions. The "
            f"{vectors:,} distinct vectors summed across fragments used {vectors*1600*32:,} mixture terms "
            f"and {vectors*1600:,} wire prices. All three searches independently repriced {w['repriced']:,} "
            f"winning forecasts. The judge scored {w['external_prices']:,} external predictions.",
            f"* The [span controls](../../span/results/RESULTS.md) used {w['span_likelihood_terms']:,} "
            f"likelihood contributions, {w['span_fits']:,} fits and {w['span_terms']:,} mixture terms. "
            f"Graph controls examined {w['graph_edges']:,} edges in {w['graph_padded']:,} padded slots, "
            f"with {w['graph_fits']:,} fits, {w['graph_private_prices']:,} private prices and "
            f"{w['graph_terms']:,} mixture terms. Recurrence used {w['recurrence_bank']:,} forecasts, "
            f"{w['recurrence_fits']:,} fits and {w['recurrence_terms']:,} terms. All three reused pinned "
            "historical statistics.",
            f"* Channel controls produced {w['channel_codes']:,} forecasts. Ranked controls used "
            f"{w['top_bank_terms']:,} lag forecasts, {w['top_reindexed']:,} reindexed entries and "
            f"{w['top_suffix_codes']:,} suffix predictions.",
            f"* One foreign rule carries 12 bits, stored as 12 bytes. Evidence arrays use "
            f"{sum(x.nbytes for x in a.values()):,} bytes before compression. A recipient bank uses "
            f"{1600*32*19*4:,} bytes for codes alone. Search also keeps 3,200 bytes per distinct wire path "
            "in a fragment before container overhead.",
            "* The denominator charges pooled loss plus 5,504 program bits and 51,200 steps at 1/65,536 "
            "bit per step on each query. It waives extra fitting, support, search, inference, selection "
            "and storage. No home result establishes equal-compute transfer, retention or generalization "
            "to unseen domains.",""]


def render(doc,a):
    p = doc["pooled"]
    names = ("R1","R2","R3","R4","None","One","Immediate","Threshold","Local growth")
    body = menus(doc,score)
    body[2] = ("Each row gives cumulative query loss in raw bits per byte. Lower is better. Choose the "
               "first cheapest method over 200 support bytes and keep its index through every query prefix. "
               "Native contains the original seven choices. Previous contains columns 0 through 50. Base "
               "adds None through Threshold. Full adds Growth to Base and Null adds Shuffle growth to Base. "
               "Restricted menus remove the first six native options and keep neutral. The three retrospective "
               "searches never enter these menus.")
    curves = [line.replace("Adapt","Growth").replace(", with no delayed blend","").replace("_"," ") for line in windows(doc)]
    rounds = doc["history"]
    moves = ", ".join(map(str,rounds["choices"]))
    out = ["# Learning when to add a second cause","",opening(doc),"",
           f"Support selected Growth on {p['full_growth_selected']} of 144 visits and on "
           f"{p['restricted_full_growth_selected']} with six native options removed. Shuffle growth was "
           f"selected {p['null_shuffle_growth_selected']} and {p['restricted_null_shuffle_growth_selected']} "
           f"times respectively. Adding Growth changed {p['full_changed_base']} query paths and saved "
           f"{p['forward_full_vs_base_pct']:+.6f}% against Base. Growth used {p['growth_bpb200']:.6f} raw "
           f"bits per byte at 200 bytes, One {p['one_bpb200']:.6f}, Threshold {p['threshold_bpb200']:.6f} "
           f"and Local growth {p['local_growth_bpb200']:.6f}.","",
           *searches(doc,a),"","## Reading the controls","",
           "Each method models changes from the previous group, initially zero. Each latent cause can "
           "activate independently and change several positions. The noisy OR combines them with a background "
           "process. Every width from 2 to 33 starts fresh on support and query. Online averaging weights "
           "widths by earlier wire losses. None uses independent counts. One uses a single cause. Immediate "
           "starts with a second alternating pattern. Threshold adds a cause at the first residual score "
           "of at least two. The [previous menu](../../span/SCREEN.md) retains earlier controls.","",
           "Growth transfers only twelve decisions about when to add a cause. Backward induction on one "
           "128-byte fragment from each other home chooses whether to stop in each residual bin after "
           "8, 16, 32 or 64 groups. Private residuals determine the new pattern. Shuffle growth permutes "
           "the decisions. Local growth learns from eight earlier fragments of the destination. At Growth's "
           "birth times Random mask freezes a shuffled pattern, Exclusive forbids joint activation and Hard "
           "single also uses only the most likely configuration for updates.","",
           *curves,"",*sensitivity(doc),"",*births(doc,a),"",*history(rounds,names,"Changed rule bits"),"",
           "Each round adds two earlier 128-byte fragments from each other home. Rule changes count "
           f"flips out of 108 bits. The adjacent rounds changed {moves} birth decisions respectively "
           "out of 288 widths. Forecast changes count differing wire codes out of 14,400. The five controls "
           "stay fixed. These deterministic rounds revisit the same nine queries.","",
           *destinations(doc,names),"",*body,*accounting(doc,a),
           "[Design](../SCREEN.md) · [Receipt](summary.json) · [Costs and digests](paths.npz) · [Generator](../report.py)"]
    return "\n".join(out)+"\n"


if __name__=="__main__":
    from causes.verify import verify
    doc = verify(private=False)
    with np.load(screen.DEST/"paths.npz",allow_pickle=False) as a:
        write(screen.DEST/"RESULTS.md",render(doc,a))
