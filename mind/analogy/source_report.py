"""Compare all donor subsets on the same support and query fragments."""
from fractions import Fraction
from math import comb, sqrt

import numpy as np

from hiring.controls import check
from innovation.report import HOMES
from specialize.score import CHARGE

METHODS = ("Average single","Support single","Support subset","All donors",
           "Local","Query single","Query subset")
EFFECTS = ("All minus support subset","Local minus support subset",
           "All minus Local","Query subset minus Local")
LENGTHS = np.array([25,100,200])
MASKS = np.arange(1,256)
SIZE = np.array([int(m).bit_count() for m in MASKS])
GROUPS = (tuple(range(9)),*(tuple(j for j in range(9) if j!=w) for w in range(9)))


def addition_effects(query):
    """Each donor joins a nonempty set. Balance sizes first, sets second."""
    savings = np.zeros((9,9,7))
    averaged = np.zeros((9,9))
    for w,row in enumerate(query):
        prices = [Fraction(float(x)) for x in row]
        for j,source in enumerate(i for i in range(9) if i!=w):
            flag = 1<<j
            effects = []
            for k in range(1,8):
                before = MASKS[(SIZE==k)&((MASKS&flag)==0)]
                total = sum(prices[m-1]-prices[(m|flag)-1] for m in before)
                check(len(before)==comb(7,k),"Invalid donor addition schedule")
                effects.append(total/(200*len(before)))
            savings[w,source] = effects
            averaged[w,source] = float(sum(effects)/7)
    return averaged,savings


def analyze(price,baseline):
    """Summaries retain individual homes and make selection on a full fragment."""
    check(price.shape==(9,255,2,3) and baseline.shape==(16,9,2,216,3),"Source panel shape")
    for values in (price,baseline):
        check(values.dtype==np.float64 and np.isfinite(values).all()
              and (np.diff(values,axis=-1,prepend=0.)>0).all(),"Invalid prefix prices")
    local = baseline[:,:,:,205]
    check(np.all(local==local[:1]),"Seed-dependent Local")
    single = MASKS[SIZE==1]
    # np.argmin returns the first tie in ascending integer mask order.
    masks = np.stack([menu[price[:,menu-1,t,2].argmin(axis=1)]
                      for t in (0,1) for menu in (single,MASKS)],axis=1)
    a,b,c,d = np.moveaxis(price[np.arange(9)[:,None],masks-1],1,0)
    full = price[:,-1]
    rates = np.stack((price[:,single-1].mean(axis=1),a,b,full,local[0],c,d),axis=1)/LENGTHS
    sizes = np.stack([price[:,SIZE==k].mean(axis=1) for k in range(1,9)],axis=1)/LENGTHS
    additions,by_size = addition_effects(price[:,:,1,2])

    # Compare exact endpoint prices before rounding the reported per-byte means.
    all_bits,pick,own,oracle = [[Fraction(float(v)) for v in x[:,1,2]]
                               for x in (full,b,local[0],d)]
    savings = [(all_bits[w]-pick[w],own[w]-pick[w],
                all_bits[w]-own[w],oracle[w]-own[w]) for w in range(9)]
    base = baseline[:,:,1,:207,2].min(axis=2)
    per_home = []
    for w in range(9):
        raw = sum(map(Fraction,baseline[:,w,1,0,2].tolist()))
        ref = list(map(Fraction,base[:,w].tolist()))
        gain = sum(max(0,n-oracle[w]) for n in ref)
        per_home.append((raw+16*Fraction(CHARGE),sum(ref),gain,sum(n>oracle[w] for n in ref)))

    effects,fallback = [],[]
    sufficient = True
    for keep in GROUPS:
        delta = [sum(savings[w][j] for w in keep) for j in range(4)]
        sufficient &= min(delta[:2])>=20*len(keep)
        effects.append([float(v/(200*len(keep))) for v in delta])
        paid,reference,gain,n = [sum(per_home[w][j] for w in keep) for j in range(4)]
        fallback.append([float(paid),float(reference),float(gain),float(100*gain/paid),n])
    return dict(masks=masks,rates=rates,sizes=sizes,additions=additions,by_size=by_size,
                home_effects=np.array([[float(v/200) for v in row] for row in savings]),
                effects=np.array(effects),fallback=np.array(fallback),sufficient=bool(sufficient))


def interval(x):
    """Descriptive two-sided 95% t interval over 9 homes, or 8 eligible recipients."""
    n = len(x)
    multiplier = {9:2.306004135204166,8:2.3646242515927844}[n]
    half = multiplier*x.std(ddof=1)/sqrt(n)
    return f"[{x.mean()-half:+.6f}, {x.mean()+half:+.6f}]"


def row(*cells):
    return "| "+" | ".join(map(str,cells))+" |"


def figures(values):
    return [f"{v:+.6f}" for v in values]


def table(title,labels,values):
    out = ["",title,"",row("Rule","Support 25","Support 100","Support 200",
                          "Query 25","Query 100","Query 200"),"| --- |"+" ---: |"*6]
    for name,means in zip(labels,values.mean(axis=0),strict=True):
        out.append(row(name,*(f"{v:.6f}" for v in means.flat)))
    return out


def render(doc,price,policy,tags,baseline):
    check(policy.shape==(9,255) and tags.shape==(9,255,2) and
          policy.dtype==tags.dtype==np.dtype("S64"),"Source digest shape")
    result = analyze(price,baseline)
    rates,sizes = result["rates"],result["sizes"]
    effects,fallback = result["effects"],result["fallback"]
    status = "met" if result["sufficient"] else "missed"
    all_gain,local_gain,difference,left = effects[0]
    out = ["# Can a different mix of donors close the gap to local training?", "",
           f"Choosing a subset on support **{status} the registered criterion**. "
           f"It saved {all_gain:+.6f} bits per byte against all donors and {local_gain:+.6f} "
           "against Local on the 200-byte query. The [criterion](../SOURCES.md) requires both "
           "savings to reach 0.10 overall and after every one-home exclusion.","",
           f"The signed gap to Local was {difference:+.6f} bits per byte for all donors and "
           f"{left:+.6f} for the best whole-query subset in hindsight. Positive gaps favor Local. "
           "A choice that requires seeing the query cannot serve as a forecast. This exploratory "
           "analysis reuses the same nine destinations and cannot change the implementation decision.","",
           "## Paired endpoint effects","",
           "Differences are in raw bits per byte. Each interval is a descriptive paired 95% t interval "
           "across the nine homes. Shared donors and previously inspected questions limit interpretation. "
           "The 16 seeds share these questions. No seed-level replication is implied.","",
           row("Query contrast","Mean","Home 95%"),"| --- | ---: | ---: |"]
    for name,v in zip(EFFECTS,result["home_effects"].T,strict=True):
        out.append(row(name,f"{v.mean():+.6f}",interval(v)))
    out.extend(["","## Exclusions and free fallback","",
                "Drop each home from scoring only. All four contrasts use query endpoints. "
                "The third and fourth columns of differences measure the remaining gap to Local.","",
                row("Omit",*EFFECTS),"| --- |"+" ---: |"*4])
    for name,v in zip(("None",*HOMES),effects,strict=True):
        out.append(row(name,*figures(v)))
    out.extend(["","Give all 255 paths free fallback to the cheapest whole-query Base path in columns "
                "0–206 for each seed and home. The denominator is pooled raw query bits plus 5,504 "
                "program bits and 51,200 steps at 1/65,536 bit per step per visit. This retrospective "
                "limit waives extra fitting, candidate search, support, inference and storage.","",
                row("Omit","Visits","Charge in bits","Base bits","Bits saved","Charged %","Improved"),
                "| --- |"+" ---: |"*6])
    for name,keep,values in zip(("None",*HOMES),GROUPS,fallback,strict=True):
        paid,ref,gain,pct,n = values
        out.append(row(name,len(keep)*16,f"{paid:,.6f}",f"{ref:,.6f}",f"{gain:,.9f}",
                       f"{pct:.11f}",int(n)))
    out += table("## Prices across all homes",METHODS,rates)
    out.extend(["","Each cell is raw loss per byte averaged equally over homes. Support single and "
                "Support subset minimize whole support loss and keep their choices through query. "
                "Query single and Query subset choose by whole query loss in hindsight. Every column "
                "uses the same choice for a given rule and home. Ties go to the smallest mask. "
                "Average single weights each of eight singletons equally.","",
                "## Paired differences at all prefixes","",
                "Positive savings favor the named rule over Local. Omit Local's "
                "zero difference. Intervals use paired home differences. Each range excludes one home at a time.","",
                row("Rule","Fragment","Bytes","Savings","Home 95%","Drop one home"),
                "| --- | --- | ---: | ---: | ---: | ---: |"])
    for j,name in enumerate(METHODS):
        if name=="Local":
            continue
        for t,k in np.ndindex(2,3):
            diff = rates[:,4,t,k]-rates[:,j,t,k]
            omit = (diff.sum()-diff)/8
            out.append(row(name,("Support","Query")[t],LENGTHS[k],f"{diff.mean():+.6f}",
                           interval(diff),f"[{omit.min():+.6f}, {omit.max():+.6f}]"))
    out += table("## Mean price by number of donors",
                 [f"{k} ({comb(8,k)} subsets)" for k in range(1,9)],sizes)
    out.extend(["","Each recipient contributes the mean of all subsets of the stated cardinality. "
                "One donor supplies eight earlier 128-byte segments, matching Local's 1,024 bytes. "
                "A subset of k donors receives k times that history, up to 8,192 bytes. The smoothing "
                "pseudocount also scales by k. Differences across sizes therefore reflect evidence "
                "volume as well as donor composition.","",
                "## Which donors were chosen?","",
                "Each decimal mask uses the column order in the donor table below with the recipient "
                "removed. The lowest bit selects the first remaining donor. Mask 255 includes all eight. "
                "The final columns count distinct table, support and query digests out of 255 per home.","",
                row("Home","Support single","Support subset","Query single","Query subset",
                    "Tables","Support paths","Query paths"),"| --- |"+" ---: |"*7])
    for w,name in enumerate(HOMES):
        unique = [len(set(a)) for a in (policy[w],tags[w,:,0],tags[w,:,1])]
        out.append(row(name,*result["masks"][w],*unique))
    out.extend(["","## Query loss at 200 bytes by home","",
                row("Home",*METHODS),"| --- |"+" ---: |"*len(METHODS)])
    for home,vals in zip(HOMES,rates[:,:,1,2],strict=True):
        out.append(row(home,*(f"{x:.6f}" for x in vals)))
    out.extend(["","## Effect of adding a donor","",
                "Rows are recipients and columns are new donors. A positive entry means lower "
                "200-byte query loss in bits per byte after adding the donor. Average uniformly over "
                "sets of a given size that lack this donor, then equally across starting sizes one "
                "through seven. Each cell covers 127 additions. The destination cannot donate to "
                "itself. There is no empty-set model.","",
                row("Recipient",*HOMES),"| --- |"+" ---: |"*9])
    for w,name in enumerate(HOMES):
        out.append(row(name,*["—" if i==w else f"{x:+.6f}" for i,x in enumerate(result["additions"][w])]))
    out.extend(["","Mean effects by starting size average over the other eight recipients. The "
                "rightmost interval uses those eight recipient means across starting sizes.","",
                row("Donor",*range(1,8),"Mean","Recipient 95%"),"| --- |"+" ---: |"*8+" --- |"])
    for i,name in enumerate(HOMES):
        valid = np.arange(9)!=i
        v = result["additions"][valid,i]
        out.append(row(name,*figures(result["by_size"][valid,i].mean(axis=0)),f"{v.mean():+.6f}",interval(v)))
    out.extend(["","## Work and evidence","",
                "The exhaustive search covers 2,295 fits, 4,590 support and query trajectories, "
                "7,344,000 combined predictions and 117,504,000 width predictions. The donor table "
                "uses 9,144 paired additions drawn from those same prices. Baseline and Local prices "
                "come from the [earlier screen](RESULTS.md). Each subset is priced once per home "
                "and fragment, with no additional native steps or new observations.","",
                f"The receipt records {doc['cpu_s']:.3f} CPU seconds and {doc['elapsed_s']:.3f} elapsed "
                "seconds. The [archive](sources.npz) contains each fitted policy digest, both full "
                "forecast digests and all 25, 100 and 200-byte support and query prices. Its first "
                "two axes are recipient and integer mask minus one.","",
                "[Receipt](sources.json) · [Calculation](../sources.py) · [Report](../source_report.py)",""])
    return "\n".join(out)
