"""Public verification of fixed merge policies, historical fits and the exact gate."""
import argparse
from fractions import Fraction
from hashlib import sha256
import json
from pathlib import Path
import re

import numpy as np

from causes import verify as prior
from hiring.controls import check
from judge.home import audit
from merging import controls,score,screen

UNIT = 1<<49
LABELS = prior.LABELS[:61]+("mixture_growth","local_mixture_growth","global_change",
         "phase_change","suffix_change","separate","always_merge","validation","distance",
         "merge","shuffle_merge","local_merge","random_pairs","no_validation",
         "no_distance","optimal_merge")


def inventory(a):
    v = (16,9,2)
    layout = dict(costs=(v+(77,3),"<f8"),hashes=(v+(77,),"S64"),states=(v+(3,),"S64"),
                  masks=(v+(5,),"u1"),changed=(v,"<i8"),training=((9,8,256),"<u8"),
                  grid=((9,2,256),"<u8"),trace=((9,2,256,3),"<f8"),tags=((9,2,256),"S64"),
                  train_unique=((9,8),"<i8"),grown_masks=((9,4),"u1"),changes=((9,3),"<i8"))
    for prefix,n in (("",2),("train_",8)):
        layout[prefix+"stats"] = ((9,n,8,5),"<i8")
        layout[prefix+"gains"] = ((9,n,8),"<f8")
        layout[prefix+"work"] = ((9,n,6),"<i8")
    check(set(a)==set(layout),"Archive members changed")
    for key,(shape,dtype) in layout.items():
        x = a[key]
        check(x.shape==shape and x.dtype==np.dtype(dtype),f"Malformed {key}")
        if dtype=="S64":
            check(all(re.fullmatch(rb"[0-9a-f]{64}",s) for s in x.flat),f"Invalid {key} digest")
        else:
            check(np.isfinite(x).all() and (key.endswith("gains") or np.all(x>=0)),f"Invalid {key}")
    for key in ("trace","costs"):
        delta = np.diff(a[key],axis=-1,prepend=0.)
        check(((delta>0)&(delta<=[3200,9600,12800])).all(),"Invalid prefix prices")
    neutral = sha256((32768).to_bytes(2,"little")*1600).hexdigest().encode()
    check(np.all(a["hashes"][...,6]==neutral) and np.all(a["costs"][...,6,:]==[200,800,1600]),
          "Changed neutral forecast")


def best(rows):
    """Earliest exact minimum, widening the grid entries before summing."""
    totals = [sum(column) for column in zip(*rows.reshape(-1,256).tolist(),strict=True)]
    return totals.index(min(totals))


def historical(a):
    training = a["training"]
    for w in range(9):
        other = training[[d for d in range(9) if d!=w]]
        local = best(training[w])
        for i in range(16):
            mask = best(other[:,i%8])
            bits = np.array([(mask>>b)&1 for b in range(8)],dtype=np.uint8)
            order = np.random.Generator(np.random.PCG64(i+1)).permutation(bits)
            shuffle = sum(int(b)<<j for j,b in enumerate(order))
            without_validation = (mask&85)*3
            without_distance = (mask&51)*5
            expected = [mask,shuffle,local,without_validation,without_distance]
            check(np.all(a["masks"][i,w]==expected),"Foreign, shuffle, local or ablation mask drift")
        rounds = [best(other[:,:k]) for k in (2,4,6,8)]
        check(np.array_equal(a["grown_masks"][w],rounds),"Changed growing fit")


def cells(a,prefix,n):
    """Use the registered boundary clocks and the combinatorial matching limits."""
    stats,gains,work = (a[prefix+key] for key in ("stats","gains","work"))
    proposed,used,bad,good,ticks = np.moveaxis(stats,-1,0)
    check(np.all((bad+good<=used)&(used<=proposed)&(used<=ticks)&((ticks==0)==(used==0))),
          "Invalid merge counts")
    check(np.all((np.abs(gains)<=16*ticks)&((gains<0)|(bad==0)|(good>0))
                 &((gains>0)|(good==0)|(bad>0))&((gains==0)|(bad+good>0))),
          "Invalid signed gains")
    windows = edges = validation = matching = 0
    for b in range(256,n,256):
        for s in range(2,34):
            windows += b//2-2
            validation += b//2-s-2
            eligible = min(4*s,(b//2-2)//2)
            edges += eligible*(eligible-1)//2
            matching += eligible//2
    # For k complete matching pairs the graph contains C(2k,2) or
    # C(2k+1,2) edges, bounded here without observing individual contexts.
    w,e,v,p,m,t = np.moveaxis(work,-1,0)
    check(np.all((w==windows)&(v==validation)&(t==(n-256)*32)&(m==proposed.sum(axis=-1))
                 &(m<=matching)&(m<=e)&(e<=edges)&(p<=v)&(p>=proposed[...,1::2].sum(axis=-1))
                 &(ticks.sum(axis=-1)<=t)),"Invalid proposal or validation work")
    raw = a["training" if prefix else "grid"]
    check(np.all((raw>0)&(raw<=16*n*UNIT)),"Out-of-range integer prices")
    for i,j in np.ndindex(raw.shape[:2]):
        active = sum(1<<k for k,u in enumerate(used[i,j]) if u)
        canonical = np.arange(256)&active
        check(np.all(raw[i,j]==raw[i,j,canonical]),"Unused cell affected a price")
        if prefix:
            unique = a["train_unique"][i,j]
            check(len(set(raw[i,j]))<=unique<=2**active.bit_count(),"Impossible historical aliases")
        else:
            check(np.all(a["tags"][i,j]==a["tags"][i,j,canonical]),"Unused cell affected a wire path")


def aliases(a):
    c,h = a["costs"],a["hashes"]
    fixed = [*range(6,31),32,33,*range(35,43),*range(44,49),*range(51,55),57,
             *range(62,70),72,76]
    paired = [31,34,43,49,50,55,58,59,60,61,70,73,74,75]
    check(np.all(h[...,fixed]==h[:1,...,fixed]) and
          np.array_equal(h[:8,...,paired],h[8:,...,paired]),"Unexpected dependence on seed")
    check(np.all(h[...,11,None]==h[...,[14,35,51,64]]) and
          np.array_equal(h[...,14:22],h[...,29:21:-1]),"Changed inherited phase forecasts")
    check(np.array_equal(a["trace"][...,2],a["grid"].astype(float)/UNIT),"Grid total drift")
    for w,j in np.ndindex(9,2):
        tags,trace = a["tags"][w,j],a["trace"][w,j]
        observed = {}
        for records,fees in ((tags,trace),(h[:,w,j],c[:,w,j])):
            for key,row in zip(records.flat,fees.reshape(-1,3),strict=True):
                check(np.array_equal(observed.setdefault(key,row),row),"Duplicate prices disagree")
        check(np.all(trace[:,0]==trace[0,0]) and np.all(c[:,w,j,66:,0]==trace[0,0]),
              "Changed forecasts before first proposal")
        winner = int(a["grid"][w,j].argmin())
        paired_paths = {}
        for i,rules in enumerate(a["masks"][:,w,j]):
            mask,shuffle,local,no_validation,no_distance = map(int,rules)
            columns = [66,67,68,69,70,71,72,74,75,76]
            indices = [0,255,170,204,mask,shuffle,local,no_validation,no_distance,winner]
            check(np.array_equal(h[i,w,j,columns],tags[indices]),"Rule or best mask mismatch")
            count = int(a["changed"][i,w,j])
            accepted = sum(int(a["stats"][w,j,k,0]) for k in range(8) if (mask>>k)&1)
            value = (count,h[i,w,j,73])
            check(count<=accepted and count!=1 and (count or value[1]==tags[mask]) and
                  paired_paths.setdefault(mask,value)==value,"Pair permutation drift")
    grown = a["tags"][np.arange(9)[:,None],1,a["grown_masks"]]
    check(np.array_equal(a["changes"]==0,grown[:,:-1]==grown[:,1:]) and
          np.all(a["changes"]<=1600-256),"Inconsistent historical changes")


def validate(a):
    inventory(a)
    cells(a,"train_",1024)
    cells(a,"",1600)
    historical(a)
    aliases(a)


def history(doc,a):
    masks = a["grown_masks"]
    seen = doc["history"]
    switches = [sum(int(x).bit_count() for x in col) for col in (masks[:,1:]^masks[:,:-1]).T]
    check(switches==seen["switches"] and np.count_nonzero(masks[:,1:]!=masks[:,:-1],axis=0).tolist()
          ==seen["rule_changes"] and a["changes"].sum(axis=0).tolist()==seen["changes"],
          "Changed historical decisions")
    references = a["costs"][0,:,1][:,[66,67,68,69,72]]
    acquired = a["trace"][np.arange(9)[:,None],1,masks]
    rates = np.concatenate((acquired,references),axis=1)/[25,100,200]
    means = rates.mean(axis=2)
    gains = means[:,:3]-means[:,1:4]
    omit = np.stack([np.delete(gains,w,axis=0).mean(axis=0) for w in range(9)])
    expected = dict(prefixes=rates.mean(axis=0),homes=means,means=means.mean(axis=0),
                    adjacent=gains.mean(axis=0),omit_min=omit.min(axis=0),omit_max=omit.max(axis=0))
    check(all(np.allclose(v,seen[k],rtol=0,atol=1e-12) for k,v in expected.items()),
          "Changed historical prices")


def bounds(doc,c,h):
    """Rebuild all menus and make each support choice before charging query loss."""
    menus = {name:[i] for i,name in enumerate(LABELS[:76])}
    menus.update(native=list(range(7)),previous=list(range(63)))
    for prefix,start in (("",0),("restricted_",6)):
        for name,extra in (("base",[]),("full",[70]),("null",[71])):
            menus[prefix+name] = [*range(start,70),*extra]
    check(screen.LABELS==LABELS and score.MENUS==menus and screen.OFFSETS==(11225,11425)
          and score.WINDOWS==("separate","always_merge","validation","local_merge","random_pairs",
                              "no_validation","no_distance"),"Unexpected support menu, labels or offsets")
    sums = {name:[Fraction()]*3 for name in menus}
    chosen = {name:[] for name in menus}
    oracle = dict.fromkeys(menus,Fraction())
    selected = dict.fromkeys(("full_merge_selected","null_shuffle_merge_selected",
                              "restricted_full_merge_selected","restricted_null_shuffle_merge_selected"),0)
    reference = expanded = minimum = Fraction()
    improved = 0
    for (support,query),tags in zip(c.reshape(144,2,77,3),h[:,:,1].reshape(144,77),strict=True):
        prices = [[Fraction(float(x)) for x in row] for row in query]
        best = min(row[2] for row in prices[:70])
        extra = min(best,prices[70][2],prices[76][2])
        reference += best
        expanded += extra
        improved += int(extra<best)
        minimum += prices[76][2]
        for name,cols in menus.items():
            k = min(cols,key=lambda j:support[j,2])
            if len(cols)>1 and k in (70,71):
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
                    improved=improved,optimal_merge_bits=minimum,optimal_merge_bpb200=minimum/(144*200),
                    **selected)
    for key,row in sums.items():
        for n,x in zip((25,100,200),row,strict=True):
            expected[f"{key}_bpb{n}"] = x/(144*n)
    for first,second in score.PAIRS:
        expected[f"forward_{first}_vs_{second}_pct"] = 100*(sums[second][2]-sums[first][2])/paid
        expected[f"oracle_{first}_vs_{second}_pct"] = 100*(oracle[second]-oracle[first])/paid
        expected[f"{first}_changed_{second}"] = sum(x!=y for x,y in zip(chosen[first],chosen[second],strict=True))
    check(all(abs(doc["pooled"][k]-float(x))<1e-8 for k,x in expected.items()),
          "Independent price or selection mismatch")
    for label,rows in (("within",h),("causal",h[...,:76]),("query",h[:,:,1,:76])):
        distinct = sum(len(set(row)) for row in rows.reshape(-1,rows.shape[-1]))
        check(doc["distinct_"+label]==distinct and doc["duplicate_"+label]==rows.size-distinct,
              "Changed duplicate count")


def inherited(doc):
    """Recover the earlier online-mixture masks from historical cells alone."""
    for name in ("span","carry","edges","causes"):
        folder = Path(name)/"results"
        prior_doc = json.loads((folder/"summary.json").read_text())
        check(doc["files"][str(folder/"paths.npz")]==prior_doc["evidence"]["paths.npz"],
              "Changed historical archive")
    receipt = json.loads((folder/"objectives.json").read_text())
    check(doc["files"][str(folder/"objectives.npz")]==receipt["sha256"],"Changed objective archive")
    old = controls.archived()
    ((bins,fees),_,_),masks = old
    with np.load(folder/"objectives.npz",allow_pickle=False) as f:
        counts = f["vectors"][:72]
        tables = np.split(f["units"][:int(counts.sum())],counts.cumsum()[:-1])
    prices = np.empty((9,8,4096),dtype=object)
    for w,k in np.ndindex(9,8):
        actions = prior.schedules(bins[w,k])
        rows,index = np.unique(actions,axis=0,return_inverse=True)
        table = tables[8*w+k]
        check(len(rows)==len(table),"Changed historical vector count")
        prices[w,k] = table[index.ravel()]
    for w in range(9):
        local = prices[w].sum(axis=0).argmin()
        other = [d for d in range(9) if d!=w]
        foreign = prices[other].sum(axis=0).argmin(axis=1)
        for k in range(8):
            stage = prior.mask(prior.backward(bins[other,k],fees[other,k]))
            check(np.array_equal(masks[w,k],[stage,foreign[k],local]),"Historical mask mismatch")
            _,extra = controls.fit(old,w,k+1)
            check([prior.mask(r) for r in extra]==[foreign[k],local],"Control fit drift")


def verify(private=False):
    doc,a = audit(screen,private)
    validate(a)
    history(doc,a)
    bounds(doc,a["costs"],a["hashes"])
    inherited(doc)
    return doc


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--private",action="store_true")
    doc = verify(parser.parse_args().private)
    print(doc["decision"],doc["pooled"]["opportunity_pct"],doc["steps_with_wake"])
