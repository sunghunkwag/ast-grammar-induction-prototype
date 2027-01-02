"""Render the preregistered optimizer study from the public archive."""
import numpy as np

from metastep import score
from innovation.report import HOMES
from pooling.report import history
from renewal.report import write
from roles.report import windows

NAMES = ("R1","R2","R3","R4","Random","Fixed","Local","Replay","Online")
WEATHER = HOMES.index("Weather")


def interval(row):
    return f"[{row['lower']:+.11f}, {row['upper']:+.11f}]"


def opening(doc):
    p = doc["pooled"]
    key = "opportunity_pct"
    low,high = doc["omit_ranges"][key]
    status = "reached" if doc["decision"]=="implement" else "missed"
    return (f"**The transferred optimizer saved {p[key]:.11f}%** of {p['paid_bits']:,.6f} charged bits "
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
    out = history(h,NAMES,"Changed coefficients")
    changed = ", ".join(str(v) for v in h["rule_changes"])
    out.extend(["",f"Each round adds two chronological 128-byte segments from each of eight donors. "
                f"The three transitions changed {changed} of nine policies respectively. Each transition "
                "compares 72 coefficients and 14,400 forecast codes. All rounds reuse the same queries. "
                "R4 pools eight times the historical observations of the local fit. Only the paired foreign "
                "fit with one segment per donor matches the local fit's historical volume.","",
                "### Last 100 bytes of the chronological query","",
                "Positive savings favor R4. Removing weather as a destination preserves its "
                "historical observations as a donor for the other homes.","",
                "| Comparison | Bits saved per byte | Drop one home | Without weather |",
                "| --- | ---: | ---: | ---: |"])
    prices = a["costs"][0,:,1]
    final = a["trace"][:,-2]  # Subset 255 precedes the local fit.
    targets = [*prices[:,[267,255,256,257]].transpose(1,0,2),a["final_mean"]]
    for name,ref in zip(("Fixed","Local","Replay","Online","Mean"),targets,strict=True):
        gap = ref-final
        late = (gap[:,2]-gap[:,1])/100
        omit = (late.sum()-late)/8
        out.append(f"| R4 vs {name} | {late.mean():+.6f} | [{omit.min():+.6f}, {omit.max():+.6f}] "
                   f"| {omit[WEATHER]:+.6f} |")
    out.extend(["","Mean uses the same 64 historical segments as R4 in this comparison. "
                "The paired version of Mean uses the same eight segments as its matching Step fit.","",
                "The [order analysis](ORDER.md) checks three positive nonshrinking gains, "
                "robustness across 2,520 schedules and lower late loss than all five controls with "
                "every single omission. These diagnostics cannot qualify a method for implementation.",
                "",*destinations(doc)])
    return out


def sensitivity(doc):
    p = doc["without_weather"]
    out = ["## Weather sensitivity","",
           "The support and query start at logical bytes 17,225 and 17,425. For weather alone these "
           "correspond to bytes 5,600 and 5,800 of the "
           "[verified 2016–2025 continuation](../../worlds/CONTINUATION.md). Training still uses "
           "the first 1,024 original bytes. This changes the period in a familiar kind. Excluding "
           "weather as a destination leaves 128 paired visits. The historical donors stay fixed.","",
           f"With that omission, free fallback saved {p['gain_bits']:.9f} of "
           f"{p['paid_bits']:,.6f} charged bits ({p['opportunity_pct']:.11f}%). Full saved "
           f"{p['forward_full_vs_base_pct']:+.11f}% against Base and "
           f"{p['forward_full_vs_null_pct']:+.11f}% against Null.","",
           "Step savings against each control with weather omitted, in raw bits per byte.","",
           "| Control | First 25 | Next 75 | Last 100 |","| --- | ---: | ---: | ---: |"]
    for key,rows in doc["windows"].items():
        values = [np.delete(row["homes"],WEATHER).mean() for row in rows]
        label = key.replace("_"," ").capitalize()
        out.append(f"| {label} | "+" | ".join(f"{v:+.6f}" for v in values)+" |")
    return out


def duplicates(doc,a):
    policy,h = a["policy"],a["hashes"]
    out = ["## Repeated decisions and forecasts","",
           "Compare each method with Step on the same visit. Equal paths share the full "
           "forecast digest. Changed codes count individual disagreements out of 230,400 ticks "
           "for support and query separately.","",
           "| Rule | Equal support paths | Equal query paths | Changed support codes | Changed query codes |",
           "| --- | ---: | ---: | ---: | ---: |"]
    for j,counts in enumerate(a["changed"].sum(axis=(0,1)).T):
        label = score.LABELS[255+j].replace("_"," ").capitalize()
        same = (h[...,255+j]==h[...,258]).sum(axis=(0,1))
        out.append(f"| {label} | "+" | ".join(f"{x:,}" for x in (*same,*counts))+" |")
    matches = np.any(h[:,:,1,:258]==h[:,:,1,258,None],axis=-1).sum()
    out.extend(["",f"Step reproduced a Base path on {matches} of 144 queries. Within visits, "
                f"{doc['duplicate_query']:,} of {144*268:,} query forecasts repeated a path. Across "
                f"support and query, {doc['duplicate_causal']:,} of {288*268:,} forecasts repeated a path.","",
                "Seeds eight places apart use the same historical panel. Policy digests cover "
                "all eight quantized coefficients. The counts below compare the eight "
                "foreign panels with one another and with Local. Each panel contributes one comparison with Local.","",
                "| Home | Unique policies | Unique query paths | Local policy matches | Local query path matches |",
                "| --- | ---: | ---: | ---: | ---: |"])
    for name,m,t in zip(HOMES,policy,a["tags"],strict=True):
        vals = (len(set(m[:8])),len(set(t[:8])),
                np.count_nonzero(m[:8]==m[-1]),np.count_nonzero(t[:8]==t[-1]))
        out.append(f"| {name} | "+" | ".join(str(x) for x in vals)+" |")
    return out


def accounting(doc,a):
    w,wake = doc["physical"],doc["wake"]
    scored = 72*4*16*1024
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
           f"One foreign policy occupies {w['transfer_bytes_per_fit']:,} bytes. The archive contains "
           f"{a['policy'].size:,} primary policy digests, including Local. Public arrays occupy {sum(x.nbytes for x in a.values()):,} bytes "
           "before compression, excluding temporary working memory and container overhead.","",
           f"Each of 72 historical segments produced five policies with {scored:,} scored predictions "
           "per training method across four optimization steps and 16 widths. A final evaluation "
           f"before quantization adds {scored//4:,} scored predictions per method. The five methods "
           f"together use {5*(scored+scored//4):,} historical width losses, including all opening bits. "
           "Replay and Online also train at six prefix lengths on both support and query. Across 18 "
           "fragments they take 432 and 108 additional optimizer steps respectively. "
           "An active recurrent policy needs 152 private states of 27 binary64 values each, or 32,832 "
           "bytes before input history, temporary storage, coefficients and mixture state.","",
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
           "the original seven methods. Previous contains columns 0–254 including all Feature "
           "controls. Base adds controls 255–257. Full adds Step to Base. Null adds Scrambled "
           "to Base. Restricted menus remove the first six native controls and retain the uniform native prediction.","",
           "| Menu | 25 bytes | 100 bytes | 200 bytes |","| --- | ---: | ---: | ---: |"]
    def name(k):
        return k.replace("_"," ").capitalize()
    for k in score.MENUS:
        vals = " | ".join(f"{p[k+'_bpb'+str(n)]:.6f}" for n in score.PREFIX)
        out.append(f"| {name(k)} | {vals} |")
    out.extend(["","## Matched savings in percent of the original charge","",
                "Positive savings favor the first menu. The point estimate pools bits. Student intervals use 16 paired differences or eight means of seed pairs sharing their historical training segments. Omission ranges drop each destination once. Wins count strictly positive seed differences. Changed counts compare support-selected forecasts across 144 queries by their full wire digests. The same nine destinations recur. These exploratory intervals lack multiplicity adjustment and do not measure variation on unseen kinds.",""])
    for kind,title in (("forward","Frozen on support"),("oracle","Cheapest whole path in hindsight")):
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


def paired(costs):
    """One contrast per panel and home. All four prices are on actual mixtures."""
    v = costs[:,:,1,255:]
    if v.shape!=(16,9,13,3) or not np.array_equal(v[:8],v[8:]):
        raise ValueError("Repeated panel drift")
    terms = {}
    for j,code in enumerate(score.GROUPS):
        if code!="step":
            label = code.removesuffix("_step").replace("_"," ").capitalize()
            terms[label] = v[:8,:,j]-v[:8,:,3]
    # Subtract matched costs before averaging. Plain is memoryless with mean training.
    terms["Memory under mean"] = terms["Plain"]-terms["Mean"]
    terms["Mixture without memory"] = terms["Plain"]-terms["Memoryless"]
    terms["Interaction"] = terms["Memoryless"]-terms["Memory under mean"]
    return {name:np.concatenate((np.diff(gap,axis=-1,prepend=0.),gap[...,2:]),axis=-1)/[25,75,100,200]
            for name,gap in terms.items()}


def uncertainty(delta):
    if delta.shape!=(8,9) or not np.isfinite(delta).all():
        raise ValueError("Expected paired home and historical panel contrasts")
    homes = delta.mean(axis=0)
    panels = delta.mean(axis=1)
    low = (homes.sum()-homes)/8
    m = delta.mean()
    h = 2.306004135204166*homes.std(ddof=1)/3
    p = 2.3646242515927844*panels.std(ddof=1)/np.sqrt(8)
    return (f"{m:+.7f} | [{m-h:+.7f}, {m+h:+.7f}] | [{m-p:+.7f}, {m+p:+.7f}] | "
            f"[{low.min():+.7f}, {low.max():+.7f}] | {(homes>0).sum()}")


def interaction(a):
    terms = paired(a["costs"])
    out = ["## Does the training objective change the value of memory?","",
           "Compare actual mixed forecasts throughout. Each contrast is a saving in bits per byte. "
           "Take differences within a historical panel and destination before averaging. "
           "Memoryless uses mixture training and Plain uses mean training, both without memory. "
           "Positive interaction means that retaining memory helps more under mixture training. "
           "This can happen even if memory hurts under both objectives.","",
           "Use the eight historical panels once each. The two descriptive 95% Student intervals use "
           "nine destination means and eight panel means, respectively. Repeated observations and "
           "overlapping donors limit inference. Omission ranges remove one destination at a time "
           "from scoring. The last column counts positive destination means. Full queries overlap "
           "the disjoint windows.","",
           "| Contrast | Bytes | Saving | Home 95% | Panel 95% | Drop one home | Wins / 9 |",
           "| --- | --- | ---: | ---: | ---: | ---: | ---: |"]
    contrasts = (("Memory under mixture (Memoryless − Step)","Memoryless"),
                 ("Memory under mean (Plain − Mean)","Memory under mean"),
                 ("Mixture with memory (Mean − Step)","Mean"),
                 ("Mixture without memory (Plain − Memoryless)","Mixture without memory"),
                 ("Interaction","Interaction"))
    controls = [(f"Step vs {key}",key) for key in terms if key not in {k for _,k in contrasts}]
    for label,key in [*contrasts,*controls]:
        for window,row in zip(("1–25","26–100","101–200","1–200"),terms[key].transpose(2,0,1),strict=True):
            out.append(f"| {label} | {window} | {uncertainty(row)} |")
    out.extend(["","### Interaction by destination","",
                "| Destination | 1–25 | 26–100 | 101–200 | 1–200 |",
                "| --- | ---: | ---: | ---: | ---: |"])
    for name,row in zip(HOMES,terms["Interaction"].mean(axis=0),strict=True):
        out.append(f"| {name} | "+" | ".join(f"{x:+.7f}" for x in row)+" |")
    return out


def optimization(a):
    loss = a["learning"]
    if loss.shape!=(9,8,5,5) or not np.isfinite(loss).all():
        raise ValueError("Expected five training trajectories with five measurements each")
    names = ("Step","Mean","Memoryless","Plain","Truncated")
    out = ["## What changed during fitting?","",
           "Each entry is the historical training objective in nats per bit averaged across 72 segment fits. "
           "All 1,024 ticks contribute to each loss. The final column counts fits with a lower loss "
           "after four updates than at initialization. These are in-sample losses before quantization. "
           "Compare like objectives only. Mean gives every width equal weight. Mixture prices the "
           "entire segment under the ideal Bayesian mixture.","",
           "| Fit | Objective | Initial | 1 | 2 | 3 | 4 | Improved / 72 |",
           "| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |"]
    for i,name in enumerate(names):
        rows = loss[:,:,i]
        cells = " | ".join(f"{v:.8f}" for v in rows.mean(axis=(0,1)))
        wins = (rows[...,0]>rows[...,-1]).sum()
        label = "Mean" if i in (1,3) else "Mixture"
        out.append(f"| {name} | {label} | {cells} | {wins} |")
    return out


def render(doc,a):
    p = doc["pooled"]
    curves = [s.replace("by Adapt","by Step").replace("favors Adapt","favors Step").replace(", with no delayed blend","").replace("_"," ")
              for s in windows(doc)]
    out = ["# Can a learned update improve the strongest predictors?","",opening(doc),"",
           f"Support selected Step {p['full_step_selected']} times in 144 visits and "
           f"{p['restricted_full_step_selected']} times with six native choices removed. "
           f"Scrambled was selected {p['null_scrambled_step_selected']} and "
           f"{p['restricted_null_scrambled_step_selected']} times in the corresponding Null menus. Full changed {p['full_changed_base']} "
           f"query paths and saved {p['forward_full_vs_base_pct']:+.11f}% against Base.","",
           "![Chronological loss and paired adaptation intervals](curve.png)","",
           "## What the screen measures","",
           f"Adding the historical foreign fit with free fallback to the cheapest whole query path "
           f"among columns 0–257 moved loss from {p['ref_bits']:,.9f} to {p['oracle_bits']:,.9f} bits. "
           f"Dividing by the pooled raw loss of {p['pool_bits']:,.6f} bits gives "
           f"{p['raw_opportunity_pct']:.11f}% savings. Reaching the gate required "
           f"{0.02*p['paid_bits']/144:.6f} saved bits per visit on average. Only unrounded charged savings "
           "govern eligibility. The fallback requires hindsight. All 268 individual paths predict causally. "
           "The forward selection uses only the preceding support fragment.","",
           "Each recipient keeps a private readout for every position at each word width from 2 to 17 bits. "
           "All 13 new paths use the same fixed [Random representation](../../featurefit/SCREEN.md). "
           "The inputs contain a constant, eight disclosed bits from earlier words and up to three "
           "bits of the current prefix. Each readout predicts from a bias and 12 nonlinear features. "
           "All widths mix by their earlier losses, starting fresh for each fragment.","",
           "After disclosure, Step writes to the active readouts using their current prediction errors, "
           "earlier surprise and a running mean of gradients. A learned gain scales each coordinate's "
           "update. A separate momentum term can also write from memory. Only the eight coefficients "
           "of this update rule travel between homes. The ledger of errors and the readouts stay private.","",
           "Step averages quantized policies from one 128-byte segment per donor across eight other homes. "
           "Local uses the recipient's own eight segments. Fits start from zero and take four Adam steps. "
           "They differentiate through the readout updates to minimize the ideal mixture's loss "
           "before rounding. Mean trains on the average of individual width losses. Memoryless and "
           "Plain train without memory under the mixture and mean objectives respectively. "
           "Truncated propagates loss through just the preceding update at the same position.","",
           "Fixed keeps the zero coefficients. Its predictions must match the earlier Random control. "
           "Replay and Online start with Fixed. Every 256 bits they refit from scratch on the observed "
           "prefix and rebuild their private states using that prefix. Replay takes four steps per refit "
           "and Online takes one. Both keep the mixture evidence from predictions actually issued.","",
           "Four interventions keep Step's coefficients. Scrambled shifts the prior gradient memory one "
           "coordinate to the right for the readout update. Erase turns off both memory types. "
           "No momentum removes only the direct contribution of past gradients. No surprise removes "
           "the running surprise while preserving the current error.","",
           *optimization(a),"",*curves,"",*interaction(a),"",*chronological(doc,a),"",*sensitivity(doc),"",*duplicates(doc,a),"",*menus(doc),
           *accounting(doc,a),"",
           "[Design](../SCREEN.md) · [Receipt](summary.json) · [Evidence](paths.npz) · [Generator](../report.py)"]
    return "\n".join(out)+"\n"


if __name__=="__main__":
    from metastep.screen import DEST
    from metastep.verify import verify
    summary = verify(private=False)
    with np.load(DEST/"paths.npz",allow_pickle=False) as archive:
        write(DEST/"RESULTS.md",render(summary,dict(archive)))
