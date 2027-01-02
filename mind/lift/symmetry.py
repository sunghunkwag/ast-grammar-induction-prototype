"""External count of indistinguishable private sequences under five assumptions."""
import argparse
from collections import Counter,defaultdict
import json
from math import factorial,log2,perm,prod
from pathlib import Path
import signal
import time

import numpy as np

from compare import cpu,digest,lock
from hiring.controls import check
from hiring.run import interrupt
from judge import extended,home,lift
from lift import capacity,diagnostic,direct,orbit_check,screen,verify
from lift.report import row
from renewal.report import write


OUT = screen.DEST/"symmetry.json"
FILES = ("lift/SCREEN.md","lift/SYMMETRY.md","lift/symmetry.py","lift/orbit_check.py",
         "lift/direct.py","lift/screen.py","lift/verify.py","lift/diagnostic.py","lift/report.py",
         "lift/results/summary.json","lift/results/paths.npz","lift/results/diagnostic.json",
         "judge/lift.py","judge/extended.py","compare.py","influence/screen.py","renewal/report.py",
         "tests/test_lift_symmetry.py")
NAMES = ("Raw labels","Order","Raw + order","Tree labels","Tree + order")


def repeated(values):
    return prod(factorial(count) for count in Counter(values).values())


def tree(rows,k,depth):
    """Return canonical unordered shape and numbers of distinct label assignments.

    With observed order, each child has its own disjoint positions. In a count
    table, children with equal shapes are interchangeable as whole subtrees.
    """
    if depth==len(rows[0]):
        return len(rows),1,1
    partition = defaultdict(list)
    for x in rows:
        partition[x[depth]].append(x)
    children = [tree(group,k,depth+1) for group in partition.values()]
    shape = tuple(sorted(item[0] for item in children))
    labels = perm(k,len(shape))
    ordered = labels*prod(item[1] for item in children)
    tables,rem = divmod(labels*prod(item[2] for item in children),repeated(shape))
    check(not rem,"Nonintegral orbit")
    return shape,ordered,tables


def sizes(z,k):
    z = np.asarray(z)
    check(z.ndim==2 and z.dtype.kind in "iu" and 1<=len(z)<=200 and 1<=z.shape[1]<=4
          and 2<=k<=16 and z.min()>=0 and z.max()<k,"Invalid coordinate table")
    rows = list(map(tuple,z.tolist()))
    counts = Counter(rows)
    relabel = perm(k**z.shape[1],len(counts))
    order = factorial(len(rows))//prod(map(factorial,counts.values()))
    both = relabel*order//repeated(counts.values())
    _,labels,tables = tree(rows,k,0)
    joint = tables*order
    check(0<labels<=relabel<=both and max(labels,order)<=joint<=both<=k**z.size,
          "Inconsistent orbit sizes")
    return relabel,order,both,labels,joint


def measure(y):
    counts,prices,floors,ties = [],[],[],[]
    for w in (2,3,4):
        z = lift.coordinates(y,w)
        other = direct.coordinates(y,w)
        verify.same(z,other,"Orbit coordinates")
        raw = y[:len(z)*4*w].reshape(len(z),4*w)
        freq = sorted(Counter(map(tuple,raw.tolist())).values())
        counts.append([len(freq),freq.count(1)])
        results = []
        for first,second in zip(z.transpose(1,0,2),other.transpose(1,0,2),strict=True):
            check(sorted(Counter(map(tuple,first.tolist())).values())==freq,"Label collision")
            v = sizes(first,1<<w)
            check(v==orbit_check.counts(second,1<<w),"Independent orbit count")
            results.append(v)
        columns = list(zip(*results,strict=True))
        best = list(map(min,columns))
        prices.append([log2(x) for x in best])
        floors.append([x.bit_length()-1 for x in best])
        ties.append([col.count(x) for col,x in zip(columns,best,strict=True)])
    return dict(counts=np.array(counts,np.int64),prices=np.array(prices),
                floors=np.array(floors,np.int64),ties=np.array(ties,np.int64))


def analyze(cells,a):
    expected = dict(counts=(9,3,2),prices=(9,3,5),floors=(9,3,5),ties=(9,3,5))
    check(cells.keys()==expected.keys() and all(cells[k].shape==s and
          cells[k].dtype==(np.float64 if k=="prices" else np.int64)
          for k,s in expected.items()),"Layout")
    f,p,t,c = (cells[k] for k in ("floors","prices","ties","counts"))
    check((f>=0).all() and (p>=f-1e-10).all() and (p<=f+1+1e-10).all()
          and (p<=1600).all() and (t[:,:,:3]==36).all() and (t>=1).all() and (t<=36).all()
          and (p[:,:,3]<=p[:,:,0]).all() and (p[:,:,0]<=p[:,:,2]).all()
          and (p[:,:,[1,3]].max(axis=2)<=p[:,:,4]).all() and (p[:,:,4]<=p[:,:,2]).all(),
          "Invalid symmetry bounds")
    for i,j in np.ndindex(9,3):
        u,s = c[i,j].tolist()
        n = 1600//(4*(j+2))
        check(0<=s<=u<=n and 2*u-s<=n and (u>s or u==n),"Singleton counts")
        check(f[i,j,0]==perm(1<<(4*(j+2)),u).bit_length()-1,"Raw label bound")
    return dict(rates=diagnostic.savings(f.min(axis=1),a),totals=c.sum(axis=0).tolist())


def pins():
    return {p:digest(Path(p)) for p in FILES}


def run():
    with lock():
        signal.signal(signal.SIGTERM,interrupt)
        check(not OUT.exists(),"Symmetry study already complete")
        start,used = time.monotonic(),cpu()
        files = pins()
        _,a = verify.audit()
        source,_ = extended.verify_inputs(screen.OFFSETS)
        rows = []
        for w,buf in enumerate(source):
            y = np.unpackbits(np.frombuffer(buf[18225:18425],dtype=np.uint8),bitorder="big")
            key = [home.version(files),w,screen.sha(y,"u1")]
            rows.append(screen.checkpoint(screen.ROOT/f"symmetry-{w}.npz",key,lambda:measure(y)))
        cells = home.stack(rows)
        result = analyze(cells,a)
        check(files==pins(),"Inputs changed")
        d = dict(files=files,cells={k:v.tolist() for k,v in cells.items()},analysis=result,
                 elapsed_s=time.monotonic()-start,cpu_s=cpu()-used)
        tmp = OUT.with_suffix(".tmp")
        tmp.write_text(json.dumps(d,separators=(",",":"),allow_nan=False)+"\n")
        tmp.replace(OUT)
        return d


def audit():
    d = json.loads(OUT.read_text())
    _,a = verify.audit()
    check(d["files"]==pins() and d["analysis"]==analyze({k:np.array(x) for k,x in d["cells"].items()},a)
          and all(0<d[k]<np.inf for k in ("cpu_s","elapsed_s")),"Symmetry receipt")
    return d


def render(d):
    a,c = d["analysis"],d["cells"]
    out = ["# What if a predictor cannot know the names of new blocks?","",
           "The [empirical joint estimate](DIAGNOSTIC.md) granted advance knowledge of which "
           "blocks appeared. This [post hoc analysis](../SYMMETRY.md) gives the judge the true "
           "equivalence class of each query. A model treating every sequence in that class "
           "equally has probability at most one divided by the class size. Its price is at "
           "least the base-two logarithm of that size. Every limit here applies to ideal "
           "probabilities under the specified symmetry.","",
           "* **Raw labels** allows arbitrary time dependence but treats raw block names as "
           "interchangeable. The same bound follows if first appearances are uniform among "
           "unseen blocks and repeats are given for free.",
           "* **Order** treats permutations of the observed blocks equally. It can know their exact counts.",
           "* **Raw + order** imposes both symmetries.",
           "* **Tree labels** permits separate relabeling of each next coordinate within each "
           "transformed prefix. It requires less symmetry than treating every raw block as interchangeable.",
           "* **Tree + order** also treats all block orders equally. Children with identical "
           "unordered count shapes can exchange places without creating a new count table.","",
           "## Charged upper limits","",
           "The judge takes the cheapest width and representation for each class, ignores partial "
           "tails, floors the price once per query, subtracts another millionth of a bit and gets "
           "free fallback to the 364 earlier paths. The numbers give percentages of the unchanged "
           "charge. No unseen data or fit enters the learner.","",
           row("Omitted",*NAMES),row("---",*(["---:"]*5))]
    for name,r in zip(("None",*capacity.HOMES),a["rates"],strict=True):
        out.append(row(name,*[f"{v:.7f}%" for v in r]))
    out += ["","## How many blocks appeared only once?","",
            "Counts sum separately across nine queries. A singleton is a block seen exactly once "
            "within its query. A different reversible map cannot change that count.","",
            row("Raw bits","Blocks","Distinct","Singletons","Singleton share"),
            row("---:","---:","---:","---:","---:")]
    for width,(u,s) in zip((8,12,16),a["totals"],strict=True):
        n = 9*(1600//width)
        out.append(row(width,n,u,s,f"{s/n:.3%}"))
    out += ["","## Best price in bits before flooring","",
            row("Home","Raw bits","Distinct","Singletons",*NAMES,"Ties, tree","Ties, tree + order"),
            row("---",*(["---:"]*10))]
    for w,name in enumerate(capacity.HOMES):
        for j,width in enumerate((8,12,16)):
            out.append(row(name,width,*c["counts"][w][j],*[f"{v:.5f}" for v in c["prices"][w][j]],
                           *c["ties"][w][j][3:]))
    out += ["","The first three costs are invariant across all 36 programs per width. For "
            "the two tree costs the judge compares every program. The ties count equal exact "
            "integer sizes. Models that use numeric distances or additional temporal information "
            "can lie outside these classes. A large ceiling can reflect the judge’s information "
            "and gives no causal result.","",
            "## Verification","",
            "Recursive counting and a second implementation agreed on five integer sizes for "
            "each of 972 representations. Synthetic tests enumerate all actions on small trees. "
            f"The analysis took {d['cpu_s']:.3f} CPU seconds over {d['elapsed_s']:.3f} elapsed seconds. "
            "The [receipt](symmetry.json) contains counts and prices. Computing the class sizes "
            "again requires the original observations. Public replay checks prices, ties, "
            "the raw label formula and charged comparisons.",""]
    return "\n".join(out)


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run",action="store_true")
    d = run() if parser.parse_args().run else audit()
    write(screen.DEST/"SYMMETRY.md",render(d))
    print("Symmetry bounds",d["analysis"]["rates"][0],"Block counts",d["analysis"]["totals"])
