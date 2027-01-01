"""Rebuild the home tables for reassignment of predictive lags."""
import numpy as np

from innovation.report import interval
from pooling.report import destinations,history,opening
from renewal.report import menus,write
from roles import score
from roles.screen import BANKS,DEST
from roles.verify import verify


def bounds(doc,a):
    costs = a["costs"][:,:,1,:,-1]
    ref = costs[:,:,list(score.MENUS["base"])].min(axis=2)
    out = ["## Three retrospective bounds","",
           "Each row gives free fallback to the same best whole-query Base path. Each added strategy can use one blending mode throughout the query. "
           "All masks index the six dynamically reassigned lags. A fixed mask can therefore refer to different physical lags from one block to the next.","",
           "| Rule | Queries improved | Charged savings | Seed 95% | Panel 95% | Drop one home |",
           "| --- | ---: | ---: | ---: | ---: | ---: |"]
    for label,k in (("Fixed","fixed_pct"),("Cell","opportunity_pct"),("Block","block_pct")):
        i = score.LABELS.index(label.lower()+"_solo")
        improved = np.count_nonzero(costs[:,:,i:i+2].min(axis=2)<ref)
        lo,hi = doc["omit_ranges"][k]
        out.append(f"| {label} | {improved} | {doc['pooled'][k]:.6f}% | {interval(doc['paired_95'][k])} | "
                   f"{interval(doc['grouped_95'][k])} | [{lo:+.5f}, {hi:+.5f}] |")
    out.extend(["","Fixed selects one of 64 masks for the whole query. Cell selects one mask for each occupied evidence cell and alone determines eligibility. "
                "Block can choose after observing each block. It bounds any policy using these masks at the same boundaries and one blending mode. "
                "Its scope excludes changes within a block and other predictors. All six retrospective paths were independently repriced. "
                "None entered support selection. Intervals and omission ranges here are percentages of the original charge."])
    return out


def windows(doc):
    out = ["## Standalone adaptation over disjoint windows","",
           "Raw bits saved per byte by Adapt against each control, with no delayed blend. A positive difference favors Adapt. "
           "Intervals are descriptive paired 95% t intervals. Seeds eight apart share the same historical panel, and all panels share the same destinations.","",
           "| Control | Bytes | Savings | Seed 95% | Panel 95% | Drop one home | Seed wins |",
           "| --- | --- | ---: | ---: | ---: | ---: | ---: |"]
    for name,rows in doc["windows"].items():
        for label,row in zip(("First 25","Next 75","Last 100"),rows,strict=True):
            s = row["seed"]
            lo,hi = row["omit"]
            out.append(f"| {name.capitalize()} | {label} | {s['mean']:+.6f} | {interval(s)} | "
                       f"{interval(row['panel'])} | [{lo:+.5f}, {hi:+.5f}] | {s['wins']} |")
    return out


def rankings(a):
    out = ["## How often did the selected lags change?","",
           "Each row uses nine fragments once. Each fragment has 13 blocks and 12 transitions. Changed orders include any change among the first six lags. "
           "Changed sets ignore permutations. Position changes count each reassigned rank separately. The last two columns count candidates before applying any mask.","",
           "| Phase | Bank | Changed orders / 108 | Changed sets / 108 | Position changes / 648 | Multiples of 8 / 702 | Blocks with one or more / 117 |",
           "| --- | --- | ---: | ---: | ---: | ---: | ---: |"]
    for j,phase in enumerate(("Support","Query")):
        for b,name in enumerate(("Dynamic","Absolute","Anchored","Excluded")):
            lags = a["lags"][:,j,b]
            diff = lags[:,1:]!=lags[:,:-1]
            ordered = np.sort(lags,axis=2)
            sets = (ordered[:,1:]!=ordered[:,:-1]).any(axis=2)
            aligned = lags%8==0
            out.append(f"| {phase} | {name} | {diff.any(axis=2).sum()} | {sets.sum()} | {diff.sum()} | "
                       f"{aligned.sum()} | {aligned.any(axis=2).sum()} |")
    return out


def occupancy(a):
    out = ["## Evidence cell occupancy","",
           "Each phase has 117 blocks across the nine homes. Absolute and Anchored use Dynamic cells. Excluded recomputes its cells. "
           "The last two columns count visits to an empty training cell across all 1,872 paired query blocks for each bank. "
           "An empty cell defaults to mask zero. An occupied cell can also prefer zero.","",
           "| Cell | Dynamic support | Dynamic query | Excluded support | Excluded query | Dynamic untrained | Excluded untrained |",
           "| ---: | ---: | ---: | ---: | ---: | ---: | ---: |"]
    counts = []
    missing = []
    for bank in (0,3):
        cells = a["cells"][:,:,bank]
        counts.extend(np.bincount(cells[:,j].ravel(),minlength=16) for j in (0,1))
        # Every wire price is strictly positive. A zero charge for mask 0
        # therefore identifies an unused cell within a training segment.
        visited = a["training"][:,:,bank,:,0]>0
        other = visited.sum(axis=0)[None,:,:]-visited.astype(int)
        absent = (other==0).sum(axis=1)
        query = np.array([np.bincount(row,minlength=16) for row in cells[:,1]])
        missing.append(2*(absent*query).sum(axis=0))
    columns = np.stack(counts+missing)
    for i,row in enumerate(columns.T):
        out.append(f"| {i} | "+" | ".join(str(v) for v in row)+" |")
    out.append("| Total | "+" | ".join(str(v) for v in columns.sum(axis=1))+" |")
    return out


def widths(a):
    actions = a["actions"][:,:,1]
    labels = ("Private","Absolute","Anchored","Adapt","Shuffle","Local","Excluded","Global",
              "Fixed solo","Fixed blend","Cell solo","Cell blend","Block solo","Block blend")
    out = ["## Mask widths used on the query","",
           "Each row counts 1,872 mask decisions across 144 queries. The last block contains 64 ticks and counts once. "
           "Width is the number of selected positions. The final column counts blocks where at least one selected lag is a multiple of eight. "
           "The first seven Top rows use fixed widths. The last six rows are hindsight diagnostics.","",
           "| Rule | 0 | 1 | 2 | 3 | 4 | 5 | 6 | Mean width | Blocks selecting a multiple of 8 |",
           "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |"]
    rows = [(f"Top{k}",0,np.full_like(actions[:,:,0],(1<<k)-1)) for k in range(7)]
    rows.extend((name,b,actions[:,:,i]) for i,(name,b) in enumerate(zip(labels,(*BANKS,0,0,0,0,0,0),strict=True)))
    masks = 1<<np.arange(6)
    for name,b,values in rows:
        selected = (values[...,None]&masks)!=0
        widths = selected.sum(axis=-1)
        aligned = (selected & (a["lags"][:,1,b]%8==0)).any(axis=-1)
        counts = " | ".join(str(v) for v in np.bincount(widths.ravel(),minlength=7))
        out.append(f"| {name} | {counts} | {widths.mean():.3f} | {aligned.sum()} |")
    return out


def accounting(doc):
    w = doc["physical"]
    wake = doc["wake"]
    return ["## Work and restart checks","",
            f"The screen recorded **{doc['cpu_s']:.2f} CPU seconds** and **{doc['elapsed_s']:.2f} elapsed seconds**. "
            "These measurements include fitting, boundary reindexing, retrospective search, evaluation, history comparisons and restart.","",
            f"* Native execution used {w['native_visits']:,} visits and compared {w['compared_packets']:,} packets under two schedules. "
            f"The restart after byte 81 matched all {wake['next_predictions']:,} subsequent packets and the synchronized state. "
            f"Total native work was {doc['steps_with_wake']:,} neuron steps including {wake['steps']:,} restart steps.",
            f"* Shared preparation processed {w['training_segments']} historical segments and {w['recipient_segments']} private fragments. "
            f"It computed {w['ranking_scores']:,} lag strengths over {w['ranking_pairs']:,} earlier lag and outcome pairs. "
            f"Rebuilding counts involved {w['reindexed_entries']:,} past entries across the four banks. They produced {w['bank_codes']:,} forecasts "
            f"alongside {w['suffix_codes']:,} suffix predictions.",
            f"* Historical fitting priced {w['fit_prices']:,} predictions, with {w['panel_fits']:,} rule fits and {w['permutations']:,} permutations. "
            f"Private learning priced {w['private_prices']:,} predictions. The growing histories used {w['history_fits']} rule fits and "
            f"{w['history_prices']:,} predictions. The report reconstructs those history rules again to count changes.",
            f"* The six retrospective paths used {w['oracle_prices']:,} candidate prices and {w['oracle_replay']:,} independent replay prices. "
            f"The final judge priced {w['path_prices']:,} external path outputs, including the six retrospective paths.",
            "* The denominator charges pooled loss plus 5,504 program bits and 51,200 steps at 1/65,536 bit per step per query. "
            "The optimistic gate waives the extra fitting, storage, search and evaluation costs. Each table has 16 six-bit masks. "
            "The archive uses a byte per mask. Equal candidate counts across banks do not establish equal total execution cost, "
            "retention or transfer to unseen kinds.",""]


def render(doc,a):
    p = doc["pooled"]
    threshold = "missed" if doc["decision"]=="omit" else "reached"
    names = ("R1","R2","R3","R4","Private","Top1","Top3","Top6")
    body = menus(doc,score)
    body[2] = ("The lowest-loss path on the 200 support bytes remains fixed at each query prefix. Lower raw bits per byte are better. "
               "Solo excludes the delayed blend. Base includes the seven original options, four suffix controls, Top0 through Top6, "
               "Private, Absolute and Anchored. Full adds Adapt. Null adds Shuffle. Restricted menus retain neutral half and standalone external paths only.")
    out = ["# Transferring rules over predictive lag ranks","",opening(doc),"",
           f"The [registered cell search](../SCREEN.md) **{threshold} the 2% implementation threshold**. "
           f"The saving relative to raw pooled loss was {p['raw_opportunity_pct']:.6f}%.","",
           f"Earlier support selected the foreign addition in {p['full_adapt_selected']} of 144 visits with native options and "
           f"{p['restricted_full_adapt_selected']} of 144 without them. With the complete reference this changed "
           f"{p['full_changed_base']} query paths and saved {p['forward_full_vs_base_pct']:+.6f}% of the original charge. "
           f"At 200 bytes standalone Adapt used {p['solo_adapt_bpb200']:.5f} raw bits per byte, Private {p['solo_private_bpb200']:.5f}, "
           f"Absolute {p['solo_absolute_bpb200']:.5f} and Anchored {p['solo_anchored_bpb200']:.5f}.","",
           *bounds(doc,a),"","## Reading the controls","",
           "Two, Five and Eight use counts at fixed suffix depths. Suffix interpolates available depths through 24. "
           "Top0 through Top6 keep the first k currently ranked lags. Top0 is unconditional. Private fits a dynamic mask per cell from earlier completed blocks of this fragment.","",
           "Adapt learns masks on the other eight homes, then lets the recipient reassign ranks every 128 bits. "
           "Absolute fixes lags 1, 2, 4, 8, 16 and 32. Anchored locks the ranking once 128 bits have arrived. "
           "Excluded removes multiples of eight before ranking. Each of these four banks fits its own foreign table and rebuilds private counts at each boundary.","",
           "Shuffle permutes Adapt's cell actions. Local fits the same rule on an equal volume of earlier destination data. "
           "Global fits a single foreign mask across cells. A delayed blend averages the rounded standalone and pooled delayed wire codes with ties up.","",
           f"Of {doc['distinct_query']+doc['duplicate_query']:,} forward-eligible query paths, {doc['distinct_query']:,} were distinct within their visit and "
           f"{doc['duplicate_query']:,} repeated another forecast. Across both phases and all options including hindsight, "
           f"{doc['distinct_within']:,} were distinct and {doc['duplicate_within']:,} repeated. Identity requires all 1,600 wire codes to match.","",
           *windows(doc),"",*rankings(a),"",*occupancy(a),"",*widths(a),"",
           "## Expanding the historical sample","",
           "Each round adds two 128-byte historical segments per other home with the same private query. "
           "Changed cells count differences across nine tables of 16 entries. Changed forecasts count differing wire codes across 14,400 ticks. "
           "All rows use standalone paths. The four controls keep their history fixed. This descriptive comparison cannot establish the development wall.","",
           *history(doc["history"],names,"Changed cells"),"",*destinations(doc,names),"",
           *body,*accounting(doc),
           "[Design](../SCREEN.md) · [Receipt](summary.json) · [Costs and digests](paths.npz) · [Generator](../report.py)"]
    return "\n".join(out)+"\n"


if __name__=="__main__":
    doc = verify()
    with np.load(DEST/"paths.npz",allow_pickle=False) as a:
        write(DEST/"RESULTS.md",render(doc,a))
