"""Render the preregistered influence study from the public archive."""
import numpy as np

from influence import score
from innovation.report import HOMES
from pooling.report import history
from renewal.report import write
from roles.report import windows

NAMES = ("R1","R2","R3","R4","Private baseline","Online matrix","Local matrix","Retrieval64")
WEATHER = HOMES.index("Weather")


def interval(row):
    return f"[{row['lower']:+.11f}, {row['upper']:+.11f}]"


def opening(doc):
    p = doc["pooled"]
    key = "opportunity_pct"
    low,high = doc["omit_ranges"][key]
    status = "reached" if doc["decision"]=="implement" else "missed"
    return (f"**The fixed foreign matrix saved {p[key]:.11f}%** of {p['paid_bits']:,.6f} charged bits "
            f"with free fallback and **{status} the 2% threshold**. The paired seed interval was "
            f"{interval(doc['paired_95'][key])} and the paired panel interval "
            f"{interval(doc['grouped_95'][key])} percent. Dropping each destination once gave "
            f"[{low:+.11f}, {high:+.11f}] percent. It improved {p['improved']} of 144 queries "
            f"for a total of {p['gain_bits']:.9f} bits.")


def destinations(doc):
    out = ["## Destination differences","",
           "The first two columns give percentages of the original charge. Remaining columns "
           "give mean prefix losses in raw bits per byte.","",
           "| Home | Opportunity | Full vs Base | "+" | ".join(NAMES)+" |",
           "| --- | ---: | ---: |"+" ---: |"*len(NAMES)]
    for name,row,rates in zip(HOMES,doc["homes"],doc["history"]["homes"],strict=True):
        vals = " | ".join(f"{v:.6f}" for v in rates)
        out.append(f"| {name} | {row['opportunity_pct']:.11f} | {row['forward_full_vs_base_pct']:+.11f} | {vals} |")
    out.extend(["","### Drop each destination from scoring","",
                "Training histories stay fixed. All three columns give percentages of the original charge. "
                "The final two columns use the decision locked on support.","",
                "| Omitted | Opportunity | Full vs Base | Full vs Null |","| --- | ---: | ---: | ---: |"])
    for name,row in zip(HOMES,doc["omissions"],strict=True):
        out.append(f"| {name} | {row['opportunity_pct']:.11f} | {row['forward_full_vs_base_pct']:+.11f} "
                   f"| {row['forward_full_vs_null_pct']:+.11f} |")
    return out


def chronological(doc,a):
    """Separate diagnostic fits on 2–8 segments per donor from the one-segment screen."""
    h = doc["history"]
    out = history(h,NAMES,"Changed weights")
    changed = ", ".join(str(v) for v in h["rule_changes"])
    out.extend(["",f"Each round adds two chronological 128-byte segments from each of eight donors. "
                f"The three transitions changed {changed} of nine matrices respectively. Each transition "
                "can change 2,304 weights and 14,400 forecast codes. All rounds reuse the same queries. "
                "R4 uses eight times the historical data of the local fit. Only the one-segment foreign "
                "fit in the paired screen matches the historical volume of the local fit.","",
                "### Last 100 bytes of the chronological query","",
                "Positive savings favor R4. Removing weather as a destination preserves its "
                "historical observations as a donor for the other homes.","",
                "| Comparison | Bits saved per byte | Drop one home | Without weather |",
                "| --- | ---: | ---: | ---: |"])
    prices = a["costs"][0,:,1]
    final = a["trace"][:,-2]  # Subset 255 precedes the local fit.
    for name,col in zip(NAMES[4:7],(125,126,127),strict=True):
        gap = prices[:,col]-final
        late = (gap[:,2]-gap[:,1])/100
        omit = (late.sum()-late)/8
        out.append(f"| R4 vs {name} | {late.mean():+.6f} | [{omit.min():+.6f}, {omit.max():+.6f}] "
                   f"| {omit[WEATHER]:+.6f} |")
    out.extend(["","The [order analysis](ORDER.md) checks three positive nonshrinking gains, "
                "robustness across 2,520 schedules and lower late loss than all three controls with "
                "every single omission. These diagnostics cannot qualify a method for implementation.",
                "",*destinations(doc)])
    return out


def sensitivity(doc):
    p = doc["without_weather"]
    out = ["## Weather sensitivity","",
           "The support and query start at logical bytes 13,225 and 13,425. For weather alone these "
           "correspond to bytes 1,600 and 1,800 of the "
           "[reserved 2016–2025 continuation](../../worlds/CONTINUATION.md). Training still uses "
           "the first 1,024 original bytes. This changes the period in a familiar kind. Excluding "
           "weather as a destination leaves 128 paired visits. The historical donors stay fixed.","",
           f"With that omission, free fallback saved {p['gain_bits']:.9f} of "
           f"{p['paid_bits']:,.6f} charged bits ({p['opportunity_pct']:.11f}%). Full saved "
           f"{p['forward_full_vs_base_pct']:+.11f}% against Base and "
           f"{p['forward_full_vs_null_pct']:+.11f}% against Null.","",
           "Influence savings against each control with weather omitted, in raw bits per byte.","",
           "| Control | First 25 | Next 75 | Last 100 |","| --- | ---: | ---: | ---: |"]
    for key,rows in doc["windows"].items():
        values = [np.delete(row["homes"],WEATHER).mean() for row in rows]
        label = key.replace("_"," ").capitalize()
        out.append(f"| {label} | "+" | ".join(f"{v:+.6f}" for v in values)+" |")
    return out


def duplicates(doc,a):
    matrices,h = a["matrices"],a["hashes"]
    out = ["## Repeated decisions and forecasts","",
           "Compare each method with Influence on the same visit. Equal paths share the full "
           "forecast digest. Changed codes count individual disagreements out of 230,400 ticks "
           "for support and query separately.","",
           "| Rule | Equal support paths | Equal query paths | Changed support codes | Changed query codes |",
           "| --- | ---: | ---: | ---: | ---: |"]
    for j,counts in enumerate(a["changed"].sum(axis=(0,1)).T):
        label = score.LABELS[125+j].replace("_"," ").capitalize()
        same = (h[...,125+j]==h[...,129]).sum(axis=(0,1))
        out.append(f"| {label} | "+" | ".join(f"{x:,}" for x in (*same,*counts))+" |")
    matches = np.any(h[:,:,1,:129]==h[:,:,1,129,None],axis=-1).sum()
    out.extend(["",f"Influence reproduced a Base path on {matches} of 144 queries. Within visits, "
                f"{doc['duplicate_query']:,} of {144*137:,} query forecasts repeated a path. Across "
                f"support and query, {doc['duplicate_causal']:,} of {288*137:,} forecasts repeated a path.","",
                "Seeds eight places apart use the same historical panel. Matrix counts use all 256 "
                "quantized coefficients. Counts of distinct fits and paths below compare the eight "
                "foreign panels. Matches with local count one comparison per panel.","",
                "| Home | Unique matrices | Unique query paths | Local matrix matches | Local query path matches |",
                "| --- | ---: | ---: | ---: | ---: |"])
    for name,m,t in zip(HOMES,matrices,a["tags"],strict=True):
        vals = (len({x.tobytes() for x in m[:8]}),len(set(t[:8])),
                np.all(m[:8]==m[-1],axis=(1,2)).sum(),np.count_nonzero(t[:8]==t[-1]))
        out.append(f"| {name} | "+" | ".join(str(x) for x in vals)+" |")
    return out


def accounting(doc,a):
    w,wake = doc["physical"],doc["wake"]
    out = ["## Computation, memory and restart","",
           f"The main screen used **{doc['cpu_s']:.2f} CPU seconds** and **{doc['elapsed_s']:.2f} elapsed "
           f"seconds**. It included preparation, fitting, replay, scoring, the order subset fits "
           f"and restart. The final invocation reused {len(doc['reused'])} seed checkpoints. "
           "CPU includes recorded time for reused seeds. Elapsed time covers the final invocation. "
           "Earlier donor training, the order tabulation, independent checks and report generation "
           "are outside this receipt.","",
           f"The sandbox ran {w['native_visits']:,} visits and compared {w['compared_packets']:,} packets "
           f"under two schedules. Restarting seed {wake['seed']} after support byte 81 reproduced all "
           f"{wake['next_predictions']:,} remaining predictions and synchronized state. This cost "
           f"{wake['steps']:,} of {doc['steps_with_wake']:,} total neuron steps.","",
           f"One foreign matrix occupies 512 bytes. The archive contains {a['matrices'].shape[0]*a['matrices'].shape[1]:,} "
           f"matrices, counting repeated fits. Public arrays occupy {sum(x.nbytes for x in a.values()):,} bytes "
           "before compression, excluding temporary working memory and container overhead.","",
           "The comparison charges raw pooled query loss plus 5,504 program bits and 51,200 steps at "
           "1/65,536 bit per step for each visit. Extra fitting, search, support, selection, inference "
           "and storage are waived. This optimistic screen cannot establish retention or generalization "
           "at equal computing cost. The following counts include inherited controls. Terms count "
           "individual mixture contributions. Some rows are subsets of other rows.","",
           "The original 5,504-bit program charge is optimistic. The multipath sandbox worker "
           "declares 14,752 program bits. The inherited prices are part of the external prices.","",
           "| [Recorded work](../screen.py) | Count |","| --- | ---: |"]
    out.extend(f"| {key.replace('_',' ').capitalize()} | {value:,} |" for key,value in w.items())
    return out


def menus(doc):
    p = doc["pooled"]
    out = ["## Support-selected forecasts","",
           "Loss is in raw bits per byte. Lower is better. The first least costly method on "
           "the full 200 support bytes remains fixed through all query prefixes. Native contains "
           "the original seven methods. Previous contains columns 0–124 including the branching "
           "controls. Base adds controls 125–128. Full adds Influence to Base. Null adds Shuffle "
           "matrix to Base. Restricted menus remove the first six native controls and retain neutral.","",
           "| Menu | 25 bytes | 100 bytes | 200 bytes |","| --- | ---: | ---: | ---: |"]
    def name(k):
        return k.replace("_"," ").capitalize()
    for k in score.MENUS:
        vals = " | ".join(f"{p[k+'_bpb'+str(n)]:.6f}" for n in score.PREFIX)
        out.append(f"| {name(k)} | {vals} |")
    out.extend(["","## Matched savings in percent of the original charge","",
                "Positive savings favor the first menu. The point estimate pools bits. Student intervals use 16 paired differences or eight means of seed pairs sharing their historical training segments. Omission ranges drop each destination once. Wins count strictly positive seed differences. Changed counts compare support-selected forecasts across 144 queries by their full wire digests. The same nine destinations recur. These exploratory intervals lack multiplicity adjustment and do not measure variation on unseen kinds.",""])
    for kind,title in (("forward","Frozen on support"),("oracle","Cheapest feasible path in hindsight")):
        forward = kind=="forward"
        out.extend([f"### {title}","","| Comparison | Savings | Seed 95% | Panel 95% | Drop one home | Wins |"+(" Changed |" if forward else ""),
                    "| --- | ---: | ---: | ---: | ---: | ---: |"+(" ---: |" if forward else "")])
        for a,b in score.PAIRS:
            key = f"{kind}_{a}_vs_{b}_pct"
            ci = doc["paired_95"][key]
            lo,hi = doc["omit_ranges"][key]
            suffix = f" {p[a+'_changed_'+b]} |" if forward else ""
            out.append(f"| {name(a)} vs {name(b)} | {p[key]:+.11f} | {interval(ci)} | {interval(doc['grouped_95'][key])} | [{lo:+.11f}, {hi:+.11f}] | {ci['wins']} |{suffix}")
        out.append("")
    return out


def render(doc,a):
    p = doc["pooled"]
    curves = [s.replace("Adapt","Influence").replace(", with no delayed blend","").replace("_"," ")
              for s in windows(doc)]
    out = ["# Can one prediction error correct a different context?","",opening(doc),"",
           f"Support selected Influence {p['full_influence_selected']} times in 144 visits and "
           f"{p['restricted_full_influence_selected']} times with six native choices removed. "
           f"The shuffled counts were {p['null_shuffle_matrix_selected']} and "
           f"{p['restricted_null_shuffle_matrix_selected']}. Full changed {p['full_changed_base']} "
           f"query paths and saved {p['forward_full_vs_base_pct']:+.11f}% against Base.","",
           "![Chronological loss and paired adaptation intervals](curve.png)","",
           "## What the screen measures","",
           f"Adding the historical foreign fit with free fallback to the cheapest whole query path "
           f"among columns 0–128 moved loss from {p['ref_bits']:,.9f} to {p['oracle_bits']:,.9f} bits. "
           f"Dividing by the pooled raw loss of {p['pool_bits']:,.6f} bits gives "
           f"{p['raw_opportunity_pct']:.11f}% savings. Only the unrounded charged result governs "
           "eligibility. The fallback needs hindsight. All 137 individual paths predict causally. "
           "The only forward menu selection uses preceding support.","",
           "The private baseline mixes 129 paths based on counts. Each disclosed error updates "
           "a decaying trace of 16 context features. Influence adjusts the next baseline log odds "
           "with a signed matrix acting on the current context and prior trace. Each panel fits "
           "one matrix from one 128-byte segment per other home. Local matrix fits eight segments "
           "from the destination. Online matrix starts from zero on each fragment. Retrieval64 "
           "uses up to 64 preceding contexts and smooths their closest outcomes with the baseline.","",
           "Shuffle permutes both axes together. The other interventions isolate diagonal, "
           "nonnegative, transposed or off-diagonal coefficients, erase the trace or truncate it "
           "to the last update. No intervention refits the matrix. Private traces and counts reset "
           "before each fragment.","",
           *curves,"",*chronological(doc,a),"",*sensitivity(doc),"",*duplicates(doc,a),"",*menus(doc),
           *accounting(doc,a),"",
           "[Design](../SCREEN.md) · [Receipt](summary.json) · [Evidence](paths.npz) · [Generator](../report.py)"]
    return "\n".join(out)+"\n"


if __name__=="__main__":
    from influence.screen import DEST
    from influence.verify import verify
    summary = verify(private=False)
    with np.load(DEST/"paths.npz",allow_pickle=False) as archive:
        write(DEST/"RESULTS.md",render(summary,dict(archive)))
