"""Private representation tests and public reconstruction of all cost bounds."""
import argparse
from collections import Counter
from fractions import Fraction
import json
from math import fsum,log2,prod
from pathlib import Path
import signal
import time

import numpy as np

from compare import cpu,digest,lock
from hiring.controls import check
from hiring.run import interrupt
from judge import extended,home,lift
from lift import capacity,direct,estimate,screen,verify
from lift.report import band,row
from renewal.report import write


OUT = screen.DEST/"diagnostic.json"
FILES = ("lift/SCREEN.md","lift/ESTIMATION.md","lift/diagnostic.py","lift/estimate.py",
         "lift/direct.py","lift/screen.py","lift/verify.py","lift/score.py","lift/mixture_check.py",
         "lift/capacity.py","lift/report.py","lift/results/summary.json","lift/results/paths.npz",
         "judge/lift.py","judge/extended.py","judge/cycle.py","compare.py","influence/screen.py",
         "renewal/report.py","tests/test_lift_diagnostic.py","tests/test_lift_estimate.py")
MODELS = ("Lift","Identity","Single","Shallow","No update","Detail")
COLUMNS = (371,366,373,375,374,376)
LIMITS = ("Whole","48 ticks","16 ticks")
STATIC = ("Value","Change","Choice","Soft bound","Soft fit","Joint value")


def envelope(y,paths):
    """Exact maxima under independent decisions on fixed aligned intervals."""
    check(paths.shape==(len(y),3,36) and paths.dtype.kind in "iu" and len(y)%16==0
          and np.all((paths>=128)&(paths<=65408)),"Invalid fixed paths")
    assigned = np.where(y[:,None,None],paths,65536-paths).reshape(len(y),108)
    cells = assigned.astype(object).reshape(-1,16,108).prod(axis=1)
    best = []
    length = len(y)
    for ticks in (length,48,16):
        block = ticks//16
        winner = prod(max(cells[i:i+block].prod(axis=0)) for i in range(0,len(cells),block))
        # Reprice directly from individual code sequences without regrouping by 16.
        by_rule = assigned.T.tolist()
        other = prod(max(prod(r[j:j+ticks]) for r in by_rule) for j in range(0,length,ticks))
        check(winner==other and 0<winner<1<<(16*length),"Switch products")
        best.append([16*length-(winner-1).bit_length(),
                     24*length-(winner*257**length-1).bit_length()])
    return np.array(best,np.int64)


def entropy(y):
    """Average marginal entropy in bits per byte, separately per map and width."""
    result = np.empty((3,36),np.float64)
    for j,w in enumerate((2,3,4)):
        n = len(y)//(4*w)
        coord = lift.coordinates(y,w)
        verify.same(coord,direct.coordinates(y,w),"Lifted symbols")
        raw_counts = sorted(Counter(map(tuple,y[:n*4*w].reshape(n,4*w).tolist())).values())
        for i,z in enumerate(coord.transpose(1,0,2)):
            check(sorted(Counter(map(tuple,z.tolist())).values())==raw_counts,"Joint counts")
            counts = [int(v) for col in z.T for v in np.bincount(col) if v]
            total = fsum(v*log2(n/v) for v in counts)
            result[j,i] = total*8/(n*4*w)
    return result


def inspect(y,a,w):
    bank = lift.bank(y)
    verify.same(bank,direct.bank(y),"Fixed rule paths")
    laws,_ = screen.fits(a["training"],w)
    tags = [screen.sha(bank[:,np.arange(3),law],"<u2").encode() for law in laws]
    verify.same(tags,a["rules"][w],"Individual width paths")
    baseline = screen.controls(y,bank)
    verify.same(screen.tags(baseline),a["hashes"][0,w,1,365:370],"Reference forecasts")
    return dict(bound=envelope(y,bank),query=entropy(y),**estimate.measure(y))


def gather(a):
    fitted = []
    for w in range(9):
        maps,other = verify.refit(a["training"],w)
        full = maps[:8]
        fitted.append(np.stack((full,np.zeros_like(full),other[:8,1],other[:8,3],
                                other[:8,2],other[:8,4]),axis=1))
    return np.stack(fitted)


def compare_rates(values):
    """For each control compute paired savings relative to Lift."""
    delta = values[:,:,1:]-values[:,:,:1]
    by_home = delta.mean(axis=1)
    by_panel = delta.mean(axis=0)
    pooled = by_home.mean(axis=0)
    omit = (by_home.sum(axis=0)-by_home)/8
    test = (pooled>0)&(omit>0).all(axis=0)
    return dict(home=by_home.tolist(),panel=by_panel.tolist(),mean=pooled.tolist(),
                omitted=omit.tolist(),passed=test.tolist())


def savings(floors,a):
    """Prices use integer floors, then the common numerical allowance."""
    q = a["costs"][:,:,1,:364,2]
    charges = [16*capacity.CHARGE+sum(map(Fraction,col)) for col in q[:,:,0].T]
    gain = [[sum(max(Fraction(),Fraction(v)-int(x)+capacity.ALLOWANCE) for v in col)
             for x in prices] for col,prices in zip(q.min(axis=2).T,floors,strict=True)]
    result = []
    for drop in (None,*range(9)):
        keep = [i for i in range(9) if i!=drop]
        paid = sum(charges[w] for w in keep)
        result.append([float(100*sum(gain[w][j] for w in keep)/paid)
                       for j in range(floors.shape[1])])
    return result


def analyze(data,a):
    layout = dict(bound=(9,3,2),train=(9,8,3,36),query=(9,3,36),
                  floors=(9,3,6),prices=(9,3,6),gap=(9,3,2))
    check(layout.keys()==data.keys(),"Diagnostic fields")
    for k,shape in layout.items():
        z = data[k]
        check(z.shape==shape and np.isfinite(z).all() and
              z.dtype==(np.int64 if k in ("floors","bound") else np.float64),"Invalid "+k)
    b = data["bound"]
    check((b>=0).all() and (b<=1600*9).all() and (np.diff(b,axis=1)<=0).all()
          and np.isin(b[:,:,0]-b[:,:,1],(8,9,10)).all(),"Forecast ceilings")
    check((a["trace"][:,:,2]>=b[:,0,1,None]-1e-6).all(),"Unexplained forecast savings")
    f,p,gap = data["floors"],data["prices"],data["gap"]
    check((f>=0).all() and (p>=f-1e-8).all() and (p<=f+1+1e-8).all()
          and (p[:,:,:4]>=-1e-8).all() and (p[:,:,2]<=p[:,:,:2].min(axis=-1)+1e-8).all()
          and (p[:,:,5]<=p[:,:,0]+1e-8).all() and (p[:,:,3]<=p[:,:,[2,4]].min(axis=-1)+1e-8).all()
          and (gap>=-1e-8).all() and (gap[:,:,0]<=gap[:,:,1]+1e-8).all()
          and (p[:,:,4]-p[:,:,3]<=gap[:,:,1]+1e-8).all(),"Frequency bounds")
    chosen = gather(a)
    j = np.arange(3)
    training = np.empty((9,8,len(MODELS)))
    query = np.empty_like(training)
    for w,i in np.ndindex(9,8):
        t = np.delete(data["train"][:,i],w,axis=0).mean(axis=0)
        training[w,i] = t[j,chosen[w,i]].mean(axis=-1)
        query[w,i] = data["query"][w,j,chosen[w,i]].mean(axis=-1)
    check(all((z>=0).all() and (z<=8+1e-12).all() for z in (data["train"],data["query"])),
          "Marginal entropy range")
    costs = a["costs"][:8,:,1,:,2].transpose(1,0,2)[:,:,list(COLUMNS)]/200
    summaries = [compare_rates(z) for z in (training,query,costs)]
    passed = all(s["passed"][j] for s in summaries for j in (1,2))
    picked = chosen[:,:,0]
    counts = np.bincount(picked.ravel(),minlength=36).reshape(6,6)
    # Count actual query code changes as well as modifications in program space.
    changes = [int((picked!=z).any(axis=2).sum()) for z in chosen.transpose(2,0,1,3)[1:]]
    edited = [int((a["hashes"][:8,:,1,k]!=a["hashes"][:8,:,1,371]).sum()) for k in COLUMNS[1:]]
    return dict(savings=savings(np.column_stack((b.reshape(9,6),f.min(axis=1))),a),
                comparisons=summaries,passed=passed,stages=counts.tolist(),modified=changes,
                different=edited,means=[z.mean(axis=(0,1)).tolist() for z in (training,query,costs)])


def pins():
    return {p:digest(Path(p)) for p in FILES}


def run():
    with lock():
        signal.signal(signal.SIGTERM,interrupt)
        check(not OUT.exists(),"Diagnostic already complete")
        start,used = time.monotonic(),cpu()
        files = pins()
        _,a = verify.audit()
        data,_ = extended.verify_inputs(screen.OFFSETS)
        rows = []
        for w,buf in enumerate(data):
            def bits(raw):
                return np.unpackbits(np.frombuffer(raw,dtype=np.uint8),bitorder="big")
            y = bits(buf[18225:18425])
            key = [home.version(files),w,screen.sha(y,"u1"),screen.sha(bits(buf[:1024]),"u1")]
            def build():
                historical = np.stack([entropy(bits(buf[i:i+128])) for i in range(0,1024,128)])
                return dict(train=historical,**inspect(y,a,w))
            rows.append(screen.checkpoint(screen.ROOT/f"analysis-{w}.npz",key,build))
            print("Checked representation and bounds",w+1,flush=True)
        cells = home.stack(rows)
        answer = analyze(cells,a)
        d = dict(files=files,cells={k:v.tolist() for k,v in cells.items()},analysis=answer,
                 elapsed_s=time.monotonic()-start,cpu_s=cpu()-used)
        check(files==pins(),"Inputs changed")
        tmp = OUT.with_suffix(".tmp")
        tmp.write_text(json.dumps(d,separators=(",",":"),allow_nan=False)+"\n")
        tmp.replace(OUT)
        return d


def audit():
    d = json.loads(OUT.read_text())
    _,a = verify.audit()
    check(d["files"]==pins() and d["analysis"]==analyze({k:np.array(x) for k,x in d["cells"].items()},a)
          and all(0<d[k]<np.inf for k in ("cpu_s","elapsed_s")),"Diagnostic receipt mismatch")
    return d


def render(doc):
    a = doc["analysis"]
    rates = np.asarray(a["savings"])
    data = doc["cells"]
    prices = np.asarray(data["prices"])
    gaps = np.asarray(data["gap"])
    stages = np.asarray(a["stages"])
    table = ["# Where did the lifting model gain or lose?","",
             "The second stage "+("passed" if a["passed"] else "missed")+
             " the [registered test](../SCREEN.md) for lower marginal entropy and lower "
             "query cost against both shallow alternatives. Even the best prior over the 108 "
             f"fixed prediction paths could save at most **{rates[0,1]:.7f}%** of the charged "
             "cost on this sample. These are exploratory diagnostics on the spent queries. "
             "Only the [primary screen](RESULTS.md) can decide eligibility.","",
             "## Did a second stage reduce dependence?","",
             "Each row uses the same segment allocation. For each complete block the coordinate "
             "map is a bijection, so empirical joint entropy stays fixed. A drop in the sum of "
             "marginal entropies therefore measures lower empirical dependence. The first two "
             "columns average complete-block entropies in bits per byte equally over three widths. "
             "Each training segment is priced separately. The last column prices all real query "
             "bits, including incomplete tails, using the causal mixture of width forecasts.","",
             row("Policy","Training entropy","Query entropy","Query loss","Changed fits","Changed forecasts"),
             row("---",*(["---:"]*5))]
    for i,name in enumerate(MODELS):
        table.append(row(name,*[f"{z[i]:.7f}" for z in a["means"]],
                         a["modified"][i-1] if i else "—",a["different"][i-1] if i else "—"))
    table += ["","Changes compare programs and query forecast digests across the 72 distinct "
              "paired visits. Seeds 9 through 16 reuse the same eight historical panels. "
              "Positive differences below favor Lift. The descriptive Student 95% intervals "
              "use nine home means and eight panel means. Donor histories overlap across folds. "
              "The omission test requires strict savings overall and after dropping each home.","",
              row("Control","Measurement","Savings","Home 95%","Panel 95%","Omit one","Pass"),
              row("---","---",*(["---:"]*4),"---")]
    for i,name in enumerate(MODELS[1:]):
        for label,s in zip(("Training entropy","Query entropy","Query cost"),a["comparisons"],strict=True):
            omit = np.asarray(s["omitted"])[:,i]
            table.append(row(name,label,f"{s['mean'][i]:+.7f}",
                             band(np.asarray(s["home"])[:,i],2.306004135204166),
                             band(np.asarray(s["panel"])[:,i],2.3646242510102993),
                             f"[{omit.min():+.7f}, {omit.max():+.7f}]","yes" if s["passed"][i] else "no"))
    table += ["","### What the paired fits selected","",
              "Rows give first-stage indices and columns give second-stage indices. Index 0 is "
              "the identity. Indices 2, 3 and 5 modify the coarse coordinate. Each of the "
              "72 fits selects one program per width.","",
              row("First / second",*range(6)),row("---",*(["---:"]*6))]
    table += [row(i,*z) for i,z in enumerate(stages)]
    table += ["",f"Of {stages.sum()} choices, {stages[:,1:].sum()} used a nonidentity second stage. "
              f"{stages[[2,3,5]].sum()} used a coarse update at stage one and "
              f"{stages[:,[2,3,5]].sum()} at stage two.","",
              "## Could another prior or schedule work?","",
              "An ideal Bayesian mixture of complete wire paths gives no greater likelihood than "
              "the best path after disclosure. This holds for any prior weights. Shadow histories "
              "continue unchanged. For the other columns the judge can choose a new best path "
              "every 48 or 16 bits. Each outcome code is at least 128. Nearest rounding of the "
              "mixture can multiply likelihood by at most 257/256 per tick. The wire column "
              "includes that slack. The separate numerical Uniform control has a one-unit "
              "tolerance. Its measured price is in the primary report.","",
              "The two calculations compare exact products over all 108 fixed paths. The "
              "following percentages use whole-bit price floors per query, a further millionth "
              "of a bit allowance, free fallback to the best earlier path among 364 and the "
              "original denominator. Each omission removes one destination from scoring.","",
              row("Omitted",*[s+" "+t for s in LIMITS for t in ("ideal","wire")]),
              row("---",*(["---:"]*6))]
    for name,r in zip(("None",*capacity.HOMES),rates,strict=True):
        table.append(row(name,*[f"{v:.7f}%" for v in r[:6]]))
    table += ["","## What if the judge also knew the best frequency tables?","",
              "The [supplementary test](../ESTIMATION.md) gives the judge every answer and "
              "free choice of width and program. It drops incomplete tails for free and uses "
              "ideal probabilities without clipping. Value and Change use the best independent "
              "static histograms of the four coordinates or of their modular increments. "
              "Choice lets each coordinate pick either. Soft bound permits every static additive "
              "blend of these two histograms, with an independent mixing fraction per coordinate. "
              "Soft fit prices the particular grid solution after 32 expectation maximization "
              "steps, with the same optimistic flooring. It need not attain the optimum. Joint "
              "value permits an entire block histogram and bounds value models only. Its many "
              "parameters can memorize individual blocks. None of these ceilings applies to "
              "general adaptive prediction.","",
              row("Omitted",*STATIC),row("---",*(["---:"]*6))]
    for name,r in zip(("None",*capacity.HOMES),rates,strict=True):
        table.append(row(name,*[f"{v:.7f}%" for v in r[6:]]))
    table += ["","### Best ideal price in bits per query before flooring","",
              row("Home","Width",*STATIC,"Soft gap mean","Soft gap max"),
              row("---",*(["---:"]*9))]
    for w,name in enumerate(capacity.HOMES):
        for j in range(3):
            table.append(row(name,j+2,*[f"{v:.6f}" for v in [*prices[w,j],*gaps[w,j]]]))
    table += ["","The gap is the feasible price minus the certified lower price over each of "
              f"the 36 programs at that width. Across all 972 cases the mean was "
              f"{gaps[:,:,0].mean():.6f} bits and the maximum was {gaps[:,:,1].max():.6f} bits. "
              "Any open interval includes both fitting and certificate slack. The lower bound "
              "uses the arithmetic–geometric mean inequality and exact integer products. "
              "The judge recomputed the bin incidence sums and likelihoods from the second "
              "implementation. All empirical joint counts were preserved.","",
              "## Audit","",
              "Two implementations checked the 108 coordinate paths on each of 72 historical "
              "segments and nine queries. They verified 1,555,200 query predictions, 3,888 "
              "coordinate fits with 124,416 optimization updates and 561,168 coordinate observations "
              "for the frequency calculation. Each product solver also considered 108 complete "
              "paths, 34 groups of at most 48 bits and 100 groups of 16 bits per home. "
              f"Private analysis took {doc['cpu_s']:.3f} CPU seconds over {doc['elapsed_s']:.3f} "
              "elapsed seconds. The [receipt](diagnostic.json) retains aggregate entropy, price "
              "floors and contrasts. Public replay checks fitted choices, comparisons and savings. "
              "Recomputing private frequencies and products requires the original observations.",""]
    return "\n".join(table)


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run",action="store_true")
    d = run() if parser.parse_args().run else audit()
    write(screen.DEST/"DIAGNOSTIC.md",render(d))
    print("Savings",d["analysis"]["savings"][0],"Second stage",d["analysis"]["passed"])
