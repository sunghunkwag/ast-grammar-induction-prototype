"""Render the regime study from verified, public arrays without a raw stream."""
import numpy as np

from regimes import score
from innovation.report import HOMES
from pooling.report import destinations,history,opening
from renewal.report import menus,write
from roles.report import windows

NAMES = ("R1","R2","R3","R4","Deny","Allow","Private regime","Local regime")
WEATHER = HOMES.index("Weather")


def chronological(doc,a):
    """Separate the full history fit from the historical subsample used by each seed."""
    h = doc["history"]
    out = history(h,NAMES,"Changed permissions")
    changed = ", ".join(str(v) for v in h["rule_changes"])
    out.extend(["",f"Each round adds two chronological 128-byte segments from each of eight donors. "
                f"The three transitions changed {changed} of nine masks respectively. Each transition "
                "can flip 72 permissions and change 14,400 forecast codes. Controls remain fixed. These rounds "
                "reuse the same queries and differ from the eight-segment fits in the paired comparison.","",
                "### Last 100 bytes of the chronological query","",
                "The table compares the final fit against both local controls. Positive savings favor "
                "R4. Dropping weather removes it as a destination while preserving all historical fits.","",
                "| Comparison | Bits saved per byte | Drop one home | Without weather |",
                "| --- | ---: | ---: | ---: |"])
    prices = a["costs"][0,:,1]
    final = a["trace"][np.arange(9),1,a["grown_masks"][:,-1]]
    robust = True
    for name,col in zip(NAMES[-2:],(95,98),strict=True):
        gap = prices[:,col]-final
        late = (gap[:,2]-gap[:,1])/100
        omit = (late.sum()-late)/8
        robust &= bool(omit.min()>0 and late.mean()>0)
        out.append(f"| R4 vs {name} | {late.mean():+.6f} | [{omit.min():+.6f}, {omit.max():+.6f}] "
                   f"| {omit[WEATHER]:+.6f} |")
    x,y,z = h["adjacent"]
    trend = "met" if 0<x<=y<=z else "missed"
    result = "met" if robust else "missed"
    out.extend(["",f"The prefix mean **{trend}** the requirement of three positive nonshrinking gains. "
                f"R4 **{result}** the requirement to beat both local controls late, including with each "
                "destination omitted. The separate order analysis must also pass for a robust curve. "
                "No order can change eligibility.","",*destinations(doc,NAMES)])
    return out


def search(doc,a):
    p = doc["pooled"]
    result = "reached" if doc["decision"]=="implement" else "missed"
    out = ["## Exhaustive opportunity","",
           f"The [registered test](../SCREEN.md) **{result} 2%** before rounding. Adding Regime "
           "and the best of 256 common read policies with free fallback to the least costly of columns "
           f"0–95 moved total query loss from {p['ref_bits']:.3f} to {p['oracle_bits']:.3f} bits. "
           f"Using only the {p['pool_bits']:.3f} raw pooled bits as denominator gives "
           f"{p['raw_opportunity_pct']:.6f}% savings. Only the charged result governs eligibility.","",
           "Each mask predicts in sequence. Hindsight selects the lowest integer mask among equal "
           "minimum costs after seeing the whole fragment. These choices are excluded from support "
           "decisions and training. Paths count distinct forecast digests within each fragment. "
           "Training sums those counts over eight fragments. Loss is in raw bits per byte.","",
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


def sensitivity(doc):
    p = doc["without_weather"]
    out = ["## Weather sensitivity","",
           "The support starts at logical byte 12,025. For weather alone this corresponds to "
           "byte 400 of the [reserved 2016–2025 continuation](../../worlds/CONTINUATION.md). "
           "Training still uses the first 1,024 original bytes. This changes the period in a familiar "
           "kind. Excluding weather as a destination leaves 128 paired visits. The historical donors stay fixed.","",
           f"With that omission, the exhaustive comparison saved {p['gain_bits']:.3f} of "
           f"{p['paid_bits']:.3f} charged bits ({p['opportunity_pct']:.6f}%). Full saved "
           f"{p['forward_full_vs_base_pct']:+.6f}% against Base and "
           f"{p['forward_full_vs_null_pct']:+.6f}% against Null.","",
           "Regime savings against each control with weather omitted, in raw bits per byte.","",
           "| Control | First 25 | Next 75 | Last 100 |","| --- | ---: | ---: | ---: |"]
    for key,rows in doc["windows"].items():
        values = [np.delete(row["homes"],WEATHER).mean() for row in rows]
        label = key.replace("_"," ").capitalize()
        out.append(f"| {label} | "+" | ".join(f"{v:+.6f}" for v in values)+" |")
    return out


def permissions(masks,access):
    """Count profile admissions from the current two cell indices before each group."""
    cells = np.arange(9)
    words = masks[...,None,None].astype(np.int64)
    allow_recent = (words >> cells[:,None]) & 1
    allow_older = (words >> cells) & 1
    result = np.stack([(access*(allow_recent+2*allow_older==k)).sum(axis=(-2,-1))
                       for k in range(4)],axis=-1)
    result[...,0] -= access[...,8,8]
    return result


def ratio(x,n):
    return f"{100*x/n:.3f}%" if n else "—"


def counts(a):
    out = ["## Returns and access to dormant profiles","",
           "The unrestricted assignment updates a shared archive under every read rule. A return "
           "means a dormant profile won the whole group and became active. Each row combines all "
           "32 spacings within each fragment once. These are overlapping views of the same bits. "
           "Only complete change groups count. Eligible groups start with a dormant profile.","",
           "| Sample | Groups | Active wins | Recent wins | Older wins | Fresh wins | Evictions | Eligible | Two dormant | Returns / groups | Returns / eligible |",
           "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |"]
    for label,arr in (("Training",a["train_stats"]),("Support",a["stats"][:,0]),("Query",a["stats"][:,1])):
        totals = arr.reshape(-1,8).sum(axis=0)
        returned = totals[2]+totals[3]
        cells = [label,*[f"{x:,}" for x in totals],ratio(returned,totals[0]),ratio(returned,totals[6])]
        out.append("| "+" | ".join(cells)+" |")
    out.extend(["","The next counts repeat each fragment for the 16 fitted seed rules. Each rule "
                "decides before the first bit of the group whether each dormant profile may contribute. "
                "The columns classify eligible groups by which profiles were admitted. Reads count profiles, "
                "so a group admitting both contributes two. Admission does not guarantee a return or a "
                "change in the final rounded prediction.","",
                "| Sample | Rule | Neither | Recent only | Older only | Both | Reads | Any admission / eligible |",
                "| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |"])
    masks = a["masks"]
    for j,sample in enumerate(("Support","Query")):
        for i,column in enumerate((96,97,98,100,101,102)):
            usage = permissions(masks[:,:,j,i],a["access"][:,j]).sum(axis=(0,1))
            name = score.LABELS[column].replace("_"," ").capitalize()
            reads = usage[1]+usage[2]+2*usage[3]
            cells = [sample,name,*[f"{x:,}" for x in usage],f"{reads:,}",ratio(usage[1:].sum(),usage.sum())]
            out.append("| "+" | ".join(cells)+" |")
    return out


def duplicates(doc,a):
    masks,h = a["masks"][:,:,1],a["hashes"]
    out = ["## Repeated decisions and forecasts","",
           "Mask counts span the 144 query visits. Swap identity retains the same mask but exchanges "
           "its decisions when two dormant profiles are available. No fit, No lag and No size show "
           "the effective masks when the corresponding indicator is always false. The last two "
           "columns compare whole forecast digests with Regime on the same visit.","",
           "| Rule | Distinct masks | Same mask | Same support path | Same query path |",
           "| --- | ---: | ---: | ---: | ---: |"]
    rules = [(77,None),(90,np.zeros((16,9))),(91,np.full((16,9),255))]
    rules += [(col,None) for col in range(92,96)]
    rules += [(col,masks[:,:,k]) for col,k in enumerate((0,1,2,0,3,4,5),96)]
    for col,rule in rules:
        label = score.LABELS[col].replace("_"," ").capitalize()
        cells = ["—","—"] if rule is None else [str(len(np.unique(rule))),
                                               str(np.count_nonzero(rule==masks[:,:,0]))]
        same = (h[...,col]==h[...,96]).sum(axis=(0,1))
        out.append(f"| {label} | "+" | ".join(cells+[str(x) for x in same])+" |")
    matches = np.any(h[:,:,1,:96]==h[:,:,1,96,None],axis=-1).sum()
    out.extend(["",f"Regime reproduced a Base path on {matches} of 144 queries. Within visits "
                f"{doc['duplicate_query']:,} of {144*103:,} causal query forecasts repeated a path. "
                f"Across support and query, {doc['duplicate_causal']:,} of {288*103:,} causal forecasts "
                f"repeated a path. Including hindsight gives {doc['duplicate_within']:,} repeats in "
                f"{288*104:,} paths.","",
                "Seeds eight places apart use the same historical panel for Regime. Decimal masks "
                "encode permission in the eight fit, lag and size cells, starting with the all-false cell.","",
                "| Home | Foreign masks for panels 1–8 | Local | Chronological R1–R4 |",
                "| --- | --- | ---: | --- |"])
    for w,name in enumerate(HOMES):
        foreign = ", ".join(str(v) for v in masks[:8,w,0])
        grown = ", ".join(str(v) for v in a["grown_masks"][w])
        out.append(f"| {name} | {foreign} | {masks[0,w,2]} | {grown} |")
    return out


def accounting(doc,a):
    w,wake = doc["physical"],doc["wake"]
    out = ["## Computation, memory and restart","",
           f"The main screen used **{doc['cpu_s']:.2f} CPU seconds** and **{doc['elapsed_s']:.2f} elapsed "
           f"seconds**. It included preparation, fitting, search, replay, scoring, the chronological "
           f"fits and restart. The final invocation reused {len(doc['reused'])} seed checkpoints. "
           "CPU includes recorded time for reused seeds. Elapsed time covers the final invocation. "
           "Earlier donor training, the order and groupwise analyses, standalone checks and report "
           "generation are outside this receipt.","",
           f"The sandbox ran {w['native_visits']:,} visits and compared {w['compared_packets']:,} packets "
           f"under two schedules. Restarting seed {wake['seed']} after support byte 81 reproduced all "
           f"{wake['next_predictions']:,} remaining predictions and synchronized state. This cost "
           f"{wake['steps']:,} of {doc['steps_with_wake']:,} total neuron steps.","",
           f"One foreign rule occupies one byte. The historical grid contains {a['training'].size:,} "
           f"mask prices and the recipient grid {a['grid'].size:,}. Public arrays occupy "
           f"{sum(x.nbytes for x in a.values()):,} bytes before compression, excluding temporary "
           "working memory and container overhead.","",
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


def render(doc,a):
    p = doc["pooled"]
    curves = [s.replace("Adapt","Regime").replace(", with no delayed blend","").replace("_"," ")
              for s in windows(doc)]
    body = menus(doc,score)
    body[2] = ("Loss is in raw bits per byte. Lower is better. The first least costly method on "
               "the full 200 support bytes remains fixed through all query prefixes. Native contains "
               "the original seven methods. Previous contains columns 0–89 including the prior duration controls. "
               "Base adds controls 90–95. Full adds Regime to Base. Null adds Shuffle "
               "reads to Base. Restricted menus remove the first six native controls and retain neutral.")
    out = ["# Can a recipient recognize a returning pattern before relearning it?","",opening(doc),"",
           f"Support selected Regime {p['full_regime_selected']} times in 144 visits and "
           f"{p['restricted_full_regime_selected']} times with six native choices removed. "
           f"The shuffled counts were {p['null_shuffle_reads_selected']} and "
           f"{p['restricted_null_shuffle_reads_selected']}. Full changed {p['full_changed_base']} "
           f"query paths and saved {p['forward_full_vs_base_pct']:+.6f}% against Base.","",
           *chronological(doc,a),"",*search(doc,a),"","## How to read the paired comparison","",
           "For each spacing from 2 to 33 the recipient models changes at the same position since "
           "the preceding group. The active profile and up to two dormant profiles compete with a "
           "fresh start. Prior observations within the current group revise the weights before each "
           "prediction. Only the read rule travels across homes. The archive resets between fragments.","",
           "Regime uses one 128-byte fragment per other home. Local regime uses eight earlier "
           "fragments of the destination. Shuffle reads permutes the eight permission bits. The "
           "other interventions remove cues or exchange which dormant profile a permission selects.","",
           "Deny blocks dormant reads, Allow admits both and Recent admits just the more recent one. "
           "Restart erases predictive counts at each switch of the common assignment. No archive "
           "uses a separate active and fresh competition with no stored dormant profiles. "
           "Private regime mixes the 256 read rules using preceding losses. Memoryless age is the "
           "stationary change estimator for each position.",
           "",*curves,"",*sensitivity(doc),"",*counts(a),"",*duplicates(doc,a),"",*body,
           *accounting(doc,a),"",
           "[Design](../SCREEN.md) · [Receipt](summary.json) · [Evidence](paths.npz) · [Generator](../report.py)"]
    return "\n".join(out)+"\n"


if __name__=="__main__":
    from regimes.screen import DEST
    from regimes.verify import verify
    summary = verify(private=False)
    with np.load(DEST/"paths.npz",allow_pickle=False) as archive:
        write(DEST/"RESULTS.md",render(summary,dict(archive)))
