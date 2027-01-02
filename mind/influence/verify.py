"""Verify the signed influence screen from public evidence or also check private receipts."""
import argparse
from fractions import Fraction
from hashlib import sha256
import json
from pathlib import Path
import re

import numpy as np

from influence import controls,score,screen
from hiring.controls import check
from judge import extended,home
from branching_memory import verify as prior
from worlds import continuation

LABELS = prior.LABELS[:125]+("residual_base","online_matrix","local_matrix","retrieval64","influence",
         "shuffle_matrix","diag_matrix","nonnegative","transpose_matrix","offdiag_matrix",
         "erased_trace","short_trace")
WINDOWS = ("allow","private_branch","branch","nearest",*LABELS[125:129],*LABELS[130:])
SUBSETS = (*[2**i for i in range(8)],*[i for i in range(1,256) if i.bit_count()%2==0],0)
ROUND = [SUBSETS.index(m) for m in (3,15,63,255)]


def provenance(doc,private):
    info = doc["continuation"]
    source = info["source"]
    check(extended.START==11625 and screen.OFFSETS==(13225,13425)
          and info["logical"]==[13225,13425,13625] and info["weather"]==[1600,1800,2000]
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
    layout = dict(costs=(v+(137,3),"<f8"),hashes=(v+(137,),"S64"),states=(v+(3,),"S64"),
                  changed=(v+(12,),"<i8"),training=((9,8),"S64"),matrices=((9,136,16,16),"<i2"),
                  trace=((9,136,3),"<f8"),tags=((9,136),"S64"),changes=((9,3),"<i8"))
    check(screen.SUBSETS==SUBSETS and screen.ROUND==ROUND,"Unexpected training subsets")
    check(set(a)==set(layout),"Archive members changed")
    for key,(shape,dtype) in layout.items():
        x = a[key]
        check(x.shape==shape and x.dtype==np.dtype(dtype),f"Malformed {key}")
        if dtype=="S64":
            check(all(re.fullmatch(rb"[0-9a-f]{64}",s) for s in x.flat),f"Invalid {key} digest")
        elif key=="matrices":
            check(np.all((x.astype(np.int64)**2).sum(axis=(-2,-1))<=(6*4096)**2),
                  "Matrix outside the Frobenius ball")
        else:
            check(np.isfinite(x).all() and np.all(x>=0),f"Invalid {key}")
    for key in ("trace","costs"):
        delta = np.diff(a[key],axis=-1,prepend=0.)
        check(((delta>0)&(delta<=[3200,9600,12800])).all(),"Invalid prefix prices")
    neutral = sha256((32768).to_bytes(2,"little")*1600).hexdigest().encode()
    check(np.all(a["hashes"][...,6]==neutral) and np.all(a["costs"][...,6,:]==[200,800,1600]),
          "Changed neutral forecast")


def inherited(doc,h):
    prior.inherited(doc,h)
    folder = Path("branching_memory/results")
    receipt = json.loads((folder/"summary.json").read_text())
    check(doc["files"][str(folder/"paths.npz")]==receipt["evidence"]["paths.npz"],
          "Changed branch archive")
    old = controls.archived()
    prices = old[0]["training"]
    check(np.all((prices>0)&(prices<=16*1024*prior.UNIT)),"Invalid historical branch prices")
    for w in range(9):
        seen = {}
        for i,expected in enumerate(prior.fits(prices,w)):
            check(np.array_equal(controls.fit(old,w,i+1)[0],expected),"Inherited branch fit changed")
            for col,m in zip((91,114,115,116,*range(118,125)),(0,0,15,12,*expected),strict=True):
                pair = tuple(h[i,w,:,col])
                check(seen.setdefault(m,pair)==pair,"Branch alias drift")


def aliases(a):
    c,h = a["costs"],a["hashes"]
    fixed = [*range(6,31),32,33,*range(35,43),*range(44,49),*range(51,55),57,
             *range(62,70),72,*range(76,84),86,*range(90,96),98,*range(103,107),109,*range(114,118),120,*range(125,129),135]
    paired = [31,34,43,49,50,55,58,59,60,61,70,73,74,75,84,87,88,89,96,99,100,101,102,107,*range(110,114),118,*range(121,125),129,*range(131,135),136]
    check(np.all(h[...,fixed]==h[:1,...,fixed]) and
          np.array_equal(h[:8,...,paired],h[8:,...,paired]),"Unexpected dependence on seed")
    check(np.all(h[...,11,None]==h[...,[14,35,51,64]]) and
          np.array_equal(h[...,14:22],h[...,29:21:-1]),"Changed inherited phase forecasts")
    check(np.all(c[...,66:77,0]==c[...,66,None,0]),"Changed forecasts before first proposal")
    check(np.array_equal(h[...,91],h[...,114]) and np.array_equal(h[...,125],h[...,135]),
          "Missing greedy or erased-trace alias")
    # All paths start at one half. The first two error traces are zero.
    max_changed = np.full(12,1598)
    max_changed[3] = 1599  # retrieval can use the first bit on the second tick
    check(np.all(a["changed"]<=max_changed) and
          np.array_equal(a["changed"]==0,h[...,125:]==h[...,129,None]),
          "Inconsistent forecast change counts")
    for w,j in np.ndindex(9,2):
        observed,matrices,short = {},{},{}
        def price(tag,row):
            check(np.array_equal(observed.setdefault(tag,row),row),"Duplicate prices disagree")
        def alias(mapping,matrix,tag):
            check(mapping.setdefault(matrix.tobytes(),tag)==tag,"Identical matrices disagree")
        if j==1:
            for matrix,tag,row in zip(a["matrices"][w],a["tags"][w],a["trace"][w],strict=True):
                price(tag,row)
                alias(matrices,matrix,tag)
        zero = np.zeros((16,16),dtype=np.int16)
        for mapping in (matrices,short):
            alias(mapping,zero,h[0,w,j,125])
        for i in range(16):
            tags = h[i,w,j]
            for tag,row in zip(tags,c[i,w,j],strict=True):
                price(tag,row)
            counts = {}
            for tag,n in zip(tags[125:],a["changed"][i,w,j],strict=True):
                check(counts.setdefault(tag,n)==n,"Alias change count drift")
            foreign = a["matrices"][w,i%8]
            shuffled = np.random.default_rng(i+1).permutation(16)
            diag = np.diag(np.diag(foreign))
            rules = (a["matrices"][w,-1],foreign,foreign[shuffled][:,shuffled],diag,
                     np.maximum(foreign,0),foreign.T,foreign-diag)
            for k,rule in zip((127,*range(129,135)),rules,strict=True):
                alias(matrices,rule,tags[k])
            alias(short,foreign,tags[136])
    grown = a["tags"][:,ROUND]
    check(np.array_equal(a["changes"]==0,grown[:,:-1]==grown[:,1:]) and
          np.all(a["changes"]<=1598),"Inconsistent historical changes")


def validate(a):
    inventory(a)
    aliases(a)


def history(doc,a):
    mats = a["matrices"][:,ROUND]
    seen = doc["history"]
    switches = np.count_nonzero(mats[:,1:]!=mats[:,:-1],axis=(2,3))
    check(switches.sum(axis=0).tolist()==seen["switches"] and
          (switches>0).sum(axis=0).tolist()==seen["rule_changes"] and
          a["changes"].sum(axis=0).tolist()==seen["changes"],"Changed historical decisions")
    references = a["costs"][0,:,1][:,[125,126,127,128]]
    acquired = a["trace"][:,ROUND]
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
    menus = {name:[i] for i,name in enumerate(LABELS)}
    menus.update(native=list(range(7)),previous=list(range(125)))
    for prefix,start in (("",0),("restricted_",6)):
        for name,extra in (("base",[]),("full",[129]),("null",[130])):
            menus[prefix+name] = [*range(start,129),*extra]
    check(screen.LABELS==LABELS and score.MENUS==menus and score.WINDOWS==WINDOWS,
          "Unexpected support menu or labels")
    sums = {name:[Fraction()]*3 for name in menus}
    chosen = {name:[] for name in menus}
    oracle = dict.fromkeys(menus,Fraction())
    selected = dict.fromkeys(("full_influence_selected","null_shuffle_matrix_selected",
                              "restricted_full_influence_selected","restricted_null_shuffle_matrix_selected"),0)
    reference = expanded = Fraction()
    improved = 0
    seeds = {name:np.empty((16,9,3)) for name in menus}
    for i,w in np.ndindex(16,9):
        support,query = c[i,w]
        prices = [[Fraction(float(x)) for x in row] for row in query]
        best = min(row[2] for row in prices[:129])
        extra = min(best,prices[129][2])
        reference += best
        expanded += extra
        improved += int(extra<best)
        for name,cols in menus.items():
            k = min(cols,key=lambda j:support[j,2])
            if len(cols)>1 and k in (129,130):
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
                    improved=improved,**selected)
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
    for label,rows in (("within",h),("causal",h),("query",h[:,:,1])):
        distinct = sum(len(set(row)) for row in rows.reshape(-1,rows.shape[-1]))
        check(doc["distinct_"+label]==distinct and doc["duplicate_"+label]==rows.size-distinct,
              "Changed duplicate count")
    for control in WINDOWS:
        delta = seeds[control]-seeds["influence"]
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


def refit(doc,a):
    """Reconstruct all 1,224 Q12 matrices from the private moment receipts."""
    signature = screen.source_id()
    check(signature==home.version(doc["files"]),"Training version drift")
    train = home.stack([screen.training(w,signature) for w in range(9)])
    check(set(train)=={"g","H"} and train["g"].shape==(9,8,256) and
          train["H"].shape==(9,8,256,256) and
          all(x.dtype==np.float64 and np.isfinite(x).all() for x in train.values()) and
          np.array_equal(screen.training_tags(train),a["training"]),"Changed training moments")
    identity = screen.arrays_digest([a["training"]])
    for w in range(9):
        row = screen.checkpoint(screen.ROOT/f"fits-{w:02}.npz",[signature,w,identity],None)
        check(set(row)=={"matrices"} and np.array_equal(row["matrices"],a["matrices"][w]),
              "Changed private fit receipt")
        for i,mask in enumerate(SUBSETS):
            check(np.array_equal(screen.fit_subset(train,w,mask),a["matrices"][w,i]),
                  "Private refit disagrees")


def verify(private=False):
    doc,a = home.audit(screen,private)
    provenance(doc,private)
    validate(a)
    history(doc,a)
    bounds(doc,a["costs"],a["hashes"])
    inherited(doc,a["hashes"])
    if private:
        refit(doc,a)
    return doc


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--private",action="store_true")
    doc = verify(parser.parse_args().private)
    print(doc["decision"],doc["pooled"]["opportunity_pct"],doc["steps_with_wake"])
