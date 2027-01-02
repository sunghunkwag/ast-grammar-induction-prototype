"""Render the registered branching study using only the public archive."""
import numpy as np

from branching_memory import score
from innovation.report import HOMES
from pooling.report import history
from regimes.report import accounting
from renewal.report import write
from roles.report import windows

NAMES = ("R1","R2","R3","R4","Allow (greedy)","Always branch","Private branch","Local branch")
WEATHER = HOMES.index("Weather")


def interval(row):
    return f"[{row['lower']:+.11f}, {row['upper']:+.11f}]"


def opening(doc):
    p = doc["pooled"]
    key = "opportunity_pct"
    low,high = doc["omit_ranges"][key]
    return (f"**Hindsight saved {p[key]:.11f}%** of {p['paid_bits']:,.6f} charged bits. "
            f"The paired seed interval was {interval(doc['paired_95'][key])} and the paired "
            f"panel interval {interval(doc['grouped_95'][key])} percent. Dropping each home once "
            f"gave [{low:+.11f}, {high:+.11f}] percent. The expanded class improved "
            f"{p['improved']} of 144 queries for a total of {p['gain_bits']:.9f} bits.")


def destinations(doc):
    out = ["## Destination differences","",
           "The first two columns give percentages of the original charge. Remaining columns "
           "give mean prefix losses in raw bits per byte.","",
           "| Home | Opportunity | Full vs Base | "+" | ".join(NAMES)+" |",
           "| --- | ---: | ---: |"+" ---: |"*len(NAMES)]
    for name,row,rates in zip(HOMES,doc["homes"],doc["history"]["homes"],strict=True):
        vals = " | ".join(f"{v:.6f}" for v in rates)
        out.append(f"| {name} | {row['opportunity_pct']:.11f} | {row['forward_full_vs_base_pct']:+.11f} | {vals} |")
    return out


def chronological(doc,a):
    """Keep the four cumulative fits apart from the paired one-segment fits."""
    h = doc["history"]
    out = history(h,NAMES,"Flipped mask bits")
    changed = ", ".join(str(v) for v in h["rule_changes"])
    out.extend(["",f"Each round adds two chronological 128-byte segments from each of eight donors. "
                f"The three transitions changed {changed} of nine masks respectively. Each transition "
                "can flip 36 mask bits and change 14,400 forecast codes. These rounds reuse the same "
                "queries. The paired comparison uses one segment per donor.","",
                "### Last 100 bytes of the chronological query","",
                "Positive savings favor R4. Removing weather as a destination preserves its "
                "historical observations as a donor for the other homes.","",
                "| Comparison | Bits saved per byte | Drop one home | Without weather |",
                "| --- | ---: | ---: | ---: |"])
    prices = a["costs"][0,:,1]
    final = a["trace"][np.arange(9),1,a["grown_masks"][:,-1]]
    robust = True
    for name,col in zip(NAMES[-3:],(115,117,120),strict=True):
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
                f"R4 **{result}** the requirement to beat all three controls late, including with each "
                "destination omitted. The separate order analysis must also pass for a robust curve. "
                "No order can change eligibility.","",*destinations(doc)])
    return out


def search(doc,a):
    p = doc["pooled"]
    result = "reached" if doc["decision"]=="implement" else "missed"
    out = ["## Exhaustive opportunity","",
           f"The [registered test](../SCREEN.md) **{result} 2%** before rounding. Adding Branch "
           "and the best of 16 branching rules with free fallback to the least costly of columns "
           f"0–117 moved total query loss from {p['ref_bits']:,.9f} to {p['oracle_bits']:,.9f} bits. "
           f"Using only the {p['pool_bits']:,.6f} raw pooled bits as denominator gives "
           f"{p['raw_opportunity_pct']:.11f}% savings. Only the charged result governs eligibility.","",
           "Each mask predicts in sequence. Hindsight selects the lowest integer mask among equal "
           "minimum costs after seeing the whole fragment. These choices are excluded from support "
           "decisions and training. Paths count distinct forecast digests within each fragment. "
           "Training sums those counts over eight fragments. Loss is in raw bits per byte.","",
           "| Home | Training paths / 128 | Support paths / 16 | Best mask | Loss | Query paths / 16 | Best mask | Loss |",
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
           "The support starts at logical byte 12,825. For weather alone this corresponds to "
           "byte 1,200 of the [reserved 2016–2025 continuation](../../worlds/CONTINUATION.md). "
           "Training still uses the first 1,024 original bytes. This changes the period in a familiar "
           "kind. Excluding weather as a destination leaves 128 paired visits. The historical donors stay fixed.","",
           f"With that omission, the exhaustive comparison saved {p['gain_bits']:.9f} of "
           f"{p['paid_bits']:,.6f} charged bits ({p['opportunity_pct']:.11f}%). Full saved "
           f"{p['forward_full_vs_base_pct']:+.11f}% against Base and "
           f"{p['forward_full_vs_null_pct']:+.11f}% against Null.","",
           "Branch savings against each control with weather omitted, in raw bits per byte.","",
           "| Control | First 25 | Next 75 | Last 100 |","| --- | ---: | ---: | ---: |"]
    for key,rows in doc["windows"].items():
        values = [np.delete(row["homes"],WEATHER).mean() for row in rows]
        label = key.replace("_"," ").capitalize()
        out.append(f"| {label} | "+" | ".join(f"{v:+.6f}" for v in values)+" |")
    return out


def paired_totals(table,masks):
    """Pick each seed's own trajectory before pooling across widths and visits."""
    by_mask = table.sum(axis=1)
    return by_mask[np.arange(9),masks].sum(axis=(0,1))


def counts(a):
    out = ["## What survived the pruning decision?","",
           "An update follows a complete change group. A proposed successor can coincide with "
           "another, in which case the masses combine. Scheduled proposals include padding. "
           "Live proposals exclude it. Distinct counts are local to each update. Merges count "
           "live proposals beyond the distinct successors.","",
           "The training and recipient bank rows count all 16 masks once per fragment, before "
           "any selection. Support and query rows below them count the trajectory actually "
           "chosen for each of 144 visits, repeating the fixed and local rules with the same "
           "weight as Branch. Each fragment contributes all 32 widths. These are overlapping "
           "observations. A private mixture follows all paths and has no single history.","",
           "| Sample | Rule | Updates | Scheduled | Live | Distinct | Merges | Leader evictions |",
           "| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |"]
    rows = []
    for sample,prefix in (("Training","train_"),("Recipients","")):
        totals = [a[prefix+k].sum(axis=(0,1,2,3)) for k in ("stats","cells")]
        rows.append((sample,"Entire bank",*totals))
    for j,sample in enumerate(("Support","Query")):
        masks = a["masks"][:,:,j]
        for col,m in ((114,0),(115,15),(116,12),(118,masks[...,0]),(120,masks[...,2])):
            chosen = np.broadcast_to(m,(16,9))
            totals = [paired_totals(a[k][:,j],chosen) for k in ("stats","cells")]
            rows.append((sample,score.LABELS[col].replace("_"," ").capitalize(),*totals))
    for sample,rule,t,_ in rows:
        out.append(f"| {sample} | {rule} | "+" | ".join(f"{t[i]:,}" for i in (0,10,1,2,3,9))+" |")
    out.extend(["","### Retained pairs and recoveries","",
                "A recovery means the new winner first originated in the previous second parent. "
                "Close immature recoveries count those events after a close decision with fewer "
                "than four prior groups in the winning profile. Retained pairs include the last "
                "complete update even if another complete group never follows. A recovery need "
                "not lower coding loss.","",
                "| Sample | Rule | No runner | With runner | Close | Close immature | Retained pairs | Recoveries | Close immature recoveries |",
                "| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |"])
    for sample,rule,t,c in rows:
        values = (t[11],t[4],t[5],c[2],t[6],t[7],t[8])
        out.append(f"| {sample} | {rule} | "+" | ".join(f"{v:,}" for v in values)+" |")
    return out


def duplicates(doc,a):
    masks,h = a["masks"][:,:,1],a["hashes"]
    out = ["## Repeated decisions and forecasts","",
           "Mask counts span the 144 query visits. Ablations show the effective mask when "
           "the corresponding close or maturity indicator is suppressed or "
           "inverted. The last two columns compare complete forecast digests with Branch "
           "on the same visit.","",
           "| Rule | Distinct masks | Same mask | Same support path | Same query path |",
           "| --- | ---: | ---: | ---: | ---: |"]
    rules = [(col,None) for col in (91,106,107)]
    rules += [(114,np.zeros((16,9))),(115,np.full((16,9),15)),(116,np.full((16,9),12)),(117,None)]
    rules += [(col,masks[:,:,k]) for k,col in enumerate(range(118,125))]
    for col,rule in rules:
        label = score.LABELS[col].replace("_"," ").capitalize()
        cells = ["—","—"] if rule is None else [str(len(np.unique(rule))),
                                               str(np.count_nonzero(rule==masks[:,:,0]))]
        same = (h[...,col]==h[...,118]).sum(axis=(0,1))
        out.append(f"| {label} | "+" | ".join(cells+[str(x) for x in same])+" |")
    matches = np.any(h[:,:,1,:118]==h[:,:,1,118,None],axis=-1).sum()
    out.extend(["",f"Branch reproduced a Base path on {matches} of 144 queries. Within visits "
                f"{doc['duplicate_query']:,} of {144*125:,} causal query forecasts repeated a path. "
                f"Across support and query, {doc['duplicate_causal']:,} of {288*125:,} causal forecasts "
                f"repeated a path. Including hindsight gives {doc['duplicate_within']:,} repeats in "
                f"{288*126:,} paths.","",
                "Seeds eight places apart use the same historical panel for Branch. Decimal masks "
                "encode pair retention in the four close and maturity cells, starting with the all-false cell.","",
                "| Home | Foreign masks for panels 1–8 | Local | Chronological R1–R4 |",
                "| --- | --- | ---: | --- |"])
    for w,name in enumerate(HOMES):
        foreign = ", ".join(str(v) for v in masks[:8,w,0])
        grown = ", ".join(str(v) for v in a["grown_masks"][w])
        out.append(f"| {name} | {foreign} | {masks[0,w,2]} | {grown} |")
    return out


def menus(doc):
    p = doc["pooled"]
    out = ["## Support-selected forecasts","",
           "Loss is in raw bits per byte. Lower is better. The first least costly method on "
           "the full 200 support bytes remains fixed through all query prefixes. Native contains "
           "the original seven methods. Previous contains columns 0–113 including the earlier "
           "consolidation controls. Base adds controls 114–117. Full adds Branch to Base. Null "
           "adds Shuffle branch to Base. Restricted menus remove the first six native controls "
           "and retain neutral.","",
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
    curves = [s.replace("Adapt","Branch").replace(", with no delayed blend","").replace("_"," ")
              for s in windows(doc)]
    work = accounting(doc,a)
    work = [s.replace("One foreign rule occupies one byte.",
                      "One foreign rule carries four bits in one unsigned byte.") for s in work]
    out = ["# Can donors teach when to keep a second history?","",opening(doc),"",
           f"Support selected Branch {p['full_branch_selected']} times in 144 visits and "
           f"{p['restricted_full_branch_selected']} times with six native choices removed. "
           f"The corresponding shuffled counts were {p['null_shuffle_branch_selected']} and "
           f"{p['restricted_null_shuffle_branch_selected']}. Full changed {p['full_changed_base']} "
           f"query paths and saved {p['forward_full_vs_base_pct']:+.11f}% against Base.","",
           *chronological(doc,a),"",*search(doc,a),"","## How to read the paired comparison","",
           "For widths 2 through 33 each parent history has up to three profiles. Its active and "
           "dormant profiles compete with a fresh start. After each complete change group, merge "
           "identical successors and keep the leader. The four-bit rule decides whether to keep "
           "the runner as well. A close runner has at least half the leader’s mass. A mature "
           "leader has at least four groups before this update. All histories reset per fragment.","",
           "Duplicate history fills the second slot with a copy and discards its contribution. "
           "It matches the single greedy writer Allow (91). Always branch keeps a runner whenever "
           "one exists. Close branch keeps it on close calls. Private branch mixes all 16 paths "
           "by their preceding losses. Private commit and Consolidate are the earlier write controls.","",
           "Branch transfers a four-bit rule fitted on one 128-byte segment per other home. Local "
           "branch uses eight earlier segments of the destination. Shuffle branch permutes the rule "
           "bits. No close and No mature set that cue to zero. Invert close and Invert mature "
           "complement the indicated cue. The mask index is twice the close indicator plus the "
           "maturity indicator, least significant bit first.","",
           *curves,"",*sensitivity(doc),"",*counts(a),"",*duplicates(doc,a),"",*menus(doc),*work,"",
           "[Design](../SCREEN.md) · [Receipt](summary.json) · [Evidence](paths.npz) · [Generator](../report.py)"]
    return "\n".join(out)+"\n"


if __name__=="__main__":
    from branching_memory.screen import DEST
    from branching_memory.verify import verify
    summary = verify(private=False)
    with np.load(DEST/"paths.npz",allow_pickle=False) as archive:
        write(DEST/"RESULTS.md",render(summary,dict(archive)))
