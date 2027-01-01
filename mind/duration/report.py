"""Render the duration study from verified, public arrays without a raw stream."""
import numpy as np

from duration import score
from innovation.report import HOMES
from pooling.report import destinations,history,opening
from renewal.report import menus,write
from roles.report import windows

NAMES = ("R1","R2","R3","R4","Memoryless age","All ages","Private hazard","Local duration")
AGES = ("1","2","3","4","5–8","9–16","17–32","33–64","65+")
WEATHER = HOMES.index("Weather")


def chronological(doc,a):
    """Separate the full history fit from the historical subsample used by each seed."""
    h = doc["history"]
    out = history(h,NAMES,"Flipped cuts")
    changed = ", ".join(str(v) for v in h["rule_changes"])
    out.extend(["",f"Each round adds two chronological 128-byte segments from each of eight donors. "
                f"The three transitions changed {changed} of nine masks respectively. Each transition "
                "can flip 72 cuts and change 14,400 forecast codes. Controls remain fixed. These rounds "
                "reuse the same queries and differ from the eight-segment fits in the paired comparison.","",
                "### Last 100 bytes of the chronological query","",
                "The table compares the final fit against both local controls. Positive savings favor "
                "R4. Dropping weather removes it as a destination while preserving all historical fits.","",
                "| Comparison | Bits saved per byte | Drop one home | Without weather |",
                "| --- | ---: | ---: | ---: |"])
    prices = a["costs"][0,:,1]
    final = a["trace"][np.arange(9),1,a["grown_masks"][:,-1]]
    robust = True
    for name,col in zip(NAMES[-2:],(83,86),strict=True):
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
           f"The [registered test](../SCREEN.md) **{result} 2%** before rounding. Adding Duration "
           "and the best of 256 common partitions with free fallback to the least costly of columns "
           f"0–83 moved total query loss from {p['ref_bits']:.3f} to {p['oracle_bits']:.3f} bits. "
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
           "The support starts at logical byte 11,625. For weather alone this skips the last 63 original "
           "bytes and begins at byte zero of the [reserved 2016–2025 continuation](../../worlds/CONTINUATION.md). "
           "Training still uses the first 1,024 original bytes. This changes the period in a familiar "
           "kind. Excluding weather as a destination leaves 128 paired visits. The historical donors stay fixed.","",
           f"With that omission, the exhaustive comparison saved {p['gain_bits']:.3f} of "
           f"{p['paid_bits']:.3f} charged bits ({p['opportunity_pct']:.6f}%). Full saved "
           f"{p['forward_full_vs_base_pct']:+.6f}% against Base and "
           f"{p['forward_full_vs_null_pct']:+.6f}% against Null.","",
           "Duration savings against each control with weather omitted, in raw bits per byte.","",
           "| Control | First 25 | Next 75 | Last 100 |","| --- | ---: | ---: | ---: |"]
    for key,rows in doc["windows"].items():
        values = [np.delete(row["homes"],WEATHER).mean() for row in rows]
        label = key.replace("_"," ").capitalize()
        out.append(f"| {label} | "+" | ".join(f"{v:+.6f}" for v in values)+" |")
    return out


def counts(a):
    out = ["## Changes and censored runs","",
           "An exposure is a return to an initialized position. A change is an event. The final "
           "run in each position is right censored. Its last observed age adds a tail, with no "
           "extra exposure or event. Counts include each fragment once and pool all 32 widths. "
           "Each width views the same raw observations.","",
           "| Age | Training exposures | Events | Tails | Support exposures | Events | Tails | Query exposures | Events | Tails |",
           "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |"]
    blocks = []
    for s,t in ((a["train_stats"],a["train_tails"]),(a["stats"][:,0],a["tails"][:,0]),
                (a["stats"][:,1],a["tails"][:,1])):
        events = s.reshape(-1,9,2).sum(axis=0)
        tails = t.reshape(-1,9).sum(axis=0)
        blocks.append(np.column_stack((events,tails)))
    rows = np.column_stack(blocks)
    for name,row in zip((*AGES,"Total"),[*rows,rows.sum(axis=0)],strict=True):
        out.append(f"| {name} | "+" | ".join(f"{x:,}" for x in row)+" |")
    return out


def duplicates(doc,a):
    masks,h = a["masks"][:,:,1],a["hashes"]
    out = ["## Repeated decisions and forecasts","",
           "Mask counts span the 144 query visits. Short age keeps only the first three effective "
           "cuts. Scrambled and Shared counts keep the same mask but change its use. The last two "
           "columns compare whole forecast digests with "
           "Duration on the same visit.","",
           "| Rule | Distinct masks | Same mask | Same support path | Same query path |",
           "| --- | ---: | ---: | ---: | ---: |"]
    rules = [(i,np.full((16,9),m)) for i,m in enumerate((0,255,1),77)]
    rules += [(83,None)]+[(col,masks[:,:,k]) for col,k in enumerate((0,1,2,0,0,0),84)]
    for col,rule in rules:
        if col==89:
            rule = rule&7
        label = score.LABELS[col].replace("_"," ").capitalize()
        cells = ["—","—"] if rule is None else [str(len(np.unique(rule))),
                                               str(np.count_nonzero(rule==masks[:,:,0]))]
        same = (h[...,col]==h[...,84]).sum(axis=(0,1))
        out.append(f"| {label} | "+" | ".join(cells+[str(x) for x in same])+" |")
    matches = np.any(h[:,:,1,:84]==h[:,:,1,84,None],axis=-1).sum()
    out.extend(["",f"Duration reproduced a Base path on {matches} of 144 queries. Within visits "
                f"{doc['duplicate_query']:,} of {144*90:,} causal query forecasts repeated a path. "
                f"Across support and query, {doc['duplicate_causal']:,} of {288*90:,} causal forecasts "
                f"repeated a path. Including hindsight gives {doc['duplicate_within']:,} repeats in "
                f"{288*91:,} paths.","",
                "Seeds eight places apart use the same historical panel for Duration. Decimal masks "
                "encode the cut after the youngest age group in the least significant bit.","",
                "| Home | Foreign masks for panels 1–8 | Local | Chronological R1–R4 |",
                "| --- | --- | ---: | --- |"])
    for w,name in enumerate(HOMES):
        foreign = ", ".join(str(v) for v in masks[:8,w,0])
        grown = ", ".join(str(v) for v in a["grown_masks"][w])
        out.append(f"| {name} | {foreign} | {masks[0,w,2]} | {grown} |")
    return out


def accounting(doc,a):
    w,wake = doc["physical"],doc["wake"]
    proposals,edges,validation,paired,matched,ticks = a["merge_work"].sum(axis=(0,1))
    out = ["## Computation, memory and restart","",
           f"The main screen used **{doc['cpu_s']:.2f} CPU seconds** and **{doc['elapsed_s']:.2f} elapsed "
           f"seconds**. It included preparation, fitting, search, replay, scoring, the chronological "
           f"fits and restart. The final invocation reused {len(doc['reused'])} seed checkpoints. "
           "CPU includes recorded time for reused seeds. Elapsed time covers the final invocation. "
           "Earlier donor training, the separate order enumeration, standalone checks and report "
           "generation are outside this receipt.","",
           f"The sandbox ran {w['native_visits']:,} visits and compared {w['compared_packets']:,} packets "
           f"under two schedules. Restarting seed {wake['seed']} after support byte 81 reproduced all "
           f"{wake['next_predictions']:,} remaining predictions and synchronized state. This cost "
           f"{wake['steps']:,} of {doc['steps_with_wake']:,} total neuron steps.","",
           f"One foreign rule occupies one byte. The historical grid contains {a['training'].size:,} "
           f"mask prices and the recipient grid {a['grid'].size:,}. Public arrays occupy "
           f"{sum(x.nbytes for x in a.values()):,} bytes before compression, excluding temporary "
           "working memory and container overhead.","",
           f"The inherited pair controls made {proposals:,} proposal windows and examined "
           f"{edges:,} candidate edges. Of {validation:,} validation ticks, {paired:,} matched pairs, "
           f"requiring {2*paired:,} prices. The controls proposed {matched:,} pairs for blocks "
           f"covering {ticks:,} ticks across widths. Fresh pairs has a separate price bound below.","",
           "The comparison charges raw pooled query loss plus 5,504 program bits and 51,200 steps at "
           "1/65,536 bit per step for each visit. Extra fitting, search, support, selection, inference "
           "and storage are waived. This optimistic screen cannot establish retention or generalization "
           "at equal computing cost. The following counts include inherited controls. Terms count "
           "individual mixture contributions. Some rows are subsets of other rows.","",
           "The original 5,504-bit program charge is optimistic. The multipath sandbox worker "
           "declares 14,752 program bits. The inherited prices are part of the external prices. "
           "Pooled width ticks count distinct inputs. On this fresh four-worker run, each fork "
           "cached its own pooled history, so 921,600 distinct ticks required 3,686,400 computations. "
           "Recorded CPU includes those computations.","",
           "| [Recorded work](../screen.py) | Count |","| --- | ---: |"]
    out.extend(f"| {key.replace('_',' ').capitalize()} | {value:,} |" for key,value in w.items())
    return out


def render(doc,a):
    p = doc["pooled"]
    curves = [s.replace("Adapt","Duration").replace(", with no delayed blend","").replace("_"," ")
              for s in windows(doc)]
    body = menus(doc,score)
    body[2] = ("Loss is in raw bits per byte. Lower is better. The first least costly method on "
               "the full 200 support bytes remains fixed through all query prefixes. Native contains "
               "the original seven methods. Previous contains columns 0–76 including Fresh pairs. "
               "Base adds seven private hazard controls. Full adds Duration to Base. Null adds Shuffle "
               "cuts to Base. Restricted menus remove the first six native controls and retain neutral.")
    out = ["# Can experience transfer the duration of a run?","",opening(doc),"",
           f"Support selected Duration {p['full_duration_selected']} times in 144 visits and "
           f"{p['restricted_full_duration_selected']} times with six native choices removed. "
           f"The shuffled counts were {p['null_shuffle_cuts_selected']} and "
           f"{p['restricted_null_shuffle_cuts_selected']}. Full changed {p['full_changed_base']} "
           f"query paths and saved {p['forward_full_vs_base_pct']:+.6f}% against Base.","",
           *chronological(doc,a),"",*search(doc,a),"","## How to read the paired comparison","",
           "At each spacing from 2 to 33 the recipient predicts whether a bit will differ from the "
           "previous bit in the same position. It learns from changes and continuations. A transferred "
           "mask specifies which adjacent ages share counts. Only the mask travels. The recipient "
           "mixes spacings using prior losses and resets between support and query.","",
           "Duration uses one 128-byte fragment per other home. Local duration uses eight earlier "
           "fragments of the destination. Shuffle cuts permutes the foreign mask. Scrambled permutes "
           "age ranks, Shared counts pools evidence across positions and Short age caps age at four. "
           "Memoryless age pools all ages. All ages separates the nine groups. First age isolates age "
           "one. Flat hazard, Falling and Rising fix the change probability at 1/4, 1/(age+1) and "
           "age/(age+4) respectively. Private hazard mixes all 256 partitions using earlier losses.",
           "",*curves,"",*sensitivity(doc),"",*counts(a),"",*duplicates(doc,a),"",*body,
           *accounting(doc,a),"",
           "[Design](../SCREEN.md) · [Receipt](summary.json) · [Evidence](paths.npz) · [Generator](../report.py)"]
    return "\n".join(out)+"\n"


if __name__=="__main__":
    from duration.screen import DEST
    from duration.verify import verify
    summary = verify(private=False)
    with np.load(DEST/"paths.npz",allow_pickle=False) as archive:
        write(DEST/"RESULTS.md",render(summary,dict(archive)))
