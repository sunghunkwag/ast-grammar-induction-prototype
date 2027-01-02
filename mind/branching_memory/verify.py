"""Verify the two-history screen from public evidence or also check private receipts."""
import argparse
from fractions import Fraction
from hashlib import sha256
import json
from pathlib import Path
import re

import numpy as np

from branching_memory import controls,score,screen
from hiring.controls import check
from judge import extended,home
from consolidation import verify as prior
from worlds import continuation

UNIT = 1<<49
LABELS = prior.LABELS[:114]+("duplicate_history","always_branch","close_branch","private_branch",
         "branch","shuffle_branch","local_branch","no_close","no_mature","invert_close","invert_mature",
         "optimal_branch")
WINDOWS = ("allow","private_commit","consolidate",*LABELS[114:118],*LABELS[119:125])


def provenance(doc,private):
    info = doc["continuation"]
    source = info["source"]
    check(extended.START==11625 and screen.OFFSETS==(12825,13025)
          and info["logical"]==[12825,13025,13225] and info["weather"]==[1200,1400,1600]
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
    layout = dict(costs=(v+(126,3),"<f8"),hashes=(v+(126,),"S64"),states=(v+(3,),"S64"),
                  masks=(v+(7,),"u1"),training=((9,8,16),"<u8"),grid=((9,2,16),"<u8"),
                  trace=((9,2,16,3),"<f8"),tags=((9,2,16),"S64"),
                  train_unique=((9,8),"<i8"),grown_masks=((9,4),"u1"),changes=((9,3),"<i8"))
    for prefix,n in (("",2),("train_",8)):
        layout[prefix+"stats"] = ((9,n,32,16,12),"<i8")
        layout[prefix+"cells"] = ((9,n,32,16,5),"<i8")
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


def archive(a,prefix,n):
    s = a[prefix+"stats"]
    cells = a[prefix+"cells"]
    g,live,distinct,merged,alternative,close,held,recovery,small,evicted,paid,solo = np.moveaxis(s,-1,0)
    required = (n//np.arange(2,34)-1)[:,None]
    check(np.all(s>=0) and np.all(cells>=0) and np.all(g==required) and
          np.all(g==alternative+solo) and np.all(solo>=1) and np.all(live==merged+distinct)
          and np.all(merged>=1) and np.all(distinct>=2*alternative+solo)
          and np.all(2*g<=live) and np.all(live<=paid) and np.all(paid<=8*g)
          and np.all(4*g<=paid) and np.all(evicted<=g) and np.all(paid[...,0]==2*live[...,0]),
          "Invalid state inventory")
    bits = (np.arange(16)[:,None]>>np.arange(4))&1
    keep = cells[...,:4]*bits
    check(np.all(cells.sum(axis=-1)==g) and np.all(cells[...,4]==solo)
          and np.all(cells[...,2:4].sum(axis=-1)==close)
          and np.all(keep.sum(axis=-1)==held) and np.all(recovery<=held)
          and np.all(small<=recovery) and np.all(small<=keep[...,2]),"Invalid pruning decisions")
    raw = a["training" if prefix else "grid"]
    check(np.all((raw>0)&(raw<=16*n*UNIT)),"Out-of-range prices")
    # A second policy agreeing on every visited cell must follow exactly the same trajectory.
    used = ((cells[...,:4].sum(axis=2)>0)*(1<<np.arange(4))).sum(axis=-1)
    for i,j in np.ndindex(raw.shape[:2]):
        ids = np.arange(16)&used[i,j]
        check(np.array_equal(raw[i,j],raw[i,j,ids]) and
              np.array_equal(s[i,j],s[i,j][:,ids]) and
              np.array_equal(cells[i,j],cells[i,j][:,ids]),"Unvisited bit changed history")
        if not prefix:
            check(np.array_equal(a["tags"][i,j],a["tags"][i,j,ids]),"Unvisited bit changed forecasts")
        else:
            check(len(set(raw[i,j]))<=a["train_unique"][i,j]<=len(set(ids)),"Training aliases")


def minimum(rows):
    return min(range(16),key=lambda m:sum(int(v) for v in rows[...,m].flat))


def fits(training,w):
    other = training[np.arange(9)!=w]
    local = minimum(training[w])
    for seed in range(1,17):
        mask = minimum(other[:,(seed-1)%8])
        indices = np.random.default_rng(seed).permutation(4)
        shuffled = sum(((mask>>k)&1)<<j for j,k in enumerate(indices.tolist()))
        yield (mask,shuffled,local,(mask&3)*5,(mask&5)*3,
               ((mask&3)<<2)+(mask>>2),((mask&5)<<1)+((mask&10)>>1))


def historical(a):
    training = a["training"]
    for w in range(9):
        for i,expected in enumerate(fits(training,w)):
            check(np.all(a["masks"][i,w]==expected),"Foreign, shuffle or local mask drift")
        other = training[[d for d in range(9) if d!=w]]
        rounds = [minimum(other[:,:k]) for k in (2,4,6,8)]
        check(np.array_equal(a["grown_masks"][w],rounds),"Changed growing fit")


def inherited(doc,h):
    prior.inherited(doc,h)
    folder = Path("consolidation/results")
    receipt = json.loads((folder/"summary.json").read_text())
    check(doc["files"][str(folder/"paths.npz")]==receipt["evidence"]["paths.npz"],
          "Changed delayed-write archive")
    old = controls.archived()
    prices = old[0]["training"]
    check(np.all((prices>0)&(prices<=16*1024*UNIT)),"Invalid historical delayed-write prices")
    for w in range(9):
        seen = {}
        for i,expected in enumerate(prior.fits(prices,w)):
            mask = expected[0]
            check(np.array_equal(controls.fit(old,w,i+1)[0],expected),"Inherited delayed-write fit changed")
            for col,m in zip((103,104,105,107,108,109,110,111,112,113),(0,255,240,*expected),strict=True):
                pair = tuple(h[i,w,:,col])
                check(seen.setdefault(m,pair)==pair,"Delayed-write alias drift")


def aliases(a):
    c,h = a["costs"],a["hashes"]
    fixed = [*range(6,31),32,33,*range(35,43),*range(44,49),*range(51,55),57,
             *range(62,70),72,*range(76,84),86,*range(90,96),98,*range(103,107),109,*range(114,118),120,125]
    paired = [31,34,43,49,50,55,58,59,60,61,70,73,74,75,84,87,88,89,96,99,100,101,102,107,*range(110,114),118,*range(121,125)]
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
        for i,rules in enumerate(a["masks"][:,w,j]):
            cols = [91,114,115,116,*range(118,126)]
            ids = [0,0,15,12,*rules,winner]
            check(np.array_equal(h[i,w,j,cols],tags[ids]),"Assignment rule or optimum mismatch")
    grown = a["tags"][np.arange(9)[:,None],1,a["grown_masks"]]
    check(np.array_equal(a["changes"]==0,grown[:,:-1]==grown[:,1:]) and
          np.all(a["changes"]<=1600-4),"Inconsistent historical changes")


def validate(a):
    inventory(a)
    archive(a,"train_",1024)
    archive(a,"",1600)
    historical(a)
    aliases(a)


def history(doc,a):
    masks = a["grown_masks"]
    seen = doc["history"]
    switches = [sum(int(x).bit_count() for x in col) for col in (masks[:,1:]^masks[:,:-1]).T]
    check(switches==seen["switches"] and np.count_nonzero(masks[:,1:]!=masks[:,:-1],axis=0).tolist()
          ==seen["rule_changes"] and a["changes"].sum(axis=0).tolist()==seen["changes"],
          "Changed historical decisions")
    references = a["costs"][0,:,1][:,[91,115,117,120]]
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
    menus = {name:[i] for i,name in enumerate(LABELS[:125])}
    menus.update(native=list(range(7)),previous=list(range(114)))
    for prefix,start in (("",0),("restricted_",6)):
        for name,extra in (("base",[]),("full",[118]),("null",[119])):
            menus[prefix+name] = [*range(start,118),*extra]
    check(screen.LABELS==LABELS and score.MENUS==menus and score.WINDOWS==WINDOWS,
          "Unexpected support menu or labels")
    sums = {name:[Fraction()]*3 for name in menus}
    chosen = {name:[] for name in menus}
    oracle = dict.fromkeys(menus,Fraction())
    selected = dict.fromkeys(("full_branch_selected","null_shuffle_branch_selected",
                              "restricted_full_branch_selected","restricted_null_shuffle_branch_selected"),0)
    reference = expanded = minimum = Fraction()
    improved = 0
    seeds = {name:np.empty((16,9,3)) for name in menus}
    for i,w in np.ndindex(16,9):
        support,query = c[i,w]
        prices = [[Fraction(float(x)) for x in row] for row in query]
        best = min(row[2] for row in prices[:118])
        extra = min(best,prices[118][2],prices[125][2])
        reference += best
        expanded += extra
        improved += int(extra<best)
        minimum += prices[125][2]
        for name,cols in menus.items():
            k = min(cols,key=lambda j:support[j,2])
            if len(cols)>1 and k in (118,119):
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
                    improved=improved,optimal_branch_bits=minimum,optimal_branch_bpb200=minimum/(144*200),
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
    for label,rows in (("within",h),("causal",h[...,:125]),("query",h[:,:,1,:125])):
        distinct = sum(len(set(row)) for row in rows.reshape(-1,rows.shape[-1]))
        check(doc["distinct_"+label]==distinct and doc["duplicate_"+label]==rows.size-distinct,
              "Changed duplicate count")
    for control in WINDOWS:
        delta = seeds[control]-seeds["branch"]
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
    if private:
        version = home.version(doc["files"])
        for w in range(9):
            row = screen.train_receipt(screen.ROOT/f"train-{w:02}.npz",[version,w])
            check(set(row)=={"training","unique","stats","cells"} and all(
                np.array_equal(x,a[k if k=="training" else "train_"+k][w]) for k,x in row.items()),
                "Private training checkpoint mismatch")
    return doc


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--private",action="store_true")
    doc = verify(parser.parse_args().private)
    print(doc["decision"],doc["pooled"]["opportunity_pct"],doc["steps_with_wake"])
