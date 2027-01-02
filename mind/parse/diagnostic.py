"""Judge-only ceilings and depth attribution on already disclosed queries."""
import argparse
from fractions import Fraction
from itertools import product
import json
from math import prod,log2,fsum
from pathlib import Path
import signal
import time

import numpy as np

from compare import cpu,digest,lock
from hiring.controls import check
from hiring.run import interrupt
from judge import extended,home,parse
from parse import capacity,direct,screen,verify
from parse.report import band,row
from renewal.report import write


OUT = screen.DEST/"diagnostic.json"
FILES = ("parse/SCREEN.md","parse/DIAGNOSTIC.md","parse/diagnostic.py",
         "parse/direct.py","parse/screen.py","parse/verify.py","parse/score.py",
         "parse/capacity.py","parse/report.py","parse/results/summary.json","parse/results/paths.npz",
         "judge/parse.py","judge/extended.py","judge/cycle.py","compare.py","influence/screen.py",
         "renewal/report.py","tests/test_parse_diagnostic.py")
ORACLES = ("Root","One split","Atom","Bit")
SIZES = ("One","Two","Three","Four","One or two","Three or four","All")
FITS = ("Paired","Final")
GROUPS = (slice(None,8),slice(8,9))


def products(realized):
    """All terminal numerators over 64. Return one optimum product per class."""
    bits = np.asarray(realized)
    check(bits.shape==(32,4) and bits.dtype.kind in "iu" and bits.min()>=1 and bits.max()<=63,
          "Invalid terminal evidence")
    atoms = bits.reshape(4,8,4).prod(axis=1,dtype=np.int64).tolist()
    def span(start,end):
        return max(prod(x) for x in zip(*atoms[start:end]))
    single = span(0,4)
    flat = max(span(0,i)*span(i,4) for i in range(1,4))
    return atoms,(single,flat,prod(map(max,atoms)),prod(bits.max(axis=1).tolist()))


def exhaustive(bits):
    """Enumerate 256 assignments and separate by minimum required changes."""
    rates = [[prod(row[k] for row in bits[i:i+8]) for k in range(4)] for i in range(0,32,8)]
    best = [0]*3
    for path in product(range(4),repeat=4):
        switches = sum(a!=b for a,b in zip(path,path[1:]))
        slot = min(2,switches)
        best[slot] = max(best[slot],prod(r[k] for r,k in zip(rates,path,strict=True)))
    return best[0],max(best[:2]),max(best),prod(map(max,bits))


def lower(numerators,ticks):
    """Floor the ideal and wire prices downwards once, including power-of-two ties."""
    check(ticks>0 and len(numerators)==4 and all(0<x<=63**ticks for x in numerators)
          and list(numerators)==sorted(numerators),"Invalid product envelope")
    return np.array([[6*ticks-(v-1).bit_length(),
                      17*ticks-(v*2049**ticks-1).bit_length()] for v in numerators],np.int64)


def partition(rule,atoms):
    """Compute a polynomial in the number of leaves, keeping integer coefficients.

    Each span of n atoms has at most 2n-1 productions. Pad a terminal to that
    common exponent. The two child exponents plus one already sum to 2n-1.
    """
    cache = {}
    for n in range(1,5):
        for i in range(5-n):
            evidence = [prod(x) for x in zip(*atoms[i:i+n])]
            for t,weights in enumerate(rule[n-1]):
                result = [0]*n
                result[0] = sum(x*k for x,k in zip(evidence,weights)) << (16*(n-1))
                for j in range(1,n):
                    for a,b in product(range(2),repeat=2):
                        p = weights[4*j+2*a+b]
                        for u,left in enumerate(cache[i,j,a]):
                            for v,right in enumerate(cache[i+j,n-j,b]):
                                result[u+v+1] += p*left*right
                cache[i,n,t] = result
    return [a+b for a,b in zip(cache[0,4,0],cache[0,4,1],strict=True)]


def groups(parts):
    return [*parts,sum(parts[:2]),sum(parts[2:]),sum(parts)]


def depth(rule,roots,expected):
    prior = groups(partition(rule,[[1]*4]*4))
    check(min(prior)>0 and prior[-1]==1<<57,"Incomplete parse prior")
    masses = [groups(partition(rule,atoms)) for atoms in roots]
    check([x[-1] for x in masses]==list(expected),"Wrong complete root mass")
    posterior = [fsum(x[k]/x[-1] for x in masses)/len(roots) for k in range(4)]
    losses = [fsum(192+log2(p)-log2(x[k]) for x in masses)
              for k,p in enumerate(prior)]
    # The ratio of conditional deep to shallow likelihoods cancels 64**32.
    # Save only aggregate numerators and denominators, in fixed-width private arrays.
    top = prod(x[5] for x in masses)*prior[4]**len(roots)
    bottom = prod(x[4] for x in masses)*prior[5]**len(roots)
    check(abs(losses[4]-losses[5]-(log2(top)-log2(bottom)))<1e-8,"Group contrast")
    return prior[:4],posterior,losses,(top,bottom)


def measure(y,laws,tags,likelihood):
    z = parse.terminals(y)
    z2 = direct.terminals(y)
    verify.same(z,z2,"Terminal forecasts")
    bits = np.where(y[:,None],z,64-z).reshape(-1,32,4)
    alt = np.where(y[:,None],z2,64-z2).reshape(-1,32,4)
    roots,bounds = zip(*(products(b) for b in bits))
    check(tuple(exhaustive(b) for b in alt.tolist())==bounds,"Assignment enumeration")
    floors = lower([prod(x) for x in zip(*bounds)],len(y))
    q,nums = direct.members(y,laws[:135],details=True)
    verify.same(screen.tags(q),tags[:135],"Foreign policies")
    verify.same(screen.likelihood_tags(nums),likelihood[:135],"Ideal likelihoods")
    actual = np.where(y[:,None],q,65536-q).reshape(-1,32,135)
    for observed,masses,ceiling in zip(actual,nums,bounds,strict=True):
        for issued,mass in zip(observed.T.tolist(),masses,strict=True):
            check(mass<=ceiling[2]<<57 and
                  prod(issued)*2048**32<=(int(mass)*2049**32)<<(512-249),"Invalid root bound")
    prior,post,loss,ratios = zip(*(depth(laws[k].tolist(),roots,nums[:,k]) for k in screen.RECIPIENT))
    return dict(floor=floors,prior=np.array(prior),posterior=np.array(post),loss=np.array(loss),
                ratio=np.array([[list(v.to_bytes(2000,"big")) for v in pair] for pair in ratios],np.uint8))


def exact_tests(ratios):
    """No logarithm or floating-point threshold in the depth decision."""
    out = []
    for group in GROUPS:
        totals = [[prod(int.from_bytes(x.tobytes(),"big") for x in side)
                   for side in pair.transpose(1,0,2)] for pair in ratios[:,group]]
        check(min(map(min,totals))>0,"Nonpositive ratio")
        both = list(map(prod,zip(*totals)))
        out.append([both[0]*b>both[1]*a for a,b in [[1,1],*totals]])
    return out


def charges(floors,q):
    check(floors.shape==(9,4,2) and floors.dtype==np.int64 and
          (floors>=0).all() and (floors<=9600).all() and (np.diff(floors,axis=1)<=0).all()
          and np.isin(floors[:,:,0]-floors[:,:,1],(1,2)).all(),"Invalid floors")
    paid = [sum(map(Fraction,x))+16*capacity.CHARGE for x in q[:,:,0].T]
    saved = [[[sum(max(Fraction(),Fraction(v)-int(p)+capacity.ALLOWANCE) for v in col)
               for p in pair] for pair in home_floors]
             for col,home_floors in zip(q.min(axis=2).T,floors,strict=True)]
    rates = []
    for drop in (None,*range(9)):
        keep = [w for w in range(9) if w!=drop]
        cost = sum(paid[w] for w in keep)
        rates.append([[float(100*sum(saved[w][j][i] for w in keep)/cost)
                       for i in range(2)] for j in range(4)])
    return rates


def analyze(data,a):
    check(sorted(data)==["floor","loss","posterior","prior"],"Wrong diagnostic fields")
    p,h,x = data["prior"],data["posterior"],data["loss"]
    check(p.shape==h.shape==(9,9,4) and x.shape==(9,9,7) and p.dtype==np.int64 and
          (p>0).all() and (p.sum(axis=-1)==1<<57).all() and (h>0).all() and
          (np.abs(h.sum(axis=-1)-1)<1e-12).all() and (x>0).all() and (x<=9600).all(),"Depth cells")
    for w in range(9):
        rules = verify.refit(a["training"],w)[0][screen.RECIPIENT]
        verify.same(p[w],[partition(rule,[[1]*4]*4) for rule in rules.tolist()],"Tree priors")
    check((np.abs(a["trace"][:,screen.RECIPIENT,2]-x[:,:,6])<1.14).all(),"Wire discrepancy")
    check((a["trace"][:,:135,2]>=data["floor"][:,2,1,None]-1e-6).all(),"Atom price floor")
    savings = (x[:,:,4]-x[:,:,5])/200
    means = [savings[:,g].mean(axis=1) for g in GROUPS]
    contrasts = [[float(z.mean()),*[float(np.delete(z,i).mean()) for i in range(9)]] for z in means]
    return dict(ceiling=charges(data["floor"],a["costs"][:,:,1,:351,2]),depth=contrasts,
                tests=[[v>0 for v in row] for row in contrasts],
                passed=all(v>0 for row in contrasts for v in row))


def pins():
    return {p:digest(Path(p)) for p in FILES}


def run():
    with lock():
        signal.signal(signal.SIGTERM,interrupt)
        check(not OUT.exists(),"Completed diagnostic")
        start,used = time.monotonic(),cpu()
        files = pins()
        _,a = verify.audit()
        source,_ = extended.verify_inputs(screen.OFFSETS)
        rows = []
        for w,buf in enumerate(source):
            y = np.unpackbits(np.frombuffer(buf[18225:18425],dtype=np.uint8),bitorder="big")
            laws = screen.fits(a["training"],w)[0]
            key = [home.version(files),w,screen.sha(y,"u1"),screen.sha(laws,"<i8")]
            def build():
                return measure(y,laws,a["tags"][w],a["rules"][w])
            rows.append(screen.checkpoint(screen.ROOT/f"depth-{w}.npz",key,build))
            print("Verified atom bound and depth",w+1,flush=True)
        cells = home.stack(rows)
        tests = exact_tests(cells.pop("ratio"))
        answer = analyze(cells,a)
        check(answer["tests"]==tests,"Unstable depth test")
        d = dict(files=files,cells={k:v.tolist() for k,v in cells.items()},analysis=answer,
                 exact_signs=tests,elapsed_s=time.monotonic()-start,cpu_s=cpu()-used)
        check(files==pins(),"Inputs changed during analysis")
        tmp = OUT.with_suffix(".tmp")
        tmp.write_text(json.dumps(d,separators=(",",":"),allow_nan=False)+"\n")
        tmp.replace(OUT)
        return d


def audit():
    d = json.loads(OUT.read_text())
    _,a = verify.audit()
    check(d["files"]==pins() and d["analysis"]==analyze({k:np.array(x) for k,x in d["cells"].items()},a)
          and d["exact_signs"]==d["analysis"]["tests"] and
          all(0<d[k]<np.inf for k in ("cpu_s","elapsed_s")),"Diagnostic receipt mismatch")
    return d


def render(d):
    a = d["analysis"]
    data = d["cells"]
    rates = np.asarray(a["ceiling"])
    x = np.asarray(data["loss"])/200
    p,h = np.asarray(data["prior"])/(1<<57),np.asarray(data["posterior"])
    out = ["# What limits recursive prediction?","",
           f"Even with free choice after disclosure, the atom ceiling is **{rates[0,2,1]:.8f}%** "
           "of the charged budget on this sample. The deep conditional model "
           +("passed" if a["passed"] else "missed")+" the [depth test](../DIAGNOSTIC.md). "
           "Both diagnostics use the spent queries. Only the original [screen](../SCREEN.md) "
           "can decide eligibility.","","## How often would perfect switches need to occur?","",
           "Give the judge every answer. For each 32-bit root choose one terminal, allow one split "
           "at any 8-bit boundary, permit independent choices for all four atoms, or allow a new "
           "choice every bit. The terminal states evolve on disclosed bits independently of the choices. "
           "Any grammar distribution fixed at root start gives a convex combination of assignment "
           "probabilities. Its likelihood cannot exceed the atom optimum. Changing that distribution "
           "between roots is allowed. Changing terminal information or adapting the assignment law "
           "inside an atom falls outside this argument.","",
           "Each outcome has probability at least 1/64. Nearest rounding on a 65,536-unit wire can "
           "increase likelihood by at most 2,049/2,048 per bit. The judge uses two exact product "
           "calculations, floors each 1,600-bit query price once, deducts another millionth of a bit "
           "and allows free whole-query fallback to the best of the 351 earlier paths. All values "
           "are upper bounds on savings. They include the full original denominator.","",
           row("Omitted","Price",*ORACLES),row("---","---",*(["---:"]*4))]
    for name,home_rates in zip(("None",*capacity.HOMES),rates,strict=True):
        for kind,col in zip(("Ideal","Wire"),home_rates.T,strict=True):
            out.append(row(name,kind,*[f"{v:.8f}%" for v in col]))
    out += ["","### Wire price floors in bits per query before the allowance","",
            row("Home",*ORACLES),row("---",*(["---:"]*4))]
    for name,col in zip(capacity.HOMES,np.asarray(data["floor"])[:,:,1],strict=True):
        out.append(row(name,*col))
    out += ["","## Where the grammar places probability","",
            "One leaf uses a single terminal. Two use one split. Three and four require "
            "recursive splitting. Count leaves even when neighboring leaves emit the same terminal. "
            "The prior is fixed from historical training. The posterior uses a whole disclosed root "
            "and never enters a forecast here. Means give equal weight to homes and fitted panels.","",
            row("Fit","Mass",*SIZES[:4]),row("---","---",*(["---:"]*4))]
    for name,g in zip(FITS,GROUPS,strict=True):
        for tag,values in (("Prior",p),("Posterior",h)):
            out.append(row(name,tag,*[f"{v:.5%}" for v in values[:,g].mean(axis=(0,1))]))
    out += ["","## Is depth useful with the same fitted probabilities?","",
            "Condition the same grammar on an allowed number of leaves before each root. Divide the "
            "exact realized mass by the corresponding prior probability. These ideal lengths in "
            "bits per byte omit wire rounding. Conditioning the entire tree changes the distribution "
            "differently from deleting actions in [Flat or Leaf](RESULTS.md). Positive savings "
            "mean the conditioned prediction costs less than the original mixture. Descriptive "
            "Student 95% intervals use nine paired home means. The eight historical panels occur "
            "twice among the 16 seeds and the homes share training data.","",
            row("Fit","Leaves","Loss","Savings","Home 95%"),row("---","---","---:","---:","---:")]
    for name,g in zip(FITS,GROUPS,strict=True):
        costs = x[:,g].mean(axis=1)
        for size,prices in zip(SIZES,costs.T,strict=True):
            savings = costs[:,-1]-prices
            out.append(row(name,size,f"{prices.mean():.7f}",f"{savings.mean():+.7f}",
                           band(savings,2.306004135204166)))
    out += ["","### Shallow loss minus deep loss in bits per byte","",
            "Positive favors depth. Compare one or two leaves with three or four. Require positive "
            "savings in both fits for every row. Private replay compared integer products before "
            "rounding. Public replay also checks the sign from the aggregate code lengths.","",
            row("Dropped",*FITS),row("---","---:","---:")]
    for name,values in zip(("None",*capacity.HOMES),np.asarray(a["depth"]).T,strict=True):
        out.append(row(name,*[f"{v:+.7f}" for v in values]))
    out += ["","### Individual home differences","",row("Home",*FITS),row("---","---:","---:")]
    diff = x[:,:,4]-x[:,:,5]
    for name,values in zip(capacity.HOMES,diff,strict=True):
        out.append(row(name,*[f"{values[g].mean():+.7f}" for g in GROUPS]))
    out += ["","## Audit","",
            "Across 450 roots the judge exhaustively enumerated 115,200 terminal assignments and "
            "cross-checked the maxima by span products. All 60,750 fitted root likelihoods and "
            "1,944,000 forecasts matched the primary digests. Each root satisfied the atom and wire "
            "bounds. A separate polynomial calculation on 4,050 roots under paired and final fits "
            "matched their complete likelihoods. The 81 prior distributions normalized exactly. "
            f"The diagnostic took {d['cpu_s']:.3f} CPU seconds over {d['elapsed_s']:.3f} elapsed seconds. "
            "The [receipt](diagnostic.json) contains aggregate prices, priors, posterior means and "
            "sign checks. Repeating the products and posterior calculations requires private data.",""]
    return "\n".join(out)


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run",action="store_true")
    d = run() if parser.parse_args().run else audit()
    write(screen.DEST/"DIAGNOSTIC.md",render(d))
    print("Charged bounds",d["analysis"]["ceiling"][0],"Depth",d["analysis"]["passed"])
