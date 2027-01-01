"""Rebuild the phrase study tables from the verified public archive."""
import numpy as np

from innovation.report import HOMES,interval
from phrases import score
from phrases.screen import DEST,FIXED
from phrases.verify import verify
from pooling.report import destinations,history,opening
from renewal.report import menus,write


def windows(doc):
    out = ["## When does the foreign prior help?","",
           "Standalone Adapt savings in raw bits per byte. Each row uses just the indicated query window. "
           "Positive values favor Adapt. The three controls share its parser bank. Prefix and Shadow also share the evolving weights. "
           "The descriptive 95% intervals use 16 paired seeds and eight paired training panels. Each panel recurs twice on the same nine destinations.","",
           "| Control | Bytes | Savings | Seed 95% | Panel 95% | Drop one home | Seed wins |",
           "| --- | --- | ---: | ---: | ---: | ---: | ---: |"]
    for name,rows in doc["windows"].items():
        for label,row in zip(("First 25","Next 75","Last 100"),rows,strict=True):
            s = row["seed"]
            lo,hi = row["omit"]
            out.append(f"| {name.capitalize()} | {label} | {s['mean']:+.6f} | {interval(s)} | "
                       f"{interval(row['panel'])} | [{lo:+.5f}, {hi:+.5f}] | {s['wins']} |")
    return out


def usage(doc,a):
    z = doc["history"]
    stats = a["stats"][:,1]
    top = a["weights"][:,:,1,0].argmax(axis=2)
    hard = stats[np.arange(9),top].reshape(-1,6)
    out = ["## Which phrases reached a later prediction?","",
           "Admissions and reused entries are totals across independent query dictionaries. Reuse counts each promoted string once "
           "if it later became a nonempty prefix at prediction time. Active ticks count every such prediction. "
           "Longest is the mean of the longest completed phrase lengths per query, in bits. Aligned is the percentage of completions at a multiple of eight ticks.","",
           "Hard uses the highest initial foreign mass for each paired visit. The four history rounds use the highest mass under each expanded prior. "
           "These diagnostics follow one mask at a time. The online mixture itself maintains all 64 parsers.","",
           "| Rule | Queries | Admitted | Reused | Reuse | Active ticks | Completed | Longest | Aligned |",
           "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |"]
    rows = [(name,9,stats[:,mask].sum(axis=0)) for name,mask in
            zip(("Never","Immediate","Second","Fourth"),FIXED,strict=True)]
    rows.append(("Hard",len(hard),hard.sum(axis=0)))
    rows.extend((f"R{i}",9,v) for i,v in enumerate(z["usage"],1))
    for name,n,(added,reused,active,complete,longest,aligned) in rows:
        rate = f"{100*reused/added:.2f}%" if added else "—"
        out.append(f"| {name} | {n} | {added:,} | {reused:,} | {rate} | {active:,} | "
                   f"{complete:,} | {longest/n:.2f} | {100*aligned/complete:.2f}% |")
    out.extend(["","### Rule with the highest initial mass by home","",
                "Hard lists the mask for each of the eight distinct training panels in order. The remaining columns use growing histories. "
                "Ties take the smaller mask number.","",
                "| Home | Hard | R1 | R2 | R3 | R4 |","| --- | --- | ---: | ---: | ---: | ---: |"])
    for w,name in enumerate(HOMES):
        panel = ", ".join(str(v) for v in top[:8,w])
        out.append(f"| {name} | {panel} | "+" | ".join(str(v) for v in z["top"][w])+" |")
    return out


def duplicates(doc,a):
    first = score.LABELS.index("mask_0_solo")
    h = a["hashes"][:,:,1,first:]
    diversity = np.array([len(set(row)) for row in h[0,:,::2]])
    return ["## Repeated forecasts","",
            f"The {doc['distinct_query']+doc['duplicate_query']:,} forward-eligible query trajectories include "
            f"{doc['duplicate_query']:,} duplicates within a visit. Counting both support and query with all search candidates, "
            f"{doc['duplicate_within']:,} of {doc['distinct_within']+doc['duplicate_within']:,} trajectories repeat another path. "
            "The exhaustive search repeats the four fixed masks by construction.","",
            f"Among the 64 standalone masks alone, distinct wire trajectories per query ranged from {diversity.min()} "
            f"to {diversity.max()} with a mean of {diversity.mean():.2f} over nine homes. "
            "The standalone bank is independent of seed. Identity uses all 1,600 forecast codes. "
            "Different instructions can coincide when a cell never affects a later prediction."]


def accounting(doc):
    w = doc["physical"]
    wake = doc["wake"]
    return ["## Fitting, search and evaluation work","",
            f"The screen recorded **{doc['cpu_s']:.2f} CPU seconds** and **{doc['elapsed_s']:.2f} elapsed seconds**. "
            "These measurements include historical fitting, candidate search, both private fragments, the four history rounds and the restart check.","",
            f"* The native comparison used {w['native_visits']:,} visits and checked {w['compared_packets']:,} complete packets across two schedules. "
            f"At byte 81 the restart reproduced all {wake['next_predictions']:,} subsequent packets and the synchronized final state. "
            f"Native work totaled {doc['steps_with_wake']:,} neuron steps including {wake['steps']:,} restart steps.",
            f"* Shared preparation used {w['training_segments']} training segments and {w['recipient_segments']} private fragments. "
            f"It evaluated {w['parser_ticks']:,} mask ticks and {w['suffix_ticks']:,} raw ticks for suffix counts. "
            f"Historical pricing used {w['fit_prices']:,} standalone mask predictions.",
            f"* The comparison used {w['fit_vectors']:,} initial distributions including 36 growing priors, plus {w['permutations']:,} shuffles. "
            "The history summary reconstructs the 36 growing priors again. Each binary64 distribution occupies 512 bytes before any private state. "
            "Each private parser may add 128 entries besides the empty string.",
            f"* The judge computed {w['posterior_entries']:,} individual posterior weights. It priced {w['group_prices']:,} group forecasts, "
            f"{w['mask_prices']:,} individual mask forecasts in both modes and {w['history_prices']:,} additional forecasts for growing histories.",
            "* The gate charges the original pooled loss plus 5,504 program bits and 51,200 steps at 1/65,536 bit per step per query. "
            "It waives extra support, fitting, search, dictionary and storage costs. These exploratory home comparisons cannot establish "
            "equal-compute superiority, retention or transfer to new kinds.",""]


def render(doc,a):
    p = doc["pooled"]
    z = doc["history"]
    threshold = "missed" if doc["decision"]=="omit" else "reached"
    names = ("R1","R2","R3","R4","Private","Suffix","Never","Immediate")
    display = dict(z,switches=[f"{v:.6f}" for v in z["switches"]])
    body = menus(doc,score)
    body[2] = ("Each row gives cumulative query loss in raw bits per byte. Lower is better. Each menu takes the lowest cost path "
               "on the preceding 200 support bytes and retains its index at every prefix. Solo excludes the delayed blend. "
               "Base includes the seven original options, four suffix predictors, four fixed phrase rules, Uniform and Private. "
               "Full adds Adapt. Null adds Shuffle. Restricted menus keep neutral half and standalone external paths only.")
    out = ["# Transferring rules for building private phrases","",opening(doc),"",
           f"The [registered search](../SCREEN.md) **{threshold} the 2% implementation threshold**. "
           f"Its saving relative to raw pooled loss was {p['raw_opportunity_pct']:.6f}%. "
           "The gate adds all 64 fixed masks plus the online and frozen foreign mixtures, each standalone and blended with the delayed forecast. "
           "It grants free fallback and chooses a complete trajectory with hindsight. The bound excludes arbitrary changes of mask within a query.","",
           f"Earlier support chose the foreign addition in {p['full_adapt_selected']} of 144 visits with native options and "
           f"{p['restricted_full_adapt_selected']} of 144 visits without them. At 200 bytes standalone foreign adaptation used "
           f"{p['solo_adapt_bpb200']:.5f} bits per byte, private adaptation {p['solo_private_bpb200']:.5f}, "
           f"and the interpolated suffix control {p['solo_suffix_bpb200']:.5f}.","",
           "## Reading the controls","",
           "Two, Five and Eight use counts at the indicated suffix depths. Suffix interpolates all available depths up to 24. "
           "Never, Immediate, Second and Fourth use masks 0, 63, 60 and 48. They admit no extensions or admit at the first, second or fourth occurrence.","",
           "Uniform averages all masks equally. Private starts uniform and updates their weights after every disclosure. "
           "Adapt starts from the distribution learned on the other eight homes. Shuffle permutes that distribution. "
           "Local fits on the same volume of destination history. Frozen keeps the foreign weights fixed and Hard uses the most probable initial mask. "
           "All dictionaries and frequency counts remain private and continue to change.","",
           "Prefix removes the previous phrase from the readout. Shadow uses all earlier occurrences matching the same raw suffixes regardless of boundaries. "
           "Both retain Adapt's parser decisions and posterior updates. A delayed blend gives the original probability and pooled delayed slot 14 equal weight before wire rounding.","",
           *windows(doc),"",*usage(doc,a),"",*duplicates(doc,a),"",
           "## Growing the training history","",
           "Each round adds two 128-byte segments per other home, keeping the same evidence divisor and query. "
           "Prior movement is the mean sum of absolute changes in mask weights per destination. Changed forecasts count differing wire codes across 14,400 query ticks. "
           "The four controls use fixed histories. All eight rows exclude native blending.","",
           *history(display,names,"Prior movement"),"",*destinations(doc,names),"",
           *body,*accounting(doc),
           "[Design](../SCREEN.md) · [Receipt](summary.json) · [Costs and digests](paths.npz) · [Generator](../report.py)"]
    return "\n".join(out)+"\n"


if __name__=="__main__":
    doc = verify()
    with np.load(DEST/"paths.npz",allow_pickle=False) as a:
        write(DEST/"RESULTS.md",render(doc,a))
