"""Can more examples change a winner? A public study of the archived training prices."""
import argparse
import json
from pathlib import Path
import signal
import time

import numpy as np

from compare import cpu,digest,lock
from hiring.controls import check
from hiring.run import interrupt
from lift import capacity,screen,verify
from lift.report import row
from merging.order import schedules
from merging.order_check import enumerate_orders
from renewal.report import write


OUT = screen.DEST/"stability.json"
FILES = ("lift/SCREEN.md","lift/STABILITY.md","lift/stability.py","lift/screen.py",
         "lift/verify.py","lift/report.py","lift/results/summary.json","lift/results/paths.npz",
         "lift/results/order.json","lift/results/diagnostic.json","merging/order.py",
         "merging/order_check.py","renewal/report.py","compare.py","tests/test_lift_stability.py")
DEPTHS = (1,2,3,4,8,36)


def removals(prices):
    """Find the fewest rows whose removal changes the first minimizing action."""
    n,m = prices.shape
    winner = prices.sum(axis=0).argmin()
    losses = prices-prices[:,winner,None]
    # Columns below the winner win on a tie. The winner itself never dislodges itself.
    target = losses.sum(axis=0)+(np.arange(m)>=winner)
    ranked = np.sort(losses,axis=0)[::-1].cumsum(axis=0)
    # Separately solve the fixed-cardinality maximization by including or skipping rows.
    dp = np.zeros((n+1,m),np.int64)
    for i,line in enumerate(losses):
        dp[i+1] = dp[i]+line
        dp[1:i+1] = np.maximum(dp[1:i+1],dp[:i]+line)
    verify.same(dp[1:],ranked,"Optimal deletion margins")
    counts = np.flatnonzero((ranked[:-1]>=target).any(axis=1))
    return int(counts[0]+1) if len(counts) else None


def ranking(a):
    training = a["training"]
    members = np.array([[(m>>j)&1 for j in range(8)] for m in range(256)],np.int64)
    sizes = members.sum(axis=1)
    order = np.zeros((256,9,3,36),np.int64)
    details = []
    for w in range(9):
        donors = np.delete(training,w,axis=0)
        totals = np.tensordot(members,donors.sum(axis=0),axes=1)
        order[:,w] = np.argsort(totals,kind="stable",axis=-1)
        for m in range(1,256):
            selected = donors[:,members[m].astype(bool)].sum(axis=(0,1))
            verify.same(selected,totals[m],"Subset recomputation")
        for p,m in enumerate(screen.SUBSETS[:-1]):
            check(screen.sha(order[m,w,:,0],"<i8").encode()==a["policy"][w,p],"Lift winner")
        for j in range(3):
            winners = order[1:,w,j,0]
            different = winners!=winners[-1]
            min_stable = 1+int(sizes[1:][different].max(initial=0))
            details.append(dict(home=w,width=j+2,winner=int(winners[-1]),unique=len(set(winners)),
                                stable=min_stable,remove=removals(donors[:,:,j].reshape(64,36)),
                                different=np.bincount(sizes[1:][different],minlength=9)[1:].tolist()))
    return order,details


def inventory():
    ids = np.bitwise_or.accumulate(schedules(),axis=1)
    alt = [tuple(sum(1<<j for j in group) for group in seq)
           for seq,_ in enumerate_orders()]
    check(set(map(tuple,ids))==set(alt) and len(ids)==len(alt)==2520,"Order coverage")
    return ids


def transitions(ids,state):
    """Compare joint codes and archived forecasts over cumulative acquisition masks."""
    # A signature includes every retained home. Its value need not be a wire trajectory.
    _,inv = np.unique(state.reshape(256,-1),axis=0,return_inverse=True)
    visits = inv.ravel()[ids]
    changes = visits[:,1:]!=visits[:,:-1]
    diverse = np.diff(np.sort(visits,axis=1),axis=1)!=0
    return dict(distinct=int(diverse.all(axis=1).sum()),all_changed=int(changes.all(axis=1).sum()),
                repetitions=int((~changes).any(axis=1).sum()),
                same_step=(~changes).sum(axis=0).tolist(),
                unique=[len(set(z)) for z in visits.T])


def analyze(a):
    order,details = ranking(a)
    ids = inventory()
    forecasts = np.full((256,9),b"",dtype="S64")
    forecasts[list(screen.SUBSETS[:-1])] = a["tags"][:,:135].T
    check((forecasts[ids]!=b"").all(),"Missing wire digests")
    groups = []
    for omit in (None,*range(9)):
        keep = [i for i in range(9) if i!=omit]
        info = [transitions(ids,order[:,keep,:,:k]) for k in DEPTHS]
        issued = transitions(ids,forecasts[:,keep])
        check(issued["distinct"]<=info[0]["distinct"] and
              all(x["distinct"]<=y["distinct"] for x,y in zip(info,info[1:])),
              "Projection introduced information")
        groups.append([issued,*info])
    return dict(details=details,groups=groups)


def render(d):
    a = d["analysis"]
    details,groups = a["details"],a["groups"]
    n = [x["remove"] for x in details if x["remove"] is not None]
    stable = max(x["stable"] for x in details)
    out = ["# When did the transferred choice stop changing?","",
           "This [post hoc check](../STABILITY.md) reads only published prices and forecast digests. "
           f"Once **{stable} of eight panels** are available, every subset of that size or larger "
           "selects the final program at every width and destination. A panel adds one 128-byte "
           "segment from each of eight donors. A round adds two panels.","",
           "## Sensitivity to historical composition","",
           "The 255 nonempty panel subsets include odd sizes. Stable gives the smallest size "
           "from which all subsets agree with the final winner. Deletions allow unbalanced "
           "removal of individual segments from the 64-segment full fit. A dash means no "
           "nonempty remainder can change that choice. For each rival we remove the greatest "
           "contributions to the winner’s advantage first. An independent dynamic program "
           "verifies every deletion count with the original tie rule.","",
           row("Home","Width","Winner","Distinct","Stable","Deletions","Disagreements at sizes 1–8"),
           row("---","---:","---:","---:","---:","---:","---")]
    for x in details:
        out.append(row(capacity.HOMES[x["home"]],x["width"],x["winner"],x["unique"],x["stable"],
                       x["remove"] or "—",", ".join(map(str,x["different"]))))
    out += ["",f"Of 27 full-fit decisions, {len(n)} could change under individual deletions. "
            + (f"The minimum numbers of removals ranged from {min(n)} to {max(n)}." if n else ""),
            "Deleting examples changes the training distribution. This sensitivity analysis "
            "does not select training data for the learner.","",
            "## Could a fixed recipient improve three times?","",
            "Each code is a vector across the nine destinations. The registered code for this "
            "screen contains the winning program at each of three widths. A deterministic "
            "recipient starting from the same state with identical input cannot produce "
            "four different losses from fewer than four distinct codes. Repeating a code "
            "at nonadjacent rounds also precludes three strict gains. This argument assumes "
            "the code is the only input that changes with the round.","",
            "The first row instead compares actual query forecasts. Longer ordered lists "
            "below are hypothetical. They record more information about the training rankings "
            "without changing any forecast. All counts are out of 2,520 orders.","",
            row("Code","Unique by round","Equal at 1→2, 2→3, 3→4","Any adjacent repeat",
                "Every step changes","Four distinct","Four distinct, drop one"),
            row("---",*(["---:"]*6))]
    for j,label in enumerate(("Wire","Winner",*[f"Top {k}" for k in DEPTHS[1:]])):
        z = groups[0][j]
        drops = [g[j]["distinct"] for g in groups[1:]]
        out.append(row(label,", ".join(map(str,z["unique"])),", ".join(map(str,z["same_step"])),
                       z["repetitions"],z["all_changed"],z["distinct"],f"{min(drops)}–{max(drops)}"))
    out += ["","More distinct codes only satisfy a necessary condition. The "
            "[prior bound](DIAGNOSTIC.md) also applies to any use of these rankings as "
            "initial weights for Bayesian mixtures over the same 108 fixed paths. "
            "The bound leaves the behavior of other downstream updates open.","",
            "## Reproduction","",
            "The judge verified 1,215 registered policy digests, recomputed 6,885 width choices, "
            "and cross-checked all 2,520 schedules by an independent permutation enumeration. "
            f"The analysis used {d['cpu_s']:.3f} CPU seconds over {d['elapsed_s']:.3f} seconds. "
            "The [receipt](stability.json) retains all omissions. No raw observations or new "
            "query scores entered this analysis.",""]
    return "\n".join(out)


def pins():
    return {p:digest(Path(p)) for p in FILES}


def run():
    with lock():
        signal.signal(signal.SIGTERM,interrupt)
        start,used = time.monotonic(),cpu()
        check(not OUT.exists(),"Completed stability check")
        files = pins()
        _,a = verify.audit()
        result = analyze(a)
        check(files==pins(),"Inputs changed")
        d = dict(files=files,analysis=result,cpu_s=cpu()-used,elapsed_s=time.monotonic()-start)
        tmp = OUT.with_suffix(".tmp")
        tmp.write_text(json.dumps(d,separators=(",",":"),allow_nan=False)+"\n")
        tmp.replace(OUT)
        return d


def audit():
    d = json.loads(OUT.read_text())
    _,a = verify.audit()
    check(d["files"]==pins() and d["analysis"]==analyze(a) and
          all(0<d[k]<np.inf for k in ("cpu_s","elapsed_s")),"Stability receipt")
    return d


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run",action="store_true")
    d = run() if parser.parse_args().run else audit()
    write(screen.DEST/"STABILITY.md",render(d))
    print("Distinct codes in four rounds",[v["distinct"] for v in d["analysis"]["groups"][0]])
