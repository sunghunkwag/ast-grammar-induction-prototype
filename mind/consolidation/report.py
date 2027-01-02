"""Render the consolidation study from verified, public arrays without a raw stream."""
import numpy as np

from consolidation import score
from regimes.report import accounting,ratio
from innovation.report import HOMES
from pooling.report import destinations,history,opening
from renewal.report import menus,write
from roles.report import windows

NAMES = ("R1","R2","R3","R4","Allow (immediate writes)","Delayed commit","Private commit","Local commit")
WEATHER = HOMES.index("Weather")


def chronological(doc,a):
    """Separate the full history fit from the historical subsample used by each seed."""
    h = doc["history"]
    out = history(h,NAMES,"Flipped mask bits")
    masks = a["grown_masks"]
    credit = a["credits"][:,1]
    flips = (masks[:,:-1]^masks[:,1:]).T
    actual = admissions(flips,credit).sum(axis=(1,2))
    total = credit[...,:8].sum()
    count = ", ".join(f"{n:,}" for n in actual)
    changed = ", ".join(str(v) for v in h["rule_changes"])
    out.extend(["",f"Each round adds two chronological 128-byte segments from each of eight donors. "
                f"The three transitions changed {changed} of nine masks respectively. Each transition "
                "can flip 72 mask bits and change 14,400 forecast codes. Across all widths, the masks "
                f"changed {count} actual write decisions respectively out of {total:,} eligible "
                "validations per transition. Counts include final decisions with no later forecast. "
                "These rounds reuse the same queries and differ from the eight-segment fits in the paired comparison.","",
                "### Last 100 bytes of the chronological query","",
                "The table compares the final fit against both local controls. Positive savings favor "
                "R4. Dropping weather removes it as a destination while preserving all historical fits.","",
                "| Comparison | Bits saved per byte | Drop one home | Without weather |",
                "| --- | ---: | ---: | ---: |"])
    prices = a["costs"][0,:,1]
    final = a["trace"][np.arange(9),1,a["grown_masks"][:,-1]]
    robust = True
    for name,col in zip(NAMES[-2:],(106,109),strict=True):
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
           f"The [registered test](../SCREEN.md) **{result} 2%** before rounding. Adding Consolidate "
           "and the best of 256 consolidation rules with free fallback to the least costly of columns "
           f"0–106 moved total query loss from {p['ref_bits']:.3f} to {p['oracle_bits']:.3f} bits. "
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
           "The support starts at logical byte 12,425. For weather alone this corresponds to "
           "byte 800 of the [reserved 2016–2025 continuation](../../worlds/CONTINUATION.md). "
           "Training still uses the first 1,024 original bytes. This changes the period in a familiar "
           "kind. Excluding weather as a destination leaves 128 paired visits. The historical donors stay fixed.","",
           f"With that omission, the exhaustive comparison saved {p['gain_bits']:.3f} of "
           f"{p['paid_bits']:.3f} charged bits ({p['opportunity_pct']:.6f}%). Full saved "
           f"{p['forward_full_vs_base_pct']:+.6f}% against Base and "
           f"{p['forward_full_vs_null_pct']:+.6f}% against Null.","",
           "Consolidate savings against each control with weather omitted, in raw bits per byte.","",
           "| Control | First 25 | Next 75 | Last 100 |","| --- | ---: | ---: | ---: |"]
    for key,rows in doc["windows"].items():
        values = [np.delete(row["homes"],WEATHER).mean() for row in rows]
        label = key.replace("_"," ").capitalize()
        out.append(f"| {label} | "+" | ".join(f"{v:+.6f}" for v in values)+" |")
    return out


def admissions(masks,credits):
    """Tally accepted updates by credit and return, excluding unvalidated groups."""
    bits = (masks[...,None].astype(np.int64)>>np.arange(8))&1
    counts = credits[...,:8].sum(axis=-2)
    return (bits*counts).reshape(*masks.shape,4,2).sum(axis=-1)


def counts(a):
    out = ["## Delayed credit and permanent writes","",
           "The original unrestricted writer supplies assignments to every rule. Each complete "
           "change group contributes one pending vector. A new or initially empty winner has no "
           "earlier vector to validate. Otherwise a stay or a return supplies exactly one validation. "
           "Positive means that the earlier vector strictly improved the likelihood of the new group "
           "in the routing archive. The table pools the 32 overlapping widths once per fragment.","",
           "| Sample | Complete groups | No prior vector | Stays | Positive on stays | Returns | Positive on returns | Evictions |",
           "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |"]
    for name,stat,credit in (("Training",a["train_stats"],a["train_credits"]),
                             ("Support",a["stats"][:,0],a["credits"][:,0]),
                             ("Query",a["stats"][:,1],a["credits"][:,1])):
        totals = stat.reshape(-1,8).sum(axis=0)
        c = credit.reshape(-1,9).sum(axis=0)
        stays,returns = c[[0,1,4,5]].sum(),c[[2,3,6,7]].sum()
        cells = [name,f"{totals[0]:,}",f"{c[8]:,}",f"{stays:,}",ratio(c[4]+c[5],stays),
                 f"{returns:,}",ratio(c[6]+c[7],returns),f"{totals[5]:,}"]
        out.append("| "+" | ".join(cells)+" |")
    out.extend(["","### Which pending vectors became permanent?","",
                "Repeat each fragment under the 16 paired rules. Each entry counts admissions "
                "of earlier vectors. The first four numeric columns distinguish the validating "
                "group’s assignment and whether the earlier evidence helped. Acceptance divides "
                "admissions by all eligible validations, excluding groups without prior vectors. "
                "The same validation may recur across seeds. The private mixture has no single mask.","",
                "| Sample | Rule | Other stay | Other return | Positive stay | Positive return | Total | Eligible | Acceptance |",
                "| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |"])
    for j,sample in enumerate(("Support","Query")):
        credits = a["credits"][:,j]
        eligible = 16*credits[...,:8].sum()
        fixed = [np.full((16,9),m) for m in (0,255,240)]
        for col,mask in zip((103,104,105,*range(107,114)),(*fixed,*a["masks"][:,:,j].transpose(2,0,1)),strict=True):
            n = admissions(mask,credits).sum(axis=(0,1))
            cells = [sample,score.LABELS[col].replace("_"," ").capitalize(),*[f"{v:,}" for v in n],
                     f"{n.sum():,}",f"{eligible:,}",ratio(n.sum(),eligible)]
            out.append("| "+" | ".join(cells)+" |")
    return out


def duplicates(doc,a):
    masks,h = a["masks"][:,:,1],a["hashes"]
    out = ["## Repeated decisions and forecasts","",
           "Mask counts span the 144 query visits. Ablations show the effective mask when "
           "the corresponding credit, return or size indicator is suppressed, or credit is "
           "inverted. The last two columns compare complete forecast digests with Consolidate "
           "on the same visit.","",
           "| Rule | Distinct masks | Same mask | Same support path | Same query path |",
           "| --- | ---: | ---: | ---: | ---: |"]
    rules = [(col,None) for col in (91,92,95)]
    rules += [(103,np.zeros((16,9))),(104,np.full((16,9),255)),(105,np.full((16,9),240)),(106,None)]
    rules += [(col,masks[:,:,k]) for k,col in enumerate(range(107,114))]
    for col,rule in rules:
        label = score.LABELS[col].replace("_"," ").capitalize()
        cells = ["—","—"] if rule is None else [str(len(np.unique(rule))),
                                               str(np.count_nonzero(rule==masks[:,:,0]))]
        same = (h[...,col]==h[...,107]).sum(axis=(0,1))
        out.append(f"| {label} | "+" | ".join(cells+[str(x) for x in same])+" |")
    matches = np.any(h[:,:,1,:107]==h[:,:,1,107,None],axis=-1).sum()
    out.extend(["",f"Consolidate reproduced a Base path on {matches} of 144 queries. Within visits "
                f"{doc['duplicate_query']:,} of {144*114:,} causal query forecasts repeated a path. "
                f"Across support and query, {doc['duplicate_causal']:,} of {288*114:,} causal forecasts "
                f"repeated a path. Including hindsight gives {doc['duplicate_within']:,} repeats in "
                f"{288*115:,} paths.","",
                "Seeds eight places apart use the same historical panel for Consolidate. Decimal masks "
                "encode writes in the eight credit, return and size cells, starting with the all-false cell.","",
                "| Home | Foreign masks for panels 1–8 | Local | Chronological R1–R4 |",
                "| --- | --- | ---: | --- |"])
    for w,name in enumerate(HOMES):
        foreign = ", ".join(str(v) for v in masks[:8,w,0])
        grown = ", ".join(str(v) for v in a["grown_masks"][w])
        out.append(f"| {name} | {foreign} | {masks[0,w,2]} | {grown} |")
    return out


def render(doc,a):
    p = doc["pooled"]
    curves = [s.replace("Adapt","Consolidate").replace(", with no delayed blend","").replace("_"," ")
              for s in windows(doc)]
    body = menus(doc,score)
    body[2] = ("Loss is in raw bits per byte. Lower is better. The first least costly method on "
               "the full 200 support bytes remains fixed through all query prefixes. Native contains "
               "the original seven methods. Previous contains columns 0–102 including the prior "
               "regime controls. Base adds controls 103–106. Full adds Consolidate to Base. Null "
               "adds Shuffle credit to Base. Restricted menus remove the first six native controls "
               "and retain neutral.")
    out = ["# Can delayed feedback teach a learner which experiences to keep?","",opening(doc),"",
           f"Support selected Consolidate {p['full_consolidate_selected']} times in 144 visits and "
           f"{p['restricted_full_consolidate_selected']} times with six native choices removed. "
           f"The shuffled counts were {p['null_shuffle_credit_selected']} and "
           f"{p['restricted_null_shuffle_credit_selected']}. Full changed {p['full_changed_base']} "
           f"query paths and saved {p['forward_full_vs_base_pct']:+.6f}% against Base.","",
           *chronological(doc,a),"",*search(doc,a),"","## How to read the paired comparison","",
           "For each width from 2 through 33 the recipient predicts changes in corresponding positions. "
           "The active profile and up to two dormant profiles compete with a fresh start. The "
           "active profile uses committed counts and its latest pending observation. Dormant profiles "
           "use committed counts alone. The common writer assigns a completed group after all its "
           "bits have been scored. The selected profile can then validate its previous pending vector. "
           "All private counts reset before each fragment.","",
           "Consolidate transfers an eight-bit rule fitted on one 128-byte segment per other home. "
           "Local commit uses eight earlier segments of the destination. Shuffle credit permutes "
           "the rule bits. No credit, No return and No size commit suppress one cue. Invert credit "
           "flips the credit flag. Never commit discards every validated vector. Delayed commit "
           "accepts all of them. Positive credit accepts only strict improvements. Private commit "
           "mixes all 256 write rules using earlier losses.","",
           "The immediate-write reference here is Allow (column 91). It reads both dormant profiles "
           "and incorporates each assigned group at once. Recent (92) permits only the most recent "
           "dormant profile. Private regime (95) mixes the earlier read rules. The older method "
           "named Immediate (53) belongs to a separate experiment on overlapping causes.",
           "",*curves,"",*sensitivity(doc),"",*counts(a),"",*duplicates(doc,a),"",*body,
           *accounting(doc,a),"",
           "[Design](../SCREEN.md) · [Receipt](summary.json) · [Evidence](paths.npz) · [Generator](../report.py)"]
    return "\n".join(out)+"\n"


if __name__=="__main__":
    from consolidation.screen import DEST
    from consolidation.verify import verify
    summary = verify(private=False)
    with np.load(DEST/"paths.npz",allow_pickle=False) as archive:
        write(DEST/"RESULTS.md",render(summary,dict(archive)))
