"""Render the preregistered analogy study from the public archive."""
import numpy as np

from analogy import score
from innovation.report import HOMES
from pooling.report import history
from renewal.report import write
from roles.report import windows

NAMES = ("R1","R2","R3","R4","Uniform","Online","Local","Copy")
WEATHER = HOMES.index("Weather")


def interval(row):
    return f"[{row['lower']:+.11f}, {row['upper']:+.11f}]"


def opening(doc):
    p = doc["pooled"]
    key = "opportunity_pct"
    low,high = doc["omit_ranges"][key]
    status = "reached" if doc["decision"]=="implement" else "missed"
    return (f"**The foreign transformation rule saved {p[key]:.11f}%** of {p['paid_bits']:,.6f} charged bits "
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


def growth(a):
    """Measure sensitivity to rising counts before smoothing at every chronological fit."""
    from analogy.order import SUBSETS
    indices = [SUBSETS.index(m) for m in (3,15,63,255)]
    fixed = a["trace"][:,indices]
    growing = a["growing"]
    matches = (a["tags"][:,indices]==a["growing_tags"]).sum(axis=0)
    out = ["### Effective volume and evidence","",
           "Both fits use the same fragments. Fixed volume adds half an observation per cell "
           "for every eight historical segments. Growing volume adds half an observation per cell regardless of segment "
           "count. The same-path column counts identical "
           "query digests across nine destinations. Positive savings favor fixed volume.","",
           "| Round | Actual segments | Same paths | Fixed loss | Growing loss | Fixed savings | Drop one home |",
           "| --- | ---: | ---: | ---: | ---: | ---: | ---: |"]
    def omit(v):
        r = (v.sum()-v)/8
        return f"[{r.min():+.6f}, {r.max():+.6f}]"
    f,g = ((x/[25,100,200]).mean(axis=2) for x in (fixed,growing))
    for i in range(4):
        gap = g[:,i]-f[:,i]
        out.append(f"| R{i+1} | {(i+1)*16} | {matches[i]} | {f[:,i].mean():.6f} | "
                   f"{g[:,i].mean():.6f} | {gap.mean():+.6f} | {omit(gap)} |")
    out.extend(["","Adjacent savings compare each new round with its predecessor on the same queries. "
                "Positive differences favor fixed volume. All figures use raw bits per byte.","",
                "| Objective | Transition | Fixed gain | Growing gain | Difference | Drop one home |",
                "| --- | --- | ---: | ---: | ---: | ---: |"])
    for metric,x,y in (("Prefix mean",f,g),("200 bytes",fixed[:,:,2]/200,growing[:,:,2]/200),
                       ("Last 100",(fixed[:,:,2]-fixed[:,:,1])/100,(growing[:,:,2]-growing[:,:,1])/100)):
        for i in range(3):
            left = x[:,i]-x[:,i+1]
            right = y[:,i]-y[:,i+1]
            diff = left-right
            out.append(f"| {metric} | R{i+1} → R{i+2} | {left.mean():+.6f} | {right.mean():+.6f} | "
                       f"{diff.mean():+.6f} | {omit(diff)} |")
    return out


def chronological(doc,a):
    """Separate diagnostic fits on 2–8 segments per donor from the one-segment screen."""
    h = doc["history"]
    out = history(h,NAMES,"Changed factors")
    changed = ", ".join(str(v) for v in h["rule_changes"])
    out.extend(["",f"Each round adds two chronological 128-byte segments from each of eight donors. "
                f"The three transitions changed {changed} of nine tables respectively. Each transition "
                "compares 15,696 quantized factors and 14,400 forecast codes. All rounds reuse the same queries. "
                "R4 pools eight times the historical observations of the local fit, then increases the smoothing pseudocount in proportion to volume. Only the one-segment foreign "
                "fit in the paired screen matches the historical volume of the local fit.","",
                "### Last 100 bytes of the chronological query","",
                "Positive savings favor R4. Removing weather as a destination preserves its "
                "historical observations as a donor for the other homes.","",
                "| Comparison | Bits saved per byte | Drop one home | Without weather |",
                "| --- | ---: | ---: | ---: |"])
    prices = a["costs"][0,:,1]
    final = a["trace"][:,-2]  # Subset 255 precedes the local fit.
    targets = [*prices[:,[204,205,194]].transpose(1,0,2),a["final_no_match"]]
    for name,ref in zip(("Online","Local","Neutral","No match"),targets,strict=True):
        gap = ref-final
        late = (gap[:,2]-gap[:,1])/100
        omit = (late.sum()-late)/8
        out.append(f"| R4 vs {name} | {late.mean():+.6f} | [{omit.min():+.6f}, {omit.max():+.6f}] "
                   f"| {omit[WEATHER]:+.6f} |")
    out.extend(["","No match uses the same 64 historical segments as R4 in this comparison. "
                "The paired analysis above removes origin distance within each eight-segment foreign fit.","",
                *growth(a),"",
                "The [order analysis](ORDER.md) checks three positive nonshrinking gains, "
                "robustness across 2,520 schedules and lower late loss than all four controls with "
                "every single omission. These diagnostics cannot qualify a method for implementation.",
                "",*destinations(doc)])
    return out


def sensitivity(doc):
    p = doc["without_weather"]
    out = ["## Weather sensitivity","",
           "The support and query start at logical bytes 16,025 and 16,225. For weather alone these "
           "correspond to bytes 4,400 and 4,600 of the "
           "[reserved 2016–2025 continuation](../../worlds/CONTINUATION.md). Training still uses "
           "the first 1,024 original bytes. This changes the period in a familiar kind. Excluding "
           "weather as a destination leaves 128 paired visits. The historical donors stay fixed.","",
           f"With that omission, free fallback saved {p['gain_bits']:.9f} of "
           f"{p['paid_bits']:,.6f} charged bits ({p['opportunity_pct']:.11f}%). Full saved "
           f"{p['forward_full_vs_base_pct']:+.11f}% against Base and "
           f"{p['forward_full_vs_null_pct']:+.11f}% against Null.","",
           "Analogy savings against each control with weather omitted, in raw bits per byte.","",
           "| Control | First 25 | Next 75 | Last 100 |","| --- | ---: | ---: | ---: |"]
    for key,rows in doc["windows"].items():
        values = [np.delete(row["homes"],WEATHER).mean() for row in rows]
        label = key.replace("_"," ").capitalize()
        out.append(f"| {label} | "+" | ".join(f"{v:+.6f}" for v in values)+" |")
    return out


def duplicates(doc,a):
    policy,h = a["policy"],a["hashes"]
    out = ["## Repeated decisions and forecasts","",
           "Compare each method with Analogy on the same visit. Equal paths share the full "
           "forecast digest. Changed codes count individual disagreements out of 230,400 ticks "
           "for support and query separately.","",
           "| Rule | Equal support paths | Equal query paths | Changed support codes | Changed query codes |",
           "| --- | ---: | ---: | ---: | ---: |"]
    for j,counts in enumerate(a["changed"].sum(axis=(0,1)).T):
        label = score.LABELS[203+j].replace("_"," ").capitalize()
        same = (h[...,203+j]==h[...,207]).sum(axis=(0,1))
        out.append(f"| {label} | "+" | ".join(f"{x:,}" for x in (*same,*counts))+" |")
    matches = np.any(h[:,:,1,:207]==h[:,:,1,207,None],axis=-1).sum()
    out.extend(["",f"Analogy reproduced a Base path on {matches} of 144 queries. Within visits, "
                f"{doc['duplicate_query']:,} of {144*216:,} query forecasts repeated a path. Across "
                f"support and query, {doc['duplicate_causal']:,} of {288*216:,} forecasts repeated a path.","",
                "Seeds eight places apart use the same historical panel. Table digests cover "
                "the 1,744 quantized factors. Counts of distinct fits and paths below compare the eight "
                "foreign panels. Matches with local count one comparison per panel.","",
                "| Home | Unique tables | Unique query paths | Local table matches | Local query path matches |",
                "| --- | ---: | ---: | ---: | ---: |"])
    for name,m,t in zip(HOMES,policy,a["tags"],strict=True):
        vals = (len(set(m[:8])),len(set(t[:8])),
                np.count_nonzero(m[:8]==m[-1]),np.count_nonzero(t[:8]==t[-1]))
        out.append(f"| {name} | "+" | ".join(str(x) for x in vals)+" |")
    return out


def accounting(doc,a):
    w,wake = doc["physical"],doc["wake"]
    hits,exposures = a["training"].sum(axis=(0,1,2,3),dtype=np.uint64)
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
           f"One set of foreign tables occupies {w['transfer_bytes_per_fit']:,} bytes. The archive contains "
           f"{a['policy'].size:,} table digests, counting repeated fits. Public arrays occupy {sum(x.nbytes for x in a.values()):,} bytes "
           "before compression, excluding temporary working memory and container overhead.","",
           "Each complete word at each width adds one hit and 65,536 exposure units "
           "apportioned by unadjusted private mass across all 109 cells. "
           f"Training recorded {hits:,} hits and {exposures:,} exposure units.","",
           "The comparison charges raw pooled query loss plus 5,504 program bits and 51,200 steps at "
           "1/65,536 bit per step for each visit. Extra fitting, search, support, selection, inference "
           "and storage are waived. This optimistic screen cannot establish retention or generalization "
           "at equal computing cost. The following counts include inherited controls. Terms count "
           "individual mixture contributions. Some rows are subsets of other rows.","",
           "The original 5,504-bit program charge is optimistic. The multipath sandbox worker "
           "declares 14,752 program bits. The Python judge prices the inherited controls separately.","",
           "| [Recorded work](../screen.py) | Count |","| --- | ---: |"]
    out.extend(f"| {key.replace('_',' ').capitalize()} | {value:,} |" for key,value in w.items())
    return out


def menus(doc):
    p = doc["pooled"]
    out = ["## Support-selected forecasts","",
           "Loss is in raw bits per byte. Lower is better. The first least costly method on "
           "the full 200 support bytes remains fixed through all query prefixes. Native contains "
           "the original seven methods. Previous contains columns 0–202 including the return clock "
           "controls. Base adds controls 203–206. Full adds Analogy to Base. Null adds Displaced "
           "to Base. Restricted menus remove the first six native controls and retain the uniform native prediction.","",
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
    curves = [s.replace("by Adapt","by Analogy").replace("favors Adapt","favors Analogy").replace(", with no delayed blend","").replace("_"," ")
              for s in windows(doc)]
    out = ["# Can donors teach how to apply past changes to a new value?","",opening(doc),"",
           f"Support selected Analogy {p['full_analogy_selected']} times in 144 visits and "
           f"{p['restricted_full_analogy_selected']} times with six native choices removed. "
           f"Displaced was selected {p['null_displaced_analogy_selected']} and "
           f"{p['restricted_null_displaced_analogy_selected']} times in the corresponding Null menus. Full changed {p['full_changed_base']} "
           f"query paths and saved {p['forward_full_vs_base_pct']:+.11f}% against Base.","",
           "![Chronological loss and paired adaptation intervals](curve.png)","",
           "## What the screen measures","",
           f"Adding the historical foreign fit with free fallback to the cheapest whole query path "
           f"among columns 0–206 moved loss from {p['ref_bits']:,.9f} to {p['oracle_bits']:,.9f} bits. "
           f"Dividing by the pooled raw loss of {p['pool_bits']:,.6f} bits gives "
           f"{p['raw_opportunity_pct']:.11f}% savings. Only the unrounded charged result governs "
           "eligibility. The fallback needs hindsight. All 216 individual paths predict causally. "
           "The only forward menu selection uses preceding support.","",
           "Each width from 2 to 17 bits keeps up to 128 recent transitions. For every transition, "
           "apply its XOR change and its modular difference to the latest word. Both operations "
           "can propose a word that has never appeared. Merge duplicate proposals and count each "
           "operation's vote. The private base uses a bit tree, past frequencies and direct transitions.","",
           "Analogy adjusts each proposed word's private mass using a learned factor based on "
           "familiarity, operation, votes, minimum distance to a contributing origin and bit-tree support. "
           "All other words share a separate factor. The factors estimate smoothed ratios of actual "
           "hits to expected hits under the private base. Each word's adjusted mass is fixed before its "
           "first bit arrives. Predictions condition on earlier bits only. A partial word contributes "
           "only to pricing. All 16 widths mix using past losses. Each fragment starts fresh.","",
           "Each foreign fit uses one 128-byte segment from each of eight other homes. "
           "Local uses eight earlier segments of the destination. Online starts empty and "
           "updates after complete groups. Neutral is the inherited private base at column 194. "
           "Uniform and Copy each mix that base equally with a second distribution if the buffer "
           "is nonempty. Uniform uses distinct proposals and Copy uses buffered destinations "
           "with multiplicity. Bits uses the private bit tree alone.","",
           "Displaced anchors proposals and distances at the penultimate word. Rotated uses "
           "the preceding buffered origin for distance only. No match, No votes and No support "
           "pool the training counts over the omitted feature before smoothing. XOR and Add each "
           "keep only one operation when producing proposals under the same foreign fit.","",
           *curves,"",*chronological(doc,a),"",*sensitivity(doc),"",*duplicates(doc,a),"",*menus(doc),
           *accounting(doc,a),"",
           "[Design](../SCREEN.md) · [Receipt](summary.json) · [Evidence](paths.npz) · [Generator](../report.py)"]
    return "\n".join(out)+"\n"


if __name__=="__main__":
    from analogy.screen import DEST
    from analogy.verify import verify
    summary = verify(private=False)
    with np.load(DEST/"paths.npz",allow_pickle=False) as archive:
        write(DEST/"RESULTS.md",render(summary,dict(archive)))
