"""Generate the interleaved history tables from the verified public archive."""
import numpy as np

from innovation.report import interval
from interleave import score
from interleave.screen import DEST
from interleave.verify import verify
from pooling.report import destinations,history,opening
from renewal.report import menus,write
from roles.report import windows


def bounds(doc):
    p = doc["pooled"]
    threshold = "reached" if doc["decision"]=="implement" else "missed"
    lo,hi = doc["omit_ranges"]["bit_pct"]
    return ["## Two kinds of hindsight","",
            f"The [registered whole-path search](../SCREEN.md) **{threshold} the 2% threshold**. "
            "It adds the online and frozen foreign mixtures and every one of the 25 individual switching paths, each in both modes. "
            f"Each visit gets a free fallback to Base. The savings were {p['raw_opportunity_pct']:.6f}% of raw pooled loss.","",
            f"Choosing the cheaper of Shared and Split after each bit was disclosed saved **{p['bit_pct']:.6f}%** of the original charge "
            f"and improved {p['bit_improved']} of 144 queries. The seed interval was {interval(doc['paired_95']['bit_pct'])} and the "
            f"panel interval {interval(doc['grouped_95']['bit_pct'])} percent. Dropping each home gave [{lo:+.6f}, {hi:+.6f}] percent.","",
            "The bitwise comparison holds blending mode fixed throughout the query and retains free fallback. It bounds every convex "
            "switch between these two rounded endpoint predictions under that restriction. It cannot authorize a learner. "
            "Neither this choice nor the individual grid columns entered any support menu."]


def exclusions(a):
    out = ["## Equal-size spacing exclusions","",
           "Each row omits four spacings and their three depths, leaving 84 paths in the uniform private mixture. "
           "All retains all 96. Rates use raw cumulative query bits per byte. A positive change means that removing those "
           "spacings increased cost relative to the corresponding complete bank. Brackets give the range of paired changes after "
           "dropping each destination in turn. Shared and Split have one deterministic query per home across all seeds.",""]
    for mode,name in enumerate(("Shared","Split")):
        k = score.MENUS["solo_"+name.lower()][0]
        complete = a["costs"][0,:,1,k]/score.PREFIX
        removed = a["removed"][:,1,mode]/score.PREFIX
        out.extend([f"### {name}","",
                    "| Remainder | Omitted spacings | 25 bytes | 100 bytes | 200 bytes |",
                    "| --- | --- | ---: | ---: | ---: |",
                    "| All | None | "+" | ".join(f"{v:.6f}" for v in complete.mean(axis=0))+" |"])
        for r in range(8):
            omitted = ", ".join(str(s) for s in range(2,34) if s%8==r)
            rates = " | ".join(f"{x:.6f}" for x in removed[:,r].mean(axis=0))
            out.append(f"| {r} | {omitted} | {rates} |")
        out.extend(["","| Remainder | Change at 25 | Change at 100 | Change at 200 |",
                    "| --- | ---: | ---: | ---: |"])
        for r in range(8):
            change = removed[:,r]-complete
            omit = (change.sum(axis=0)-change)/8
            row = [f"{m:+.6f} [{lo:+.5f}, {hi:+.5f}]" for m,lo,hi in
                   zip(change.mean(axis=0),omit.min(axis=0),omit.max(axis=0),strict=True)]
            out.append(f"| {r} | "+" | ".join(row)+" |")
        out.append("")
    out.append("This intervention removes candidate spacings. Other retained histories can still include observations at "
               "distances divisible by a removed spacing. Encoding and periodic structure remain possible explanations.")
    return out


def accounting(doc):
    w = doc["physical"]
    wake = doc["wake"]
    return ["## Physical work and checkpoint checks","",
            f"The study used **{doc['cpu_s']:.2f} CPU seconds** and **{doc['elapsed_s']:.2f} elapsed seconds** including "
            "historical fitting, both private fragments, candidate search, diagnostics and restart. Counts describe calculation "
            "sizes. A mixture term is one input to a weighted forecast.","",
            f"* The sandbox ran {w['native_visits']:,} visits. The judge compared {w['compared_packets']:,} full packets across two schedules. "
            f"The seed 16 restart at support byte 81 reproduced all {wake['next_predictions']:,} remaining packets and the synchronized state. "
            f"Native work totaled {doc['steps_with_wake']:,} neuron steps including {wake['steps']:,} for the restart.",
            f"* The {w['training_segments']} training segments and {w['recipient_segments']} recipient fragments yielded "
            f"{w['channel_forecasts']:,} channel forecasts across both layouts. Shared and Split used {w['mode_terms']:,} terms. "
            f"Phase used {w['phase_terms']:,} terms. The switch grid produced {w['switch_forecasts']:,} forecasts.",
            f"* Preparing the top-four control generated {w['top_bank_terms']:,} lag forecasts, "
            f"reindexed {w['top_reindexed']:,} earlier entries and computed {w['top_suffix_codes']:,} suffix predictions.",
            f"* Prior fitting priced {w['fit_prices']:,} historical forecasts. The comparison used {w['priors']:,} fitted priors "
            f"including 36 for growing histories, plus {w['permutations']:,} permutations. History reporting recomputes those 36 priors. "
            "Each prior uses 25 binary64 weights, or 200 bytes before private state and workspace.",
            f"* Online switching mixtures used {w['posterior_terms']:,} terms including growing histories. Frozen mixtures used "
            f"{w['frozen_terms']:,}. The judge priced {w['external_prices']:,} external predictions including the grid and bitwise choices "
            f"plus {w['history_prices']:,} growing-history predictions. Spacing exclusions used {w['exclusion_terms']:,} terms and "
            f"{w['exclusion_prices']:,} final prices.",
            "* The original denominator adds 5,504 program bits and 51,200 steps at 1/65,536 bit per step to pooled raw loss per query. "
            "The optimistic decision waives additional fitting, support, search, storage and evaluation costs. These repeated home "
            "comparisons establish no matched-compute superiority, retention or generalization to new kinds.",""]


def render(doc,a):
    p,z = doc["pooled"],doc["history"]
    names = ("R1","R2","R3","R4","Private","Shared","Split","Phase")
    display = dict(z,switches=[f"{v:.6f}" for v in z["switches"]])
    effective = ", ".join(f"{v:.3f}" for v in z["effective"])
    body = menus(doc,score)
    body[2] = ("Each row gives cumulative raw loss in bits per byte. Lower is better. Each menu takes the first cheapest "
               "trajectory on all 200 support bytes and keeps it at each query prefix. Solo excludes the delayed blend. Base "
               "includes the seven original options, Top4, Phase, Shared, Split, Never, Half and Private. Full adds Adapt. "
               "Null adds Shuffle. Restricted retains only standalone external options and neutral half.")
    out = ["# Learning when interleaved sequences can share counts","",opening(doc),"",
           f"Earlier support chose Adapt in {p['full_adapt_selected']} of 144 visits with the full reference and "
           f"{p['restricted_full_adapt_selected']} without native options. Full changed {p['full_changed_base']} query trajectories "
           f"relative to Base. The signed saving was {p['forward_full_vs_base_pct']:+.6f}% of the original charge. "
           f"Standalone 200-byte losses were {p['solo_adapt_bpb200']:.5f} bits per byte for Adapt, "
           f"{p['solo_private_bpb200']:.5f} for Private, {p['solo_shared_bpb200']:.5f} for Shared and "
           f"{p['solo_split_bpb200']:.5f} for Split.","",
           *bounds(doc),"","## What the controls measure","",
           "Top4 uses the four highest ranked private lags. Phase estimates separate marginal rates. Shared pools counts for "
           "the same ordered context across channels of a spacing. Split conditions on both channel and ordered context. "
           "Each spacing from 2 through 33 has depths 1, 2 and 4 in Shared and Split. Each mixture learns from prior disclosures.","",
           "Never starts with equal probabilities of the two modes and updates their probabilities with zero transition rates. "
           "Half always averages the two endpoints. Private adapts over all 25 switching rules starting uniformly. "
           "Adapt uses exactly those rules with a starting distribution learned on the other eight homes. Shuffle permutes "
           "that distribution. Local uses an equal volume of destination history.","",
           "Frozen keeps the initial foreign weights while individual switch paths continue to learn. Hard uses the most probable "
           "initial rule. Scramble learns foreign weights on balanced permutations of channel visits. Random private uses "
           "the same scrambled forecasts starting uniformly. A delayed blend averages the rounded code and pooled slot 14, ties up.","",
           f"Of {doc['distinct_query']+doc['duplicate_query']:,} forward-eligible query trajectories, {doc['duplicate_query']:,} "
           "repeated another path within a visit. Across support and query including all diagnostic paths, "
           f"{doc['duplicate_within']:,} of {doc['distinct_within']+doc['duplicate_within']:,} trajectories were duplicates. "
           "A match uses the digest of all 1,600 wire codes. The switch grid includes Never and the choice made by Hard.","",
           *windows(doc),"",*exclusions(a),"",
           "## History intervention","",
           "Each step adds two 128-byte segments per other home. The scale of the average historical loss remains fixed and the "
           "query stays unchanged. Prior movement is the mean sum of absolute weight changes over nine homes. Changed forecasts "
           "count wire differences out of 14,400 query ticks. All paths here are standalone. The last four controls keep constant history.","",
           f"The effective numbers of rules in rounds one through four were {effective}. Each is the mean across destinations "
           "of the reciprocal of the sum of squared initial weights. These deterministic comparisons cannot establish "
           "sustained transfer across generations.","",
           *history(display,names,"Prior movement"),"",*destinations(doc,names),"",
           *body,*accounting(doc),
           "[Design](../SCREEN.md) · [Receipt](summary.json) · [Costs and digests](paths.npz) · [Generator](../report.py)"]
    return "\n".join(out)+"\n"


if __name__=="__main__":
    doc = verify()
    with np.load(DEST/"paths.npz",allow_pickle=False) as a:
        write(DEST/"RESULTS.md",render(doc,a))
