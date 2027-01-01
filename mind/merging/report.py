"""Render the registered merging comparison entirely from published evidence."""
import numpy as np

from innovation.report import HOMES
from merging import score
from pooling.report import destinations,history,opening
from renewal.report import menus,write
from roles.report import windows


def search(doc,a):
    p = doc["pooled"]
    decision = "reached" if doc["decision"]=="implement" else "missed"
    out = ["## Exhaustive opportunity","",
           f"The [primary test](../SCREEN.md) **{decision} 2%** before rounding. For each whole query "
           f"we expanded the best of columns 0–69 with Merge and the least costly of 256 masks, "
           f"retaining free fallback. This reduced summed loss from {p['ref_bits']:.3f} "
           f"to {p['oracle_bits']:.3f} bits. The raw comparison uses {p['pool_bits']:.3f} pooled "
           f"bits and gives {p['raw_opportunity_pct']:.6f}% savings. The gate instead uses the "
           "original charge. Only the registered common masks are covered.","",
           "Every mask forecasts all 1,600 ticks in order. Hindsight uses the smallest mask among "
           "exact minima after observing the complete fragment. It is excluded from support decisions "
           "and from all fitting. Paths count distinct forecasts by digest. Training counts sum distinct "
           "paths within each of the eight historical segments for that home. Costs are bits per byte.","",
           "| Home | Training paths / 2,048 | Support paths / 256 | Best mask | Loss | Query paths / 256 | Best mask | Loss |",
           "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |"]
    for w,name in enumerate(HOMES):
        cells = [name,str(a["train_unique"][w].sum())]
        for j in range(2):
            best = int(a["grid"][w,j].argmin())
            loss = a["trace"][w,j,best,2]/200
            cells.extend((str(len(set(a["tags"][w,j]))),str(best),f"{loss:.6f}"))
        out.append("| "+" | ".join(cells)+" |")
    return out


def counts(a,masks):
    """Project the accepted cells onto private pair outcomes, before width averaging."""
    active = ((masks[...,None]>>np.arange(8))&1)
    totals = (active[...,None]*a["stats"][:,1]).sum(axis=-2)
    savings = (active*a["gains"][:,1]).sum(axis=-1)
    return totals,savings


def pairs(doc,a):
    masks,h = a["masks"][:,:,1],a["hashes"][:,:,1]
    out = ["## Do the accepted pairs help?","",
           "Each pair is evaluated at its own width in the following block against the same two "
           "contexts kept separate. Accepted counts include pairs that were never visited. A used pair "
           "is harmful if it costs strictly more, helpful if strictly less, and otherwise tied. Ticks "
           "count observations of either member of an accepted pair. Savings sum raw bits across those "
           "observations at all widths, before mixing. They cannot be added to final forecast savings. "
           "Totals span all 144 query visits, including repetitions.","",
           "| Method | Distinct masks | Accepted | Used | Harmful | Helpful | Ticks | Bits saved | Same mask as Merge | Same path as Merge |",
           "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |"]
    rules = [(i,np.full((16,9),m)) for i,m in enumerate((0,255,170,204),66)]
    rules += [(col,masks[:,:,k]) for k,col in enumerate((70,71,72,74,75))]
    for col,rule in rules:
        total,savings = counts(a,rule)
        label = score.LABELS[col].replace("_"," ").capitalize()
        summary = " | ".join(f"{x:,}" for x in total.sum(axis=(0,1)))
        same = np.count_nonzero(rule==masks[:,:,0])
        paths = np.count_nonzero(h[:,:,col]==h[:,:,70])
        out.append(f"| {label} | {len(np.unique(rule))} | {summary} | {savings.sum():+.3f} | {same} | {paths} |")
    accepted,savings = counts(a,masks[:,:,0])
    same = np.count_nonzero(h[:,:,73]==h[:,:,70])
    matches = np.any(h[:,:,:70]==h[:,:,70,None],axis=-1).sum()
    out.extend(["",
        f"Random pairs repartitioned the same endpoints. Of {accepted[...,0].sum():,} accepted pairs "
        f"on query, {a['changed'][:,:,1].sum():,} changed partners. Random pairs reproduced "
        f"{same} of 144 Merge query paths. On support {a['changed'][:,:,0].sum():,} pairs changed and "
        f"{np.count_nonzero(a['hashes'][:,:,0,73]==a['hashes'][:,:,0,70])} of 144 paths were unchanged.","",
        f"Merge duplicated a Base option on {matches} of 144 queries. Among causal choices "
        f"{doc['duplicate_query']:,} of {144*76:,} query paths and {doc['duplicate_causal']:,} of "
        f"{288*76:,} combined support and query paths repeated another within the same visit. With "
        f"the retrospective winner included, {doc['duplicate_within']:,} of {288*77:,} repeated.","",
        "### Foreign decisions by paired query","",
        "The original seed and the seed eight places later use the same training panel. Each row "
        "reports one copy. A mask is a decimal integer with the lowest decision bit first.","",
        "| Home | Seeds | Mask | Accepted | Used | Harmful | Helpful | Ticks | Bits saved |",
        "| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |"])
    for w,name in enumerate(HOMES):
        for k in range(8):
            values = " | ".join(f"{x:,}" for x in accepted[k,w])
            out.append(f"| {name} | {k+1}, {k+9} | {masks[k,w,0]} | {values} | {savings[k,w]:+.3f} |")
    return out


def interpretation(doc):
    h = doc["history"]
    late = [doc["windows"][key][-1]["seed"]["mean"] for key in ("validation","local_merge")]
    x,y,z = h["adjacent"]
    passed = "met" if min(late)>0 and 0<x<=y<=z else "missed"
    return (f"Merge **{passed} the exploratory transfer criterion**. Over bytes 101–200 it saved "
            f"{late[0]:+.6f} bits per byte against private validation and {late[1]:+.6f} against "
            f"historical local fitting. The three successive changes in mean prefix loss saved "
            f"{x:+.6f}, {y:+.6f} and {z:+.6f} bits per byte. Both late comparisons must favor Merge "
            "and all three gains must be positive and nonshrinking. This pattern cannot change eligibility.")


def accounting(doc,a):
    w,wake = doc["physical"],doc["wake"]
    measured = a["stats"][...,4].sum()+a["train_stats"][...,4].sum()
    masks = a["masks"][...,0]
    accept = (masks[...,None]>>np.arange(8))&1
    random_ticks = (accept*a["stats"][...,4]).sum()
    random_pairs = (accept*a["stats"][...,0]).sum()
    out = ["## Computation, memory and restart","",
           f"The receipt records **{doc['cpu_s']:.2f} CPU seconds** and **{doc['elapsed_s']:.2f} elapsed "
           f"seconds** for preparation, fitting, searches, visits, growth, scoring and restart. The final "
           f"invocation reused {len(doc['reused'])} seed checkpoints. CPU includes reused seed measurements. "
           "Elapsed time covers the final invocation. Earlier donor training, standalone checks and report "
           "generation are separate. A mixture term means one member contributing to one forecast.","",
           "Across all widths and proposal boundaries, the gap excludes overlapping raw observations. "
           "Each matched validation tick has two wire prices, one separate and one combined. Candidate "
           "edges compare eight smoothed categories each. Block ticks sum all ticks after the first "
           "decision boundary over widths. The masks operate on the same proposals.","",
           "| Stage | Fragments | Proposal windows | Candidate edges | Validation ticks | Matched ticks | Validation prices | Pairs | Block ticks |",
           "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |"]
    for name,key in (("History","train_work"),("Support and query","work")):
        work = a[key].reshape(-1,6)
        proposals,edges,validation,paired,proposed,ticks = work.sum(axis=0)
        out.append(f"| {name} | {len(work)} | {proposals:,} | {edges:,} | {validation:,} | "
                   f"{paired:,} | {2*paired:,} | {proposed:,} | {ticks:,} |")
    out.extend(["",
        f"* The sandbox ran {w['native_visits']:,} visits and checked {w['compared_packets']:,} packets "
        f"under two schedules. Restarting seed {wake['seed']} after support byte 81 reproduced all "
        f"{wake['next_predictions']:,} remaining predictions and synchronized state. The total was "
        f"{doc['steps_with_wake']:,} neuron steps including {wake['steps']:,} for the restart.",
        f"* Before width averaging, classifying harm and benefit required {2*measured:,} additional "
        f"wire prices over {measured:,} matched ticks. Random repartitioning across support and query "
        f"covered {random_pairs:,} accepted pairs with {random_ticks:,} matched ticks.",
        f"* New private banks covered {w['width_ticks']:,} width ticks and {w['bank_codes']:,} "
        f"member codes. Training searched {w['training_segments']*256:,} masks with {w['train_terms']:,} "
        f"mixture terms and {w['train_prices']:,} prices. The historical and growing comparisons used "
        f"{w['fits']:,} fits and {w['permutations']:,} shuffles.",
        f"* Recipient searches used {w['recipient_segments']*256:,} masks, {w['recipient_terms']:,} "
        f"mixture terms, {w['grid_prices']:,} grid prices, {w['trace_prices']:,} prices for prefix "
        f"curves and {w['winner_checks']:,} winner checks. Private baselines used {w['private_terms']:,} "
        f"terms and random pairing used {w['random_terms']:,}. The judge scored {w['external_prices']:,} "
        f"external predictions including {w['inherited_prices']:,} inherited predictions.",
        f"* The [cause controls](../../causes/README.md) used {w['cause_codes']:,} latent forecasts, "
        f"{w['cause_configurations']:,} configuration terms, {w['cause_updates']:,} updates, "
        f"{w['cause_background_codes']:,} independent forecasts, {w['cause_decisions']:,} residual tests, "
        f"{w['cause_gram_products']:,} Gram products and {w['cause_pairs']:,} pair comparisons. "
        f"They used {w['cause_private_terms']:,} private and {w['cause_fitted_terms']:,} fitted terms, "
        f"{w['cause_fits']:,} fits, {w['cause_permutations']:,} shuffles, {w['cause_mask_reads']:,} "
        f"historical mask reads and {w['cause_schedule_checks']:,} schedule checks.",
        f"* Span used {w['span_likelihood_terms']:,} likelihood contributions, {w['span_fits']:,} "
        f"fits and {w['span_terms']:,} terms. Graph controls used {w['graph_edges']:,} edges in "
        f"{w['graph_padded']:,} padded slots, {w['graph_fits']:,} fits, {w['graph_private_prices']:,} "
        f"private prices and {w['graph_terms']:,} terms. Recurrence used {w['recurrence_bank']:,} "
        f"forecasts, {w['recurrence_fits']:,} fits and {w['recurrence_terms']:,} terms.",
        f"* Channels used {w['channel_codes']:,} forecasts. Ranked controls used {w['top_bank_terms']:,} "
        f"lag forecasts, {w['top_reindexed']:,} reindexed entries and {w['top_suffix_codes']:,} suffix predictions.",
        f"* One transferred rule occupies one byte. A 1,600-bit recipient uses {1600*32*5*4:,} bytes "
        f"for its bank of five codes per width, {1600*32:,} for cell indices and {1600*256*4:,} for "
        f"the external policy table. Its random-pair replay cache retains the separate count history "
        f"at all widths, another {1600*sum(range(2,34))*4*2*2:,} bytes. These sizes exclude other "
        "controls, scratch space, metadata and container overhead. Public arrays occupy "
        f"{sum(x.nbytes for x in a.values()):,} bytes before compression.",
        "* The charge includes pooled raw query loss, 5,504 program bits per visit and 51,200 steps "
        "at 1/65,536 bit per step. This optimistic comparison waives extra fitting, support, inference, "
        "search, storage and selection. Familiar streams cannot establish retention, transfer at "
        "equal compute or generalization to unseen kinds.",""])
    return out


def render(doc,a):
    p,h = doc["pooled"],doc["history"]
    names = ("R1","R2","R3","R4","Separate","Always merge","Validation","Distance","Local merge")
    curves = [s.replace("Adapt","Merge").replace(", with no delayed blend","").replace("_"," ")
              for s in windows(doc)]
    body = menus(doc,score)
    body[2] = ("Loss is in raw bits per byte. Lower is better. The first least costly method on "
               "the full 200 support bytes remains fixed through all query prefixes. Native contains "
               "the original seven methods and Previous contains columns 0–62. Base adds the seven "
               "private change controls. Full adds Merge to Base. Null adds Shuffle merge to Base. "
               "Restricted menus drop the first six native controls and keep neutral.")
    changed = ", ".join(str(v) for v in h["rule_changes"])
    out = ["# Merging histories with similar continuations","",opening(doc),"",
           f"Support selected Merge {p['full_merge_selected']} times in 144 visits and "
           f"{p['restricted_full_merge_selected']} times with six native choices removed. "
           f"The corresponding shuffled counts were {p['null_shuffle_merge_selected']} and "
           f"{p['restricted_null_shuffle_merge_selected']}. Full changed {p['full_changed_base']} "
           f"query paths and saved {p['forward_full_vs_base_pct']:+.6f}% against Base.","",
           interpretation(doc),"",*search(doc,a),"","## How to read the comparisons","",
           "A private state records position at one width and the two preceding changes. Each change "
           "is a bit relative to its predecessor one width earlier. After 256 ticks, then every 256 ticks, "
           "the recipient pairs states whose observed three-change continuations had similar distributions. "
           "A later, disjoint part of the past compares pooled and separate estimates. An accepted pair "
           "shares counts for the next block. Private observations stay local. At every tick the 32 widths "
           "from 2 to 33 are weighted by earlier losses. The first 25 bytes precede any merge.","",
           "Global, phase and suffix changes use simple counts. Separate never merges. Always merge "
           "accepts every proposed pair. Validation requires a strict gain on the earlier validation "
           "period and Distance requires total variation at most one quarter. Merge learns eight decisions "
           "from one 128-byte fragment in each other home. Local merge fits on eight historical destination "
           "fragments. Shuffle merge permutes the rule bits. No validation and No distance turn off the "
           "respective decision input, retaining the same candidate pairs. Random pairs keeps the same "
           "accepted endpoints and changes their partners.","",
           *curves,"",*history(h,names,"Changed bits"),"",
           f"Each round adds two earlier 128-byte fragments from each other home. The three transitions "
           f"changed {changed} of nine masks respectively. Changes count flipped bits out of 72 and "
           "changed forecasts out of 14,400. The same queries recur. The five private or local controls "
           "remain fixed.","",*destinations(doc,names),"",*pairs(doc,a),"",*body,*accounting(doc,a),
           "[Design](../SCREEN.md) · [Receipt](summary.json) · [Evidence](paths.npz) · [Generator](../report.py)"]
    return "\n".join(out)+"\n"


if __name__=="__main__":
    from merging.screen import DEST
    from merging.verify import verify
    summary = verify(private=False)
    with np.load(DEST/"paths.npz",allow_pickle=False) as archive:
        write(DEST/"RESULTS.md",render(summary,archive))
