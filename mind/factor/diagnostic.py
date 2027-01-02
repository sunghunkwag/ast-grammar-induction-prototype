"""Class-wide graph bounds and paired effects of allowing undisclosed parents."""
import argparse
from fractions import Fraction as F
import json
from pathlib import Path
import signal
import time

import numpy as np

from compare import cpu,digest,lock
from factor import capacity,certificate,direct,screen,verify
from factor.report import band
from hiring.controls import check
from hiring.run import interrupt
from judge import extended,home,factor as net
from renewal.report import write


OUT = screen.DEST/"diagnostic.json"
FILES = ("factor/SCREEN.md","factor/DIAGNOSTIC.md","factor/diagnostic.py","factor/certificate.py",
         "factor/direct.py","factor/screen.py","factor/verify.py","factor/score.py",
         "factor/capacity.py","factor/report.py","factor/results/summary.json","factor/results/paths.npz",
         "judge/factor.py","judge/extended.py","judge/cycle.py","compare.py","influence/screen.py",
         "renewal/report.py","tests/test_factor_diagnostic.py","tests/test_factor_certificate.py")
UNIT = 4096
K = np.array([0]+[6*UNIT-(j**UNIT-1).bit_length() for j in range(1,64)],np.int64)
WIDTHS = np.arange(2,9)
NAMES = ("Factor","Ordered","Strip")
LIMITS = ("Ideal unrestricted","Ideal Ordered","Ideal per group","Wire unrestricted")


def slope(w,u):
    """Return the lower slope numerator with denominator 256 U. No floating logs."""
    check(2<=w<=8 and 1<=u<=6*w,"Invalid chord")
    n = (1<<(16*w-u))+(65537**w)-(1<<(16*w))
    return 256*16*w-(n**256-1).bit_length()


def minimum(node,w,mode="factor"):
    """Keep only optimum costs, batching all groups when the graph can change."""
    values = np.zeros((1<<w,len(node)),np.int64)
    cost = node.transpose(1,2,0)
    for subsets,rem,i,k in net._layers(w,mode):
        values[subsets] = (cost[i,k]+values[rem]).min(axis=1)
    return values[-1]


def charges(node,w):
    x = node.sum(axis=0,keepdims=True)
    u = (node.max(axis=2).sum(axis=1)+UNIT-1)//UNIT
    check(((u>0)&(u<=6*w)).all(),"Invalid exponent")
    table = np.array([0]+[slope(w,j) for j in range(1,6*w+1)],np.int64)
    adjusted = (node*table[u,None,None]//(256*u[:,None,None])).sum(axis=0,keepdims=True)
    return [minimum(x,w)[0],minimum(x,w,"ordered")[0],minimum(node,w).sum(),
            minimum(adjusted,w)[0]-len(node)]


def bounds(y):
    result = []
    for w in range(2,9):
        n = len(y)//w
        _,z,ids = net._groups(y[:n*w].astype(np.int64),w)
        table = net._tables(z,ids,w)
        masks,_,slots,_ = net._layout(w)
        q = table[np.arange(n)[:,None],np.arange(masks.size),slots[:,ids].T]
        paid = np.where(z[:,:,None],q.reshape(n,*masks.shape),64-q.reshape(n,*masks.shape))
        result.append(charges(K[paid],w))
    return np.array(result,np.int64)


def prices(stats,graphs):
    """Integer prequential prices per panel, treatment and width."""
    out = []
    for w in range(2,9):
        idx = np.arange(w)
        selected = graphs[:,:,w-2,:w]
        slots = net._layout(w)[3][idx,selected]%net._layout(w)[0].shape[1]
        out.append(stats[np.arange(8)[:,None,None],w-2,idx,slots].sum(axis=2))
    return np.stack(out,axis=-1)


def history(a,w):
    t = a["training"]
    train = np.delete(t,w,axis=0).sum(axis=0)
    maps,refs = screen.fits(t,w)
    graphs = np.stack([maps[:8],refs[:8,1],refs[:8,4]],axis=1)
    counts = np.zeros((8,3,2),np.int64)
    for i,j in np.ndindex(8,3):
        for g in graphs[i,j]:
            for k,m in enumerate(g):
                counts[i,j,0] += (int(m)&((1<<k)-1)).bit_count()
                counts[i,j,1] += (int(m)>>(k+1)).bit_count()
    check(not counts[:,1:,1].any() and np.array_equal(counts[:,0,0],counts[:,2,0]),
          "Invalid parent intervention")
    p = prices(train,graphs)
    check((p[:,0:1]<=p[:,1:]).all(),"Primary graph fails to minimize training cost")
    return graphs,p,counts


def measure(y,graphs):
    obs = bounds(y)
    verify.same(obs,certificate.bounds(y),"Independent integer bounds")
    q = net.train(y)
    verify.same(q,direct.train(y),"Query node scores")
    return dict(bounds=obs,prices=prices(np.broadcast_to(q,(8,*q.shape)),graphs))


def floors(b):
    """Lower costs under each relaxation. Last one includes two rounding stages."""
    check(b.shape==(9,7,4) and b.dtype==np.int64 and
          ((b>0)&(b<=1600*6*UNIT)).all() and (b[:,:,1]>=b[:,:,0]).all()
          and (b[:,:,0]>=b[:,:,2]).all() and (b[:,:,0]>=b[:,:,3]).all(),"Invalid price bounds")
    best = b.min(axis=1)
    out = []
    for row in best:
        ideal = [F(int(x),UNIT) for x in row]
        ideal[3] = F(15,16)*ideal[3]-F(1600,32768)-F(1,10**6)
        out.append(ideal)
    return np.array(out,dtype=object)


def ceiling(b,a):
    lower = floors(b)
    check((lower[:,3]<a["trace"][:,:135,2].min(axis=1)).all(),"Bound exceeds a deployed trajectory")
    q = a["costs"][:,:,1,:338,2]
    by_home = [list(map(F,col)) for col in q.min(axis=2).T]
    paid = [sum(map(F,col))+16*capacity.CHARGE for col in q[:,:,0].T]
    gains = [[sum(max(0,v-z) for v in ref) for z in row]
             for row,ref in zip(lower,by_home,strict=True)]
    rates,below = [],[]
    for omit in (-1,*range(9)):
        keep = [i for i in range(9) if i!=omit]
        total = sum(paid[i] for i in keep)
        sums = [sum(gains[i][j] for i in keep) for j in range(4)]
        rates.append([float(100*s/total) for s in sums])
        below.append(bool(50*sums[3]<total))
    return dict(rates=rates,below=below)


def contrast(x):
    """Paired score differences against Ordered and Strip. Positive favors Factor."""
    return x[:,:,1:]-x[:,:,:1]


def measures(data,a):
    q = data["prices"]
    check(q.shape==(9,8,3,7) and q.dtype==np.int64 and
          ((q>0)&(q<=6*1600*(1<<20))).all(),"Query price inventory")
    train = data["train"]
    def scale(raw,n,length):
        return np.array([F(int(x),n*(length//int(w))*int(w)*(1<<20))
                         for x,w in zip(raw,WIDTHS,strict=True)],object).sum()/7
    def averages(arr,n,length):
        return np.apply_along_axis(scale,-1,arr,n,length)
    real = a["costs"][:8,:,1,:,2].transpose(1,0,2)[:,:,[345,347,350]]
    raw = np.vectorize(lambda z:F(float(z))/1600,otypes=[object])(real)
    return np.stack([contrast(averages(train,8,1024)),contrast(averages(q,1,1600)),
                     contrast(raw)],axis=-1)


def analyze(data,a):
    check(set(data)=={"train","edges","bounds","prices"},"Wrong fields")
    for w in range(9):
        _,t,e = history(a,w)
        verify.same(t,data["train"][w],"Historical factor price")
        verify.same(e,data["edges"][w],"Edge counts")
    check(data["train"].shape==(9,8,3,7) and data["edges"].shape==(9,8,3,2),"Incomplete panel")
    metrics = measures(data,a)
    by_home = metrics.sum(axis=1)
    total = by_home.sum(axis=0)
    test = (total>0)&(total-by_home>0).all(axis=0)
    return dict(ceiling=ceiling(data["bounds"],a),passed=test.tolist(),joint=bool(test.all()))


def pins():
    return {p:digest(Path(p)) for p in FILES}


def run():
    with lock():
        signal.signal(signal.SIGTERM,interrupt)
        check(not OUT.exists(),"Completed diagnostic")
        start,used = time.monotonic(),cpu()
        files = pins()
        _,a = verify.audit()
        data,_ = extended.verify_inputs(screen.OFFSETS)
        rows = []
        for w,buf in enumerate(data):
            y = np.unpackbits(np.frombuffer(buf[18225:18425],dtype=np.uint8),bitorder="big")
            graphs,t,e = history(a,w)
            key = [home.version(files),w,screen.sha(y,"u1"),screen.sha(graphs,"<i8")]
            cell = screen.checkpoint(screen.ROOT/f"bound-{w}.npz",key,lambda:measure(y,graphs))
            rows.append(dict(train=t,edges=e,**cell))
            print("Verified graph class",w+1,flush=True)
        result = home.stack(rows)
        d = dict(files=files,cells={k:v.tolist() for k,v in result.items()},analysis=analyze(result,a),
                 elapsed_s=time.monotonic()-start,cpu_s=cpu()-used)
        check(files==pins(),"Inputs changed during analysis")
        tmp = OUT.with_suffix(".tmp")
        tmp.write_text(json.dumps(d,separators=(",",":"),allow_nan=False)+"\n")
        tmp.replace(OUT)
        return d,a


def audit():
    d = json.loads(OUT.read_text())
    _,a = verify.audit()
    check(d["files"]==pins() and d["analysis"]==analyze({k:np.array(x) for k,x in d["cells"].items()},a)
          and all(0<d[k]<np.inf for k in ("cpu_s","elapsed_s")),"Diagnostic receipt mismatch")
    return d,a


def render(doc,a):
    data = {name:np.asarray(v) for name,v in doc["cells"].items()}
    result = doc["analysis"]
    bound = result["ceiling"]
    costs = floors(data["bounds"])
    rates = measures(data,a).astype(float)
    limits = bound["rates"]
    yes = lambda test:"yes" if test else "no"
    out = ["# Could a different graph search close the gap?","",
           f"The conservative upper limit is **{limits[0][3]:.8f}%** of the charge with "
           "all legal fixed graphs, private counts, and free initial weights over widths. "
           +("The whole class falls short of 2% on this sample." if bound["below"][0] else
             "The bound cannot rule out 2% on this sample."),"",
           "The [registered calculation](../DIAGNOSTIC.md) allows the judge to see the answers. "
           "It keeps the same counts and group alignment, and requires each final code to be "
           "within one wire unit of the exact posterior mean based on issued width probabilities. "
           "All 135 trained foreign paths passed the corresponding private checks. This argument "
           "does not extend to changing graphs online, new probability estimates or adaptive routing.","",
           "## Upper limits with free fallback","",
           "All entries are percentages against the original 338 options. Each omission excludes a "
           "destination from scoring. The first three ideal columns ignore wire rounding. "
           "The third even allows a new graph after seeing every complete group, keeping all "
           "private conditional counts. Only the last column bounds deployed fixed-graph codes. "
           "The bound allows zero loss on every incomplete tail.","",
           "| Omit | "+" | ".join(LIMITS)+" | Wire below 2% |","|---|---:|---:|---:|---:|---|"]
    for i,name in enumerate(("None",*capacity.HOMES)):
        out.append("| "+name+" | "+" | ".join(f"{x:.8f}" for x in limits[i])+
                   " | "+yes(bound["below"][i])+" |")
    out.extend(["","## Lower price limits by width","",
                "Each cell is a lower bound in bits on the price of the 200-byte query. The seven "
                "width columns include the conservative group rounding correction. The mixed column "
                "takes the smallest of those prices and accounts for final rounding. The best actual "
                "price among 135 fitted foreign paths is shown for scale.","",
                "| Home | 2 | 3 | 4 | 5 | 6 | 7 | 8 | Mixed | Best fitted |","|---|"+"---:|"*9])
    for i,name in enumerate(capacity.HOMES):
        row = [*list(data["bounds"][i,:,3]/UNIT),float(costs[i,3]),a["trace"][i,:135,2].min()]
        out.append("| "+name+" | "+" | ".join(f"{x:.4f}" for x in row)+" |")
    out.extend(["","## What changes when a parent can arrive later?","",
                "Factor compared with both Ordered and Strip must improve in every measure overall "
                "and when each destination is omitted. The joint test **"+
                ("passed" if result["joint"] else "failed")+"**. "
                "The training comparison uses the data that selected the graph. It measures the "
                "effect on the fitted objective. The query comparison replays the same objective "
                "on a later reset fragment. Both average the seven width rates equally over complete "
                "groups. The last comparison uses actual mixed wire prices on all 1,600 raw bits.","",
                "Positive values are bits saved by Factor per target bit. Student 95% intervals "
                "are descriptive across nine home means and eight historical panel means. The 16 seeds "
                "repeat each panel twice, the homes share donors and the queries are reused.","",
                "| Against | Measure | Saved | Home 95% | Panel 95% | Omit one home | Passed |",
                "|---|---|---:|---:|---:|---:|---|"])
    for j,name in enumerate(NAMES[1:]):
        for k,measure_name in enumerate(("Training","Query","Mixed wire")):
            x = rates[:,:,j,k]
            h,p = x.mean(axis=1),x.mean(axis=0)
            omit = (h.sum()-h)/8
            out.append(f"| {name} | {measure_name} | {x.mean():+.8f} | {band(h,2.306004135204166)} | "
                       f"{band(p,2.3646242515927844)} | [{omit.min():+.8f}, {omit.max():+.8f}] | "
                       f"{yes(result['passed'][j][k])} |")
    out.extend(["","## Where the effect occurs","",
                "Edge counts sum the eight paired Factor graphs per width. A late parent arrives after "
                "its child. Strip removes those edges without refitting the graph. Ordered reoptimizes "
                "over all legal earlier parents. Each block of three columns gives the mean savings "
                "against one control, in the same units as above.","",
                "| Home | Earlier | Later | Ordered training | Query | Mixed | Strip training | Query | Mixed |",
                "|---|---:|---:|---:|---:|---:|---:|---:|---:|"])
    edge = data["edges"][:,:,0].sum(axis=1)
    for i,name in enumerate(capacity.HOMES):
        out.append(f"| {name} | {edge[i,0]} | {edge[i,1]} | "+
                   " | ".join(f"{x:+.7f}" for x in rates[i].mean(axis=0).ravel())+" |")
    group_count = int((1600//WIDTHS).sum())*9
    out.extend(["",f"The {edge.sum():,} edges include {edge[:,1].sum():,} late parents. "
                "These counts include repeated graphs. No answer or query-selected graph entered "
                "the issued forecasts.","","## Reproduction","",
                f"Each of two calculations solved {group_count:,} group problems and 189 whole-query "
                "structure problems across the nine homes. They agreed on all 252 integer prices. "
                f"The private diagnostic used {doc['cpu_s']:.3f} CPU seconds in {doc['elapsed_s']:.3f} "
                "seconds elapsed through the aggregate checks. The [receipt](diagnostic.json) retains "
                "per-width prices, training and query scores and edge counts. Public replay verifies "
                "training scores and contrasts and recomputes every charged limit. Recomputing the "
                "node scores on the queries requires the private observations.",""])
    return "\n".join(out)


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run",action="store_true")
    d,a = run() if parser.parse_args().run else audit()
    write(screen.DEST/"DIAGNOSTIC.md",render(d,a))
    print("Bounds",d["analysis"]["ceiling"]["rates"][0],"Tests",d["analysis"]["passed"])
