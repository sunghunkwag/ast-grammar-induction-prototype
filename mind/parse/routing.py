"""Can repeatable decisions approach the per-tick oracle? External judge only."""
import argparse
from collections import Counter,defaultdict
import json
from fractions import Fraction
from pathlib import Path
import signal
import time

import numpy as np

from compare import cpu,digest,lock
from hiring.controls import check
from hiring.run import interrupt
from judge import extended,home,parse
from parse import capacity,direct,route_check,screen,verify
from parse.report import row
from renewal.report import write


OUT = screen.DEST/"routing.json"
FILES = ("parse/SCREEN.md","parse/ROUTING.md","parse/routing.py","parse/route_check.py",
         "parse/direct.py","parse/screen.py","parse/verify.py","parse/score.py",
         "parse/capacity.py","parse/report.py","parse/results/summary.json","parse/results/paths.npz",
         "judge/parse.py","judge/extended.py","judge/referee.py","judge/cycle.py","compare.py",
         "influence/screen.py","renewal/report.py","tests/test_parse_routing.py")
S = capacity.SCALE
UNITS = [0,*capacity.prices(np.arange(1,65536)).tolist()]
NAMES = (*[f"Hard {k}" for k in range(7)],"Backoff","Free tick","Soft 6","Shared hard","Shared soft")


def best(key,ones,n):
    """Best terminal and best in-range wire price at an exact key."""
    def cost(q):
        return ones*UNITS[q]+(n-ones)*UNITS[65536-q]
    choices = [v*1024 for v in key]
    lower,upper = min(choices),max(choices)
    p = min(upper,max(lower,65536*ones//n))
    return min(map(cost,choices)),min(cost(p),cost(min(p+1,upper)))


def one(y,q,train):
    bank = [set(map(tuple,(train>>shift).tolist())) for shift in range(6,-1,-1)]
    choices = [list(map(tuple,(q>>shift).tolist())) for shift in range(6,-1,-1)]
    depth = [max(i for i,v in enumerate(keys) if v in bank[i]) for keys in zip(*choices)]
    history = [(d,choices[d][i]) for i,d in enumerate(depth)]
    occupied,single,prices = [],[],[]
    costs = capacity.prices(np.where(y[:,None],q,64-q)*1024).tolist()
    for keys in [*choices,history]:
        counts = Counter(keys)
        occupied.append(len(counts))
        single.append(sum(n==1 for n in counts.values()))
        totals = defaultdict(lambda:[0]*4)
        for key,fees in zip(keys,costs,strict=True):
            col = totals[key]
            for i,x in enumerate(fees):
                col[i] += x
        prices.append(sum(map(min,totals.values())))
    prices.append(sum(map(min,costs)))
    ones = Counter(v for v,b in zip(choices[-1],y,strict=True) if b)
    prices.append(sum(best(v,ones[v],n)[1] for v,n in Counter(choices[-1]).items()))
    return dict(prices=np.array(prices,np.int64),occupied=np.array(occupied),single=np.array(single),
                coverage=np.bincount(depth,minlength=7),distinct=np.array(
                    [len(bank[-1]),len(bank[-1].intersection(choices[-1]))]))


def joint(ys,qs):
    """Accumulate sufficient statistics only for the homes that saw each key."""
    h = len(ys)
    data = defaultdict(dict)
    for i,(y,q) in enumerate(zip(ys.tolist(),qs.tolist(),strict=True)):
        for b,key in zip(y,q,strict=True):
            stats = data[tuple(key)].setdefault(1<<i,[0,0])
            stats[0] += b
            stats[1] += 1
    # All keys with the same home mask have identical repetition patterns.
    by_mask = defaultdict(lambda:defaultdict(lambda:[0,0]))
    for key,counts in data.items():
        subtotal = by_mask[sum(counts)]
        states = {0:(0,0)}
        for bit,(o,n) in counts.items():
            for mask,(x,y) in list(states.items()):
                k = bit|mask
                states[k] = (o+x,n+y)
                a,b = best(key,o+x,n+y)
                subtotal[k][0] += a
                subtotal[k][1] += b
    result = [[0,0] for _ in range(1<<h)]
    for mask,prices in by_mask.items():
        for k,totals in enumerate(result):
            a,b = prices[k&mask]
            totals[0] += a
            totals[1] += b
    return np.array(result,object)


def compute(i,y,q,train):
    raw = one(y,q,train)
    other = route_check.one(y,q,train)
    verify.same(sorted(raw),sorted(other),"Private oracle fields")
    for name,values in raw.items():
        verify.same(values,other[name],name+f" on home {i}")
    return raw


def subsets(ys,qs):
    a = joint(ys,qs)
    verify.same(a,route_check.joint(ys,qs),"Joint optimum")
    # Save only sums. Nine 1,600-tick prices can exceed signed 64 bits.
    return dict(shared=np.array([[(int(v)>>32,int(v)&0xffffffff) for v in r] for r in a],np.int64))


def integer(x):
    v = Fraction(float(x))*S
    check(v.denominator==1,"Inexact prior wire sum")
    return v.numerator


def analyze(data,a):
    expected = dict(prices=(9,10),occupied=(9,8),single=(9,8),coverage=(9,7),
                    distinct=(9,2),shared=(512,2,2))
    check(data.keys()==expected.keys() and all(data[k].dtype==np.int64 and
          data[k].shape==shape and (data[k]>=0).all() for k,shape in expected.items()),"Cell layout")
    p,o,s,c,d = (data[k] for k in ("prices","occupied","single","coverage","distinct"))
    check((o[:,0]==1).all() and (np.diff(o[:,:7])>=0).all() and (o[:,7]<=o[:,6]).all() and
          (s<=o).all() and (2*o-s<=1600).all() and (c.sum(axis=1)==1600).all() and
          (d[:,1]<=np.minimum(o[:,6],c[:,6])).all() and (d[:,1]<=d[:,0]).all() and
          (d[:,0]<=65536).all(),"Key counts")
    check((p>0).all() and (p<=9600*S).all() and (np.diff(p[:,:7])<=0).all() and
          (p[:,6]<=p[:,7]).all() and (p[:,7]<=p[:,0]).all() and (p[:,8]<=p[:,9]).all()
          and (p[:,9]<=p[:,6]).all(),"Local bounds")
    check(data["shared"].max()<=0xffffffff,"Invalid price limb")
    shared = [[(x<<32)+y for x,y in pair] for pair in data["shared"].tolist()]
    for mask,(hard,soft) in enumerate(shared):
        homes = [i for i in range(9) if mask>>i&1]
        check(hard>=soft>=0 and hard<=9600*S*len(homes),"Joint prices")
        for kind,fee in zip((6,9),(hard,soft),strict=True):
            base = sum(int(p[w,kind]) for w in homes)
            check(fee>=base and (len(homes)>1 or base==fee),"Pooling changed a singleton")
    costs = a["costs"][:,:,1,:351,2]
    base = [[integer(v) for v in seed] for seed in costs.min(axis=2)]
    fees = [[integer(v)+integer(capacity.CHARGE) for v in seed] for seed in costs[:,:,0]]
    # Units are 2^-49 / 10^6 bits. One allowance per served query, never per key.
    adjustment = lambda v:1_000_000*v+S
    gains = [[sum(max(0,adjustment(b[w]-int(p[w,j]))) for b in base) for j in range(10)]
             for w in range(9)]
    best_by_seed = []
    for b in base:
        total = [0]*512
        for m in range(1,512):
            bit = m&-m
            total[m] = total[m^bit]+adjustment(b[bit.bit_length()-1])
        best_by_seed.append([[v-1_000_000*z for v,z in zip(total,col,strict=True)]
                             for col in zip(*shared)])
    rates = []
    for omit in (-1,*range(9)):
        rows = [i for i in range(9) if omit!=i]
        allowed = [m for m in range(512) if omit==-1 or not m>>omit&1]
        paid = 1_000_000*sum(f[w] for f in fees for w in rows)
        saved = [sum(gains[w][j] for w in rows) for j in range(10)]
        saved += [sum(max(v[k][m] for m in allowed) for v in best_by_seed) for k in range(2)]
        check(saved[10]<=saved[6] and saved[11]<=saved[9] and saved[10]<=saved[11],
              "Invalid pooled limit")
        if omit==-1:
            below = [g*50<paid for g in saved]
        rates.append([float(Fraction(100*g,paid)) for g in saved])
    return dict(rates=rates,below=below,
                mean_loss=[float(Fraction(sum(map(int,x)),S*9*200)) for x in p.T])


def pins():
    return {p:digest(Path(p)) for p in FILES}


def run():
    with lock():
        signal.signal(signal.SIGTERM,interrupt)
        check(not OUT.exists(),"Completed routing diagnostic")
        start,used = time.monotonic(),cpu()
        files = pins()
        _,a = verify.audit()
        source,_ = extended.verify_inputs(screen.OFFSETS)
        def terminals(bits):
            q = parse.terminals(bits)
            verify.same(q,direct.terminals(bits),"Private terminal codes")
            return q
        def bits(buf):
            return np.unpackbits(np.frombuffer(buf,dtype=np.uint8),bitorder="big")
        train = [np.concatenate([terminals(bits(buf[j:j+128])) for j in range(0,1024,128)])
                 for buf in source]
        ys = np.stack([bits(buf[18225:18425]) for buf in source])
        qs = np.stack([terminals(y) for y in ys])
        keys = [home.version(files),screen.sha(ys,"u1"),screen.sha(qs,"<i8")]
        rows = []
        for w,(q,y) in enumerate(zip(qs,ys,strict=True)):
            verify.same(screen.tags(q*1024),a["hashes"][0,w,1,353:357],"Query codes")
            donor = np.concatenate(train[:w]+train[w+1:])
            key = [*keys,w,screen.sha(donor,"<i8")]
            rows.append(screen.checkpoint(screen.ROOT/f"routing-{w}.npz",key,
                                          lambda:compute(w,y,q,donor)))
        data = home.stack(rows)
        data.update(screen.checkpoint(screen.ROOT/"joint.npz",keys,lambda:subsets(ys,qs)))
        answer = analyze(data,a)
        d = dict(files=files,cells={k:v.tolist() for k,v in data.items()},analysis=answer,
                 elapsed_s=time.monotonic()-start,cpu_s=cpu()-used)
        check(files==pins(),"Changed inputs")
        tmp = OUT.with_suffix(".tmp")
        tmp.write_text(json.dumps(d,separators=(",",":"),allow_nan=False)+"\n")
        tmp.replace(OUT)
        return d


def audit():
    d = json.loads(OUT.read_text())
    _,a = verify.audit()
    check(d["files"]==pins() and d["analysis"]==analyze({k:np.array(x) for k,x in d["cells"].items()},a)
          and all(0<d[k]<np.inf for k in ("cpu_s","elapsed_s")),"Routing receipt")
    return d


def render(d):
    a = d["analysis"]
    r = np.asarray(a["rates"])
    cells = d["cells"]
    keys,single,depth,distinct = (np.array(cells[k]) for k in ("occupied","single","coverage","distinct"))
    out = ["# Can the judge make the same decision twice?","",
           "This [post hoc study](../ROUTING.md) asks how much of the [per-bit opportunity](DIAGNOSTIC.md) "
           "survives repeated observations. A key is the vector of four terminal probabilities available "
           "just before a bit is revealed. The terminal counts already adapt to the private prefix. "
           "A hard table selects an expert. A soft table issues any wire probability between the "
           "minimum and maximum forecast. The judge sees the answers to fit every table. No table "
           "enters a learner. The original [decision](RESULTS.md) stands.","",
           f"Free per-bit choice allowed **{r[0,8]:.6f}%** charged savings. An exact key with one "
           f"shared decision across homes allowed **{r[0,10]:.6f}%** for a hard table and "
           f"**{r[0,11]:.6f}%** for a soft table. These are sample-specific upper bounds. "
           "A rule with additional state, a different observation or a different output range "
           "can fall outside the corresponding class.","",
           "## Optimistic savings with free fallback","",
           "Hard k retains the k highest of six bits of each forecast numerator. Hard 0 picks one "
           "terminal per home. Backoff uses the longest simultaneous prefix encountered in donor "
           "history. Free tick ignores all consistency. Soft 6 retains all six bits. "
           "The first ten prices fit each home separately. For shared tables the judge selects any "
           "subset to serve and falls back elsewhere, so the mean price column is left blank. "
           "All rows can fall back to the best of 351 earlier paths per visit. The paid denominator "
           "remains fixed. Omissions remove one destination from scoring and permit fresh optimization.","",
           row("Rule","Bits/byte","Charged","Omit one range","Below 2%"),row("---","---:","---:","---:","---")]
    for j,name in enumerate(NAMES):
        values = r[1:,j]
        out.append(row(name,f"{a['mean_loss'][j]:.7f}" if j<10 else "—",f"{r[0,j]:.7f}%",
                       f"{values.min():.7f}% to {values.max():.7f}%","yes" if a["below"][j] else "no"))
    out += ["","## How much experience crosses domains?","",
            f"Of 14,400 query ticks, **{depth[:,6].sum():,}** had an exact key in donor history. "
            f"Within individual queries **{single[:,6].sum():,}** ticks had a key seen only once. "
            "An oracle can memorize the outcome of a singleton when choosing the expert. Nothing "
            "here measures the predictability of that outcome before disclosure.","",
            row("Home","Donor keys","Query keys","Shared keys","Shared ticks","Singleton ticks","Backoff keys"),
            row("---",*(["---:"]*6))]
    for w,name in enumerate(capacity.HOMES):
        out.append(row(name,distinct[w,0],keys[w,6],distinct[w,1],depth[w,6],single[w,6],keys[w,7]))
    out += ["","The following counts sum across homes. The last column assigns each tick to its "
            "longest previously encountered prefix. An exact match contributes only at depth six.","",
            row("Bits","Keys","Single ticks","Longest match"),row("---","---:","---:","---:")]
    for j in range(7):
        out.append(row(j,keys[:,j].sum(),single[:,j].sum(),depth[:,j].sum()))
    out += ["","## Computation","",
            "Each calculation used 73,728 historical and 14,400 query ticks. The four query "
            "forecasts matched all 36 archived digests. Two implementations agreed on 90 local "
            "prices and 1,024 joint prices. One uses per-key sufficient statistics and brackets "
            "the clipped empirical frequency. The other independently sorts, groups and minimizes "
            "the discrete convex cost. Summed wire prices are exact multiples of 2⁻⁴⁹ bits. The "
            "judge deducts one millionth of a bit per served visit for numerical slack. The earlier "
            "free-tick bound additionally rounded whole-query costs down and allowed wire inflation. "
            "Here all four terminal codes are already exact on the wire.","",
            "The judge considers 512 subsets per seed including full fallback and repeats the "
            "comparison on each omission. These choices are made independently per seed. "
            "The [receipt](routing.json) permits public reconstruction of the charged bounds. "
            f"Private measurement took {d['cpu_s']:.3f} CPU seconds over {d['elapsed_s']:.3f} "
            "elapsed seconds. Observations, lookup keys and decisions stay private.",""]
    return "\n".join(out)


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run",action="store_true")
    d = run() if parser.parse_args().run else audit()
    write(screen.DEST/"ROUTING.md",render(d))
    print("Upper limits",dict(zip(NAMES,d["analysis"]["rates"][0],strict=True)))
