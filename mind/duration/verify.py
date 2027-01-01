"""Verify the duration screen from public evidence or also check private receipts."""
import argparse
from fractions import Fraction
from hashlib import sha256
import json
from pathlib import Path
import re

import numpy as np

from duration import controls,score,screen
from hiring.controls import check
from judge import extended,home
from merging import verify as prior
from worlds import continuation

UNIT = 1<<49
LABELS = prior.LABELS[:76]+("fresh_pairs","memoryless_age","all_ages","first_age",
         "flat_hazard","falling","rising","private_hazard","duration","shuffle_cuts",
         "local_duration","scrambled","shared_counts","short_age","optimal_duration")
WINDOWS = ("memoryless_age","all_ages","private_hazard","local_duration","shuffle_cuts",
           "scrambled","shared_counts","short_age")


def provenance(doc,private):
    info = doc["continuation"]
    source = info["source"]
    check(extended.START==11625 and screen.OFFSETS==(11625,11825)
          and info["logical"]==[11625,11825,12025] and info["weather"]==[0,200,400]
          and info["years"]==list(range(2016,2026)),"Changed continuation offsets")
    check(info["historical"]==list(continuation.MONTHS) and info["stream"]==list(continuation.STREAM)
          and len(source)==2 and type(source[0]) is int and source[0]>=continuation.MONTHS[0]
          and re.fullmatch("[0-9a-f]{64}",source[1])
          and info["exact_snapshot"] is (tuple(source)==continuation.SNAPSHOT),"Weather provenance drift")
    if private:
        _,verified = extended.verify_inputs(screen.OFFSETS)
        check(json.loads(json.dumps(verified))==info,"Private weather provenance changed")


def inventory(a):
    v = (16,9,2)
    layout = dict(costs=(v+(91,3),"<f8"),hashes=(v+(91,),"S64"),states=(v+(3,),"S64"),
                  masks=(v+(3,),"u1"),training=((9,8,256),"<u8"),grid=((9,2,256),"<u8"),
                  trace=((9,2,256,3),"<f8"),tags=((9,2,256),"S64"),merge_work=((9,2,6),"<i8"),
                  train_unique=((9,8),"<i8"),grown_masks=((9,4),"u1"),changes=((9,3),"<i8"))
    for prefix,n in (("",2),("train_",8)):
        layout[prefix+"stats"] = ((9,n,32,9,2),"<i8")
        layout[prefix+"tails"] = ((9,n,32,9),"<i8")
    check(set(a)==set(layout),"Archive members changed")
    for key,(shape,dtype) in layout.items():
        x = a[key]
        check(x.shape==shape and x.dtype==np.dtype(dtype),f"Malformed {key}")
        if dtype=="S64":
            check(all(re.fullmatch(rb"[0-9a-f]{64}",s) for s in x.flat),f"Invalid {key} digest")
        else:
            check(np.isfinite(x).all() and np.all(x>=0),f"Invalid {key}")
    for key in ("trace","costs"):
        delta = np.diff(a[key],axis=-1,prepend=0.)
        check(((delta>0)&(delta<=[3200,9600,12800])).all(),"Invalid prefix prices")
    neutral = sha256((32768).to_bytes(2,"little")*1600).hexdigest().encode()
    check(np.all(a["hashes"][...,6]==neutral) and np.all(a["costs"][...,6,:]==[200,800,1600]),
          "Changed neutral forecast")


def ages(a,prefix,n):
    """Every run ends with one observed event or one censored position."""
    exposure,event = np.moveaxis(a[prefix+"stats"],-1,0)
    tails = a[prefix+"tails"]
    widths = np.arange(2,34)
    check(np.all((event<=exposure)&(exposure<=n)&(tails<=33))
          and np.all(exposure.sum(axis=-1)==n-widths) and np.all(tails.sum(axis=-1)==widths),
          "Exposure, event or censor count drift")
    # In a bin of length L, each survivor uses L exposures. An event uses
    # 1..L and a censored run 0..L-1. The final bin is open-ended.
    exits = event+tails
    entered = np.cumsum(exits[...,::-1],axis=-1)[...,::-1]
    length = np.array([1,1,1,1,4,8,16,32])
    used = exposure[...,:8]
    check(np.all(used>=entered[...,1:]*length+event[...,:8])
          and np.all(used<=entered[...,:8]*length-tails[...,:8])
          and np.all((entered[...,8]>0)|(exposure[...,8]==0)),"Inconsistent age transitions")
    raw = a["training" if prefix else "grid"]
    check(np.all((raw>0)&(raw<=16*n*UNIT)),"Out-of-range integer prices")
    for i,j in np.ndindex(raw.shape[:2]):
        # Cuts at or beyond the last exposed bin cannot separate any observations.
        last = int(np.flatnonzero(exposure[i,j].sum(axis=0))[-1])
        canonical = np.arange(256)%(1<<last)
        check(np.array_equal(raw[i,j],raw[i,j,canonical]),"Unused age cut affected a price")
        if prefix:
            check(len(set(raw[i,j]))<=a["train_unique"][i,j]<=1<<last,"Impossible historical aliases")
        else:
            check(np.array_equal(a["tags"][i,j],a["tags"][i,j,canonical]),"Unused age cut changed a path")


def merge_work(a):
    windows = edges = validation = pairs = 0
    for b in range(256,1600,256):
        for s in range(2,34):
            windows += b//2-2
            validation += b//2-s-2
            size = min(4*s,(b//2-2)//2)
            edges += size*(size-1)//2
            pairs += size//2
    w,e,v,p,m,t = np.moveaxis(a["merge_work"],-1,0)
    check(np.all((w==windows)&(v==validation)&(t==32*(1600-256))
                 &(p<=v)&(m<=pairs)&(m<=e)&(e<=edges)),"Inherited merge work drift")


def fits(training,w):
    """Independently fit historical panels using Python-integer reductions."""
    other = training[[d for d in range(9) if d!=w]]
    local = prior.best(training[w])
    for i in range(16):
        mask = prior.best(other[:,i%8])
        bits = [(mask>>b)&1 for b in range(8)]
        order = np.random.Generator(np.random.PCG64(i+1)).permutation(bits)
        shuffle = sum(int(b)<<j for j,b in enumerate(order))
        yield mask,shuffle,local


def historical(a):
    training = a["training"]
    for w in range(9):
        for i,expected in enumerate(fits(training,w)):
            check(np.all(a["masks"][i,w]==expected),"Foreign, shuffle or local mask drift")
        other = training[[d for d in range(9) if d!=w]]
        rounds = [prior.best(other[:,:k]) for k in (2,4,6,8)]
        check(np.array_equal(a["grown_masks"][w],rounds),"Changed growing fit")


def inherited(doc,h):
    """Check receipts down to the historical vector tables. Refit all merge masks."""
    prior.inherited(doc)
    folder = Path("merging/results")
    receipt = json.loads((folder/"summary.json").read_text())
    check(doc["files"][str(folder/"paths.npz")]==receipt["evidence"]["paths.npz"],
          "Changed historical merge archive")
    old = controls.archived()
    prices = old[0]["training"]
    check(np.all((prices>0)&(prices<=16*1024*UNIT)),"Invalid historical merge prices")
    for w in range(9):
        seen = {}
        for i,(mask,shuffle,local) in enumerate(fits(prices,w)):
            expected = (mask,shuffle,local,(mask&85)*3,(mask&51)*5)
            check(np.array_equal(controls.fit(old,w,i+1)[0],expected),"Inherited merge fit changed")
            for col,m in zip((66,67,68,69,70,71,72,74,75),(0,255,170,204,*expected),strict=True):
                pair = tuple(h[i,w,:,col])
                check(seen.setdefault(m,pair)==pair,"Inherited merge alias drift")
            random = tuple(h[i,w,:,73])
            check(seen.setdefault(("random",mask),random)==random and (mask or random==seen[0]),
                  "Inherited random pair drift")


def aliases(a):
    c,h = a["costs"],a["hashes"]
    fixed = [*range(6,31),32,33,*range(35,43),*range(44,49),*range(51,55),57,
             *range(62,70),72,*range(76,84),86,90]
    paired = [31,34,43,49,50,55,58,59,60,61,70,73,74,75,84,87,88,89]
    check(np.all(h[...,fixed]==h[:1,...,fixed]) and
          np.array_equal(h[:8,...,paired],h[8:,...,paired]),"Unexpected dependence on seed")
    check(np.all(h[...,11,None]==h[...,[14,35,51,64]]) and
          np.array_equal(h[...,14:22],h[...,29:21:-1]),"Changed inherited phase forecasts")
    check(np.all(c[...,66:77,0]==c[...,66,None,0]),"Changed forecasts before first proposal")
    check(np.array_equal(a["trace"][...,2],a["grid"].astype(float)/UNIT),"Grid total drift")
    for w,j in np.ndindex(9,2):
        tags,trace = a["tags"][w,j],a["trace"][w,j]
        observed = {}
        for records,fees in ((tags,trace),(h[:,w,j],c[:,w,j])):
            for key,row in zip(records.flat,fees.reshape(-1,3),strict=True):
                check(np.array_equal(observed.setdefault(key,row),row),"Duplicate prices disagree")
        winner = int(a["grid"][w,j].argmin())
        ablations = {}
        for i,rules in enumerate(a["masks"][:,w,j]):
            mask,shuffle,local = map(int,rules)
            # Capping at four collapses the partition to the first three cuts.
            cols = [77,78,79,84,85,86,89,90]
            ids = [0,255,1,mask,shuffle,local,mask&7,winner]
            check(np.array_equal(h[i,w,j,cols],tags[ids]),"Rule or best mask mismatch")
            pair = tuple(h[i,w,j,87:89])
            check(ablations.setdefault(mask,pair)==pair and (mask not in (0,255) or pair[0]==tags[mask]),
                  "Inconsistent duration ablation")
    grown = a["tags"][np.arange(9)[:,None],1,a["grown_masks"]]
    check(np.array_equal(a["changes"]==0,grown[:,:-1]==grown[:,1:]) and
          np.all(a["changes"]<=1600-4),"Inconsistent historical changes")


def validate(a):
    inventory(a)
    ages(a,"train_",1024)
    ages(a,"",1600)
    merge_work(a)
    historical(a)
    aliases(a)


def history(doc,a):
    masks = a["grown_masks"]
    seen = doc["history"]
    switches = [sum(int(x).bit_count() for x in col) for col in (masks[:,1:]^masks[:,:-1]).T]
    check(switches==seen["switches"] and np.count_nonzero(masks[:,1:]!=masks[:,:-1],axis=0).tolist()
          ==seen["rule_changes"] and a["changes"].sum(axis=0).tolist()==seen["changes"],
          "Changed historical decisions")
    references = a["costs"][0,:,1][:,[77,78,83,86]]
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
    """Choose by support alone. Charge whole-query opportunity as exact fractions."""
    menus = {name:[i] for i,name in enumerate(LABELS[:90])}
    menus.update(native=list(range(7)),previous=list(range(77)))
    for prefix,start in (("",0),("restricted_",6)):
        for name,extra in (("base",[]),("full",[84]),("null",[85])):
            menus[prefix+name] = [*range(start,84),*extra]
    check(screen.LABELS==LABELS and score.MENUS==menus and score.WINDOWS==WINDOWS,
          "Unexpected support menu or labels")
    sums = {name:[Fraction()]*3 for name in menus}
    chosen = {name:[] for name in menus}
    oracle = dict.fromkeys(menus,Fraction())
    selected = dict.fromkeys(("full_duration_selected","null_shuffle_cuts_selected",
                              "restricted_full_duration_selected","restricted_null_shuffle_cuts_selected"),0)
    reference = expanded = minimum = Fraction()
    improved = 0
    seeds = {name:np.empty((16,9,3)) for name in menus}
    for i,w in np.ndindex(16,9):
        support,query = c[i,w]
        prices = [[Fraction(float(x)) for x in row] for row in query]
        best = min(row[2] for row in prices[:84])
        extra = min(best,prices[84][2],prices[90][2])
        reference += best
        expanded += extra
        improved += int(extra<best)
        minimum += prices[90][2]
        for name,cols in menus.items():
            k = min(cols,key=lambda j:support[j,2])
            if len(cols)>1 and k in (84,85):
                selected[name+"_"+LABELS[k]+"_selected"] += 1
            chosen[name].append(h[i,w,1,k])
            seeds[name][i,w] = query[k]
            oracle[name] += min(prices[j][2] for j in cols)
            for j,x in enumerate(prices[k]):
                sums[name][j] += x
    raw = sums["pool"][2]
    paid = raw+144*(5504+Fraction(51200,65536))
    gain = reference-expanded
    check(doc["decision"]==("implement" if 50*gain>=paid else "omit"),"Changed threshold")
    expected = dict(pool_bits=raw,paid_bits=paid,ref_bits=reference,oracle_bits=expanded,
                    gain_bits=gain,opportunity_pct=100*gain/paid,raw_opportunity_pct=100*gain/raw,
                    improved=improved,optimal_duration_bits=minimum,optimal_duration_bpb200=minimum/(144*200),
                    **selected)
    for key,row in sums.items():
        for j,n in enumerate((25,100,200)):
            field = f"{key}_bpb{n}"
            expected[field] = row[j]/(144*n)
            by_seed = seeds[key][:,:,j].mean(axis=1)/n
            omit = np.delete(seeds[key][:,:,j],3,axis=1).mean()/n
            check(np.allclose(doc["paired_95"][field]["pairs"],by_seed,atol=1e-12,rtol=0)
                  and abs(doc["without_weather"][field]-omit)<1e-12,"Seed or weather omission curve drift")
    for first,second in score.PAIRS:
        expected[f"forward_{first}_vs_{second}_pct"] = 100*(sums[second][2]-sums[first][2])/paid
        expected[f"oracle_{first}_vs_{second}_pct"] = 100*(oracle[second]-oracle[first])/paid
        expected[f"{first}_changed_{second}"] = sum(x!=y for x,y in zip(chosen[first],chosen[second],strict=True))
    check(all(abs(doc["pooled"][k]-float(x))<1e-8 for k,x in expected.items()),
          "Independent price or selection mismatch")
    for label,rows in (("within",h),("causal",h[...,:90]),("query",h[:,:,1,:90])):
        distinct = sum(len(set(row)) for row in rows.reshape(-1,rows.shape[-1]))
        check(doc["distinct_"+label]==distinct and doc["duplicate_"+label]==rows.size-distinct,
              "Changed duplicate count")
    for control in WINDOWS:
        delta = seeds[control]-seeds["duration"]
        for j,n in enumerate((25,75,100)):
            values = (delta[:,:,j]-(delta[:,:,j-1] if j else 0))/n
            row = doc["windows"][control][j]
            seed = values.mean(axis=1)
            homes = values.mean(axis=0)
            omit = [np.delete(homes,w).mean() for w in range(9)]
            check(all(np.allclose(x,y,atol=1e-12,rtol=0) for x,y in (
                (row["seed"]["pairs"],seed),(row["panel"]["means"],(seed[:8]+seed[8:])/2),
                (row["homes"],homes),(row["omit"],[min(omit),max(omit)]))),
                "Changed disjoint adaptation window")


def verify(private=False):
    doc,a = home.audit(screen,private)
    provenance(doc,private)
    validate(a)
    history(doc,a)
    bounds(doc,a["costs"],a["hashes"])
    inherited(doc,a["hashes"])
    return doc


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--private",action="store_true")
    doc = verify(parser.parse_args().private)
    print(doc["decision"],doc["pooled"]["opportunity_pct"],doc["steps_with_wake"])
