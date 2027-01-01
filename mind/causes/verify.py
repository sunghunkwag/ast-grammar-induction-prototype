"""Offline audit of cause births, donor exclusion, mask aliases and exact opportunity."""
import argparse
from fractions import Fraction
import json
from pathlib import Path

import numpy as np

from carry.verify import SMALL, votes
from causes import score, screen
from edges.verify import _policy
from hiring.controls import check
from judge.home import audit
from phrases.verify import inventory
from span import verify as span

UNIT = 1<<49
STAGES = (8,16,32,64)
PRIVATE = (0,0,1)*4
LABELS = span.LABELS[:51]+("none","one","immediate","threshold","growth","shuffle_growth",
                           "local_growth","random_mask","exclusive","hard_single",
                           "fixed","optimal","exhaustive")


def backward(bins,prices):
    """Sum exact savings against each row's later stop, rather than summing costs."""
    b = bins.reshape(-1,4).tolist()
    p = prices.reshape(-1,5).tolist()
    stop = [0]*len(p)
    rule = [0]*12
    for t in (3,2,1,0):
        gain = [0,0,0,0]
        for cells,row,k in zip(b,p,stop,strict=True):
            gain[cells[t]] += row[k]-row[t+1]
        for cell in range(3):
            rule[3*t+cell] = int(gain[cell]>0)
        for i,cells in enumerate(b):
            if cells[t]<3 and rule[3*t+cells[t]]:
                stop[i] = t+1
    return np.asarray(rule,dtype=np.uint8)


def schedules(bins):
    """Enumerate masks in ascending order, committing only the first stop."""
    masks = np.arange(4096,dtype=np.int32)[:,None]
    ids = np.zeros((4096,32),dtype=np.uint8)
    for t,cell in enumerate(bins.T):
        birth = (cell<3)&((masks>>(3*t+cell))&1!=0)
        ids[(ids==0)&birth] = t+1
    return ids


def mask(rule):
    return sum(int(bit)<<i for i,bit in enumerate(rule))


def provenance(a,spans,carry,encoded):
    b,p = a["train_bins"],a["training"]
    check(spans.shape==(9,8,32,4,4) and spans.dtype==np.float64,"Invalid span archive")
    span.counts(spans)
    check(screen.MEMORYLESS==SMALL and carry.shape==(9,8,256) and
          carry.dtype==np.uint64 and np.all((carry>0)&(carry<=1024*16*UNIT)),
          "Changed recurrence training")
    graph = span._graph_history(encoded)
    growing = []
    for w in range(9):
        other = [d for d in range(9) if d!=w]
        local = backward(b[w],p[w])
        for i in range(16):
            panel = (other,i%8)
            foreign = backward(b[panel],p[panel])
            shuffle = np.random.Generator(np.random.PCG64(i+1)).permutation(foreign)
            expected = np.stack((foreign,shuffle,local))
            check(np.all(a["rules"][i,w]==expected),"Donor, permutation or local fit drift")
            rules,matrices,full,small,graph_rule = screen.fit(((b,p),None,(spans,carry,graph)),w,i+1)
            train = carry[panel]
            check(np.array_equal(rules,expected) and np.array_equal(matrices,span._fit(spans[panel]))
                  and np.array_equal(full,votes(train)) and np.array_equal(small,votes(train[:,SMALL]))
                  and np.array_equal(graph_rule,_policy(graph[panel])),"Changed inherited or panel fit")
        rules = np.stack([backward(b[other,:n],p[other,:n]) for n in (2,4,6,8)])
        check(np.array_equal(screen.growth((b,p),w),rules),"Changed successive panel fit")
        growing.append(rules)
    return np.stack(growing)


def grid(a):
    """Recover prices and aliases at each width before any uniform averaging."""
    check(screen.STAGES==STAGES and screen.causes.STAGES==STAGES and
          np.array_equal(screen.PRIVATE,PRIVATE),"Changed birth clock or threshold")
    widths = np.arange(2,34)[:,None]
    g = a["grid"]
    check(np.all((g>0)&(g<=1600*16*UNIT)),"Invalid grid price")
    for n,b,p in ((1024,a["train_bins"],a["training"]),
                  (1600,a["bins"],g[...,4:,:].swapaxes(-1,-2))):
        blocked = widths*STAGES>=n
        check(np.all((b==3)==blocked) and np.all(b<=3),"Unavailable birth bin changed")
        check(np.all((p>0)&(p<=n*16*UNIT)) and np.all((p[...,1:]==p[...,:1])|~blocked),
              "Invalid price for birth time")
    size,overlap,same = np.moveaxis(a["stats"],-1,0)
    check(np.all(np.where(blocked,size==0,(size>=2)&(size<=widths))) and
          np.all(overlap<=size) and np.all((same==0)|((same==1)&~blocked&(size==overlap))),
          "Impossible membership or overlap")
    for w in range(9):
        for j in range(2):
            raw = g[w,j]
            private = [next((k for k,x in enumerate(row,1) if x==2),0) for row in a["bins"][w,j]]
            check(np.array_equal(raw[1],raw[4]) and
                  np.array_equal(raw[3],raw[4+np.asarray(private),np.arange(32)]),
                  "Changed threshold or never grid")
            winners = []
            for col,methods in ((61,range(4)),(62,range(4,9))):
                value,k,s = min((int(raw[k,s]),k,s) for k in methods for s in range(32))
                check(np.all(a["costs"][:,w,j,col,2]==value/UNIT),"Wrong fixed-width price")
                if k==1:
                    k = 4
                if k==3:
                    k = 4+private[s]
                winners.append((k,s))
            if winners[0]==winners[1]:
                check(np.all(a["hashes"][:,w,j,61]==a["hashes"][:,w,j,62]),
                      "Identical width winner has different digest")


def equivalences(a,growing):
    """Check common masks against all archived paths, including the four refits.

    The compact archive has no wire codes for unselected masks. Full repricing
    of those paths is possible only by replaying the original private streams.
    """
    h = a["hashes"]
    fixed = [*range(6,31),32,33,*range(35,43),*range(44,49),*range(51,55),57,61,62,63]
    paired = [31,34,43,49,50,55,58,59,60]
    check(np.all(h[...,fixed]==h[:1,...,fixed]) and
          np.array_equal(h[:8,...,paired],h[8:,...,paired]),"Unexpected seed dependence")
    check(np.all(h[...,11,None]==h[...,[14,35,51]]) and
          np.array_equal(h[...,14:22],h[...,29:21:-1]),"Changed no-cause or XOR predictions")
    for w in range(9):
        for j in range(2):
            ids = schedules(a["bins"][w,j])
            unique = {row.tobytes() for row in ids}
            best,n,paths = a["search"][w,j]
            check(0<=best<4096 and n==len(unique) and 1<=paths<=n and
                  not np.any(np.all(ids[:best]==ids[best],axis=1)),"Invalid mask search or tie")
            tags,costs = h[:,w,j],a["costs"][:,w,j,:,2]
            observed = {}
            controls = {}
            def add(k,tag,cost):
                key = ids[k].tobytes()
                check(observed.setdefault(key,tag)==tag,"Same schedule changed predictions")
                check(costs[0,63]<=cost and (tag!=tags[0,63] or k>=best),
                      "Exhaustive price or mask tie mismatch")
            for k,col in ((0,52),(mask(PRIVATE),54),(best,63)):
                add(k,tags[0,col],costs[0,col])
            for i in range(16):
                for r,rule in enumerate(a["rules"][i,w,j]):
                    k = mask(rule)
                    check(np.array_equal(ids[k],a["choices"][i,w,j,r]),"Changed width choice")
                    add(k,tags[i,55+r],costs[i,55+r])
                schedule = a["choices"][i,w,j,0]
                for col in range(58,61):
                    key = (col,schedule.tobytes())
                    check(controls.setdefault(key,tags[i,col])==tags[i,col] and
                          (np.any(schedule) or tags[i,col]==tags[i,52]),"Changed ablation path")
            if j:
                for t,rule in enumerate(growing[w]):
                    k = mask(rule)
                    check(np.array_equal(ids[k],a["grown_choices"][w,t]),"Changed history choice")
                    add(k,a["grown_hashes"][w,t],a["grown"][w,t,2])
            check(len(set(observed.values()))<=paths<=n-len(observed)+len(set(observed.values())),
                  "Impossible number of distinct wire paths")


def validate(a,spans,carry,encoded):
    v = (16,9,2)
    inventory(a,dict(costs=(v+(64,3),"<f8"),hashes=(v+(64,),"S64"),states=(v+(3,),"S64"),
                     rules=(v+(3,12),"u1"),choices=(v+(3,32),"u1"),
                     training=((9,8,32,5),"<u8"),train_bins=((9,8,32,4),"i1"),
                     grid=((9,2,9,32),"<u8"),bins=((9,2,32,4),"i1"),
                     stats=((9,2,32,4,3),"<i4"),search=((9,2,3),"<i8"),
                     grown=((9,4,3),"<f8"),grown_hashes=((9,4),"S64"),
                     changes=((9,3),"<i8"),grown_choices=((9,4,32),"u1")))
    grid(a)
    growing = provenance(a,spans,carry,encoded)
    equivalences(a,growing)
    return growing


def bounds(doc,c,h):
    """Independent support and complete-trajectory calculations in rational bits."""
    menus = {name:[i] for i,name in enumerate(LABELS[:61])}
    menus.update(native=list(range(7)),previous=list(range(51)))
    for prefix,start in (("",0),("restricted_",6)):
        for name,extra in (("base",[]),("full",[55]),("null",[56])):
            menus[prefix+name] = [*range(start,55),*extra]
    check(screen.LABELS==LABELS and score.MENUS==menus and screen.OFFSETS==(10825,11025)
          and score.WINDOWS==("one","threshold","local_growth","random_mask","exclusive","hard_single"),
          "Unexpected support menu, labels or offsets")
    sums = {name:[Fraction()]*3 for name in menus}
    chosen = {name:[] for name in menus}
    oracle = dict.fromkeys(menus,Fraction())
    selected = dict.fromkeys(("full_growth_selected","null_shuffle_growth_selected",
                              "restricted_full_growth_selected","restricted_null_shuffle_growth_selected"),0)
    reference = expanded = gap = Fraction()
    improved = 0
    for (support,query),tags in zip(c.reshape(144,2,64,3),h[:,:,1].reshape(144,64),strict=True):
        prices = [[Fraction(float(x)) for x in row] for row in query]
        best = min(prices[k][2] for k in [*range(55),61])
        extra = min(best,*(prices[k][2] for k in (55,62,63)))
        reference += best
        expanded += extra
        gap += prices[61][2]-prices[62][2]
        improved += int(extra<best)
        for name,cols in menus.items():
            k = min(cols,key=lambda j:support[j,2])
            if len(cols)>1 and k in (55,56):
                selected[name+"_"+LABELS[k]+"_selected"] += 1
            chosen[name].append(tags[k])
            oracle[name] += min(prices[j][2] for j in cols)
            for j,x in enumerate(prices[k]):
                sums[name][j] += x
    raw = sums["pool"][2]
    paid = raw+144*(5504+Fraction(51200,65536))
    gain = reference-expanded
    check(doc["decision"]==("implement" if 50*gain>=paid else "omit"),"Changed threshold")
    expected = dict(pool_bits=raw,paid_bits=paid,ref_bits=reference,oracle_bits=expanded,
                    gain_bits=gain,opportunity_pct=100*gain/paid,raw_opportunity_pct=100*gain/raw,
                    restriction_bits=gap,restriction_pct=100*gap/paid,improved=improved,**selected)
    for k in (61,62,63):
        total = sum(map(Fraction,c[:,:,1,k,2].ravel().tolist()))
        expected[LABELS[k]+"_bits"] = total
        expected[LABELS[k]+"_bpb200"] = total/(144*200)
    expected["restriction_bpb200"] = gap/(144*200)
    for key,row in sums.items():
        for n,x in zip((25,100,200),row,strict=True):
            expected[f"{key}_bpb{n}"] = x/(144*n)
    for first,second in score.PAIRS:
        expected[f"forward_{first}_vs_{second}_pct"] = 100*(sums[second][2]-sums[first][2])/paid
        expected[f"oracle_{first}_vs_{second}_pct"] = 100*(oracle[second]-oracle[first])/paid
        expected[f"{first}_changed_{second}"] = sum(x!=y for x,y in zip(chosen[first],chosen[second],strict=True))
    check(all(abs(doc["pooled"][k]-float(x))<1e-8 for k,x in expected.items()),
          "Independent price or selection mismatch")
    for label,rows in (("within",h),("causal",h[...,:61]),("query",h[:,:,1,:61])):
        distinct = sum(len(set(row)) for row in rows.reshape(-1,rows.shape[-1]))
        check(doc["distinct_"+label]==distinct and doc["duplicate_"+label]==rows.size-distinct,
              "Changed duplicate count")


def verify(private=False):
    doc,a = audit(screen,private)
    def historical(study):
        folder = Path(study)/"results"
        pinned = json.loads((folder/"summary.json").read_text())["evidence"]["paths.npz"]
        check(doc["files"][str(folder/"paths.npz")]==pinned,"Changed historical evidence")
        with np.load(folder/"paths.npz",allow_pickle=False) as f:
            return f["training"]
    growing = validate(a,historical("span")[:,:,0],historical("carry")[:,:,0],historical("edges"))
    switches = (growing[:,1:]!=growing[:,:-1]).sum(axis=(0,2))
    check(switches.tolist()==doc["history"]["switches"],"Changed history switches")
    bounds(doc,a["costs"],a["hashes"])
    return doc


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--private",action="store_true")
    d = verify(parser.parse_args().private)
    print(d["decision"],d["pooled"]["opportunity_pct"],d["steps_with_wake"])
