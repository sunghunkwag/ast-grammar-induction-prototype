"""Audit the recursive ridge forecasts, training subsets and paired charges."""
import argparse
from fractions import Fraction
from hashlib import sha256
import json
from pathlib import Path
import re

import numpy as np

from ridge import controls,score,screen
from hiring.controls import check
from judge import extended,home
from partial import verify as prior
from worlds import continuation

LABELS = prior.LABELS+("isotropic_ridge","online_ridge","local_ridge","uniform_ridge",
                       "ridge","displaced_ridge","diagonal_ridge","no_prefix_ridge","no_past_ridge",
                       "no_products_ridge","shared_ridge","no_second_ridge","no_shrinkage_ridge")
WINDOWS = ("partial","analogy","neutral_gaps","nearest",*LABELS[229:233],*LABELS[234:])
SUBSETS = (*[2**i for i in range(8)],*[i for i in range(1,256) if i.bit_count()%2==0],0)
ROUND = [SUBSETS.index(m) for m in (3,15,63,255)]


def provenance(doc,private):
    info = doc["continuation"]
    source = info["source"]
    check(extended.START==11625 and screen.OFFSETS==(16425,16625)
          and info["logical"]==[16425,16625,16825] and info["weather"]==[4800,5000,5200]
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
    layout = dict(costs=(v+(242,3),"<f8"),hashes=(v+(242,),"S64"),states=(v+(3,),"S64"),
                  changed=(v+(13,),"<i8"),training=((9,8,152,17),"<i8"),
                  final_shared=((9,3),"<f8"),final_shared_tags=((9,),"S64"),
                  policy=((9,136),"S64"),growing=((9,4,3),"<f8"),
                  growing_tags=((9,4),"S64"),member_tags=((9,9,16),"S64"),
                  support_member_tags=((9,8,16),"S64"),
                  switches=((9,3),"<i8"),trace=((9,136,3),"<f8"),tags=((9,136),"S64"),
                  changes=((9,3),"<i8"))
    check(screen.SUBSETS==SUBSETS and screen.ROUND==ROUND,"Unexpected training subsets")
    check(set(a)==set(layout),"Archive members changed")
    for key,(shape,dtype) in layout.items():
        x = a[key]
        check(x.shape==shape and x.dtype==np.dtype(dtype),f"Malformed {key}")
        if dtype=="S64":
            check(all(re.fullmatch(rb"[0-9a-f]{64}",s) for s in x.flat),f"Invalid {key} digest")
        else:
            check(np.isfinite(x).all() and np.all(x>=0),f"Invalid {key}")
    n = np.concatenate([np.bincount(np.arange(256,1024)%w,minlength=w) for w in range(2,18)])
    check((a["training"]>0).all() and np.all(a["training"]<=n[:,None]*7*(1<<20)),
          "Invalid training prices")
    for key in ("trace","costs","growing","final_shared"):
        delta = np.diff(a[key],axis=-1,prepend=0.)
        check(((delta>0)&(delta<=[3200,9600,12800])).all(),"Invalid prefix prices")
    neutral = sha256((32768).to_bytes(2,"little")*1600).hexdigest().encode()
    check(np.all(a["hashes"][...,6]==neutral) and np.all(a["costs"][...,6,:]==[200,800,1600]),
          "Changed neutral forecast")


def inherited(doc,h):
    prior.inherited(doc,h)
    folder = Path("partial/results")
    receipt = json.loads((folder/"summary.json").read_text())
    check(doc["files"][str(folder/"paths.npz")]==receipt["evidence"]["paths.npz"],
          "Changed partial archive")
    old = controls.archived()
    with np.load(folder/"paths.npz",allow_pickle=False) as f:
        tags = f["policy"][:,[*range(8),-1]]
    for models,expected in zip(old[0],tags,strict=True):
        check(np.array_equal([sha256(m.tobytes()).hexdigest().encode() for m in models[:9]],expected),
              "Changed partial model")


def aliases(a):
    c,h = a["costs"],a["hashes"]
    fixed = [*range(6,31),32,33,*range(35,43),*range(44,49),*range(51,55),57,
             *range(62,70),72,*range(76,84),86,*range(90,96),98,*range(103,107),109,*range(114,118),120,*range(125,129),135,137,138,139,147,148,149,156,157,158,159,160,166,167,168,169,170,179,180,181,182,190,191,192,193,194,202,203,204,205,206,215,216,217,218,219,228,229,230,231,232]
    paired = [31,34,43,49,50,55,58,59,60,61,70,73,74,75,84,87,88,89,96,99,100,101,102,107,*range(110,114),118,*range(121,125),129,*range(131,135),136,140,141,143,144,145,146,150,151,153,154,155,161,163,164,165,*range(171,178),183,*range(185,190),*range(195,202),*range(207,215),*range(220,228),*range(233,242)]
    check(np.all(h[...,fixed]==h[:1,...,fixed]) and
          np.array_equal(h[:8,...,paired],h[8:,...,paired]),"Unexpected dependence on seed")
    check(np.all(h[...,11,None]==h[...,[14,35,51,64]]) and
          np.array_equal(h[...,14:22],h[...,29:21:-1]),"Changed inherited phase forecasts")
    check(np.all(c[...,66:77,0]==c[...,66,None,0]),"Changed forecasts before first proposal")
    check(np.array_equal(h[...,91],h[...,114]) and np.array_equal(h[...,125],h[...,135]),
          "Missing greedy or erased-trace alias")
    check(np.array_equal(h[...,6],h[...,156]),"Uniform distribution drift")
    check(np.all(a["changed"]<=1598) and
          np.array_equal(a["changed"]==0,h[...,229:]==h[...,233,None]),
          "Inconsistent forecast change counts")
    check(np.array_equal(a["tags"][:,-1],h[0,:,1,231]) and
          np.array_equal(a["tags"][:,np.arange(16)%8].T,h[:,:,1,233]),"Archived fit mismatch")
    for w,j in np.ndindex(9,2):
        observed,policies = {},{}
        def price(tag,row):
            check(np.array_equal(observed.setdefault(tag,row),row),"Duplicate prices disagree")
        if j==1:
            price(a["final_shared_tags"][w],a["final_shared"][w])
            for key,tag,row in zip(a["policy"][w],a["tags"][w],a["trace"][w],strict=True):
                price(tag,row)
                check(policies.setdefault(key,tag)==tag,"Identical fitted counts disagree")
            for tag,row in zip(a["growing_tags"][w],a["growing"][w],strict=True):
                price(tag,row)
        for i in range(16):
            tags = h[i,w,j]
            for tag,row in zip(tags,c[i,w,j],strict=True):
                price(tag,row)
            counts = {}
            for tag,n in zip(tags[229:],a["changed"][i,w,j],strict=True):
                check(counts.setdefault(tag,n)==n,"Alias change count drift")
    grown = a["tags"][:,ROUND]
    check(np.array_equal(a["changes"]==0,grown[:,:-1]==grown[:,1:]) and
          np.all(a["changes"]<=1598),"Inconsistent historical changes")


def validate(a):
    inventory(a)
    aliases(a)


def estimate(totals,volume,omit=None):
    """Reconstruct each penalized action from summed historical prices."""
    data = totals.astype(np.int64)
    penalty = np.full(152,volume*(1<<20),dtype=np.int64)
    if omit=="position":
        first = 0
        for w in range(2,18):
            data[first:first+w] = data[first:first+w].sum(axis=0)
            penalty[first:first+w] *= w
            first += w
    else:
        check(omit is None,"Unknown pooling rule")
    choice = np.zeros(152,dtype=np.uint8)
    best = data[:,0]
    for k in range(1,17):
        cost = data[:,k]+penalty
        choice[cost<best] = k
        best = np.minimum(best,cost)
    return choice


def refits(a,w):
    data = a["training"].astype(np.int64)
    donor = data.sum(axis=0)-data[w]
    tables = []
    for m in SUBSETS:
        raw = donor[[j for j in range(8) if m>>j&1]].sum(axis=0) if m else data[w].sum(axis=0)
        tables.append(estimate(raw,max(1,m.bit_count())))
    tags = [sha256(m.tobytes()).hexdigest().encode() for m in tables]
    check(np.array_equal(tags,a["policy"][w]),"Subset price table mismatch")
    grown = [estimate(donor[:n].sum(axis=0),1) for n in (2,4,6,8)]
    reduced = [estimate(row,1,"position") for row in donor]
    return np.stack(tables+grown+reduced+[estimate(donor.sum(axis=0),8,"position")])


def history(doc,a):
    seen = doc["history"]
    mats = np.stack([refits(a,w)[ROUND] for w in range(9)])
    switches = np.count_nonzero(mats[:,1:]!=mats[:,:-1],axis=2)
    check(np.array_equal(switches,a["switches"]) and switches.sum(axis=0).tolist()==seen["switches"] and
          (switches>0).sum(axis=0).tolist()==seen["rule_changes"] and
          a["changes"].sum(axis=0).tolist()==seen["changes"],"Changed historical decisions")
    references = a["costs"][:,:,1,229:233].mean(axis=0)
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
    menus.update(native=list(range(7)),previous=list(range(229)))
    for prefix,start in (("",0),("restricted_",6)):
        for name,extra in (("base",[]),("full",[233]),("null",[234])):
            menus[prefix+name] = [*range(start,233),*extra]
    check(screen.LABELS==LABELS and score.MENUS==menus and score.WINDOWS==WINDOWS,
          "Unexpected support menu or labels")
    sums = {name:[Fraction()]*3 for name in menus}
    chosen = {name:[] for name in menus}
    oracle = dict.fromkeys(menus,Fraction())
    selected = dict.fromkeys(("full_ridge_selected","null_displaced_ridge_selected",
                              "restricted_full_ridge_selected","restricted_null_displaced_ridge_selected"),0)
    reference = expanded = Fraction()
    improved = 0
    seeds = {name:np.empty((16,9,3)) for name in menus}
    for i,w in np.ndindex(16,9):
        support,query = c[i,w]
        prices = [[Fraction(float(x)) for x in row] for row in query]
        best = min(row[2] for row in prices[:233])
        extra = min(best,prices[233][2])
        reference += best
        expanded += extra
        improved += int(extra<best)
        for name,cols in menus.items():
            k = min(cols,key=lambda j:support[j,2])
            if len(cols)>1 and k in (233,234):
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
        delta = seeds[control]-seeds["ridge"]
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


def historical_check(job):
    from ridge import direct
    from judge import ridge
    y,costs = job
    q,m = direct.normal(y)
    codes,means = ridge.normal(y)
    drift = float(np.abs(m-means).max())
    check(drift<1.e-8 and np.array_equal(q,codes),"Historical forecast drift")
    check(np.array_equal(direct.counts(y,bank=q),costs),"Historical price drift")
    return drift


def refit(doc,a):
    import multiprocessing
    jobs = []
    signature = screen.source_id()
    check(signature==home.version(doc["files"]),"Training version drift")
    identity = screen.arrays_digest([a["training"]])
    for w,buf in enumerate(extended.supplied()):
        saved = screen.training(w,signature)["counts"]
        check(np.array_equal(saved,a["training"][w]),"Changed historical receipt")
        for i in range(8):
            y = screen.bits(buf[128*i:128*(i+1)])
            jobs.append((y,saved[i]))
        row = screen.checkpoint(screen.ROOT/f"fits-{w:02}.npz",[signature,w,identity],None)
        check(set(row)=={"laws"} and np.array_equal(row["laws"],refits(a,w)),
              "Private refit disagrees")


    with multiprocessing.get_context("fork").Pool(3) as pool:
        errors = pool.map(historical_check,jobs,chunksize=1)
        pool.close()
        pool.join()
    print("Verified historical segments",len(errors),"maximum error",max(errors))


def replay_inputs(a):
    with np.load("partial/results/paths.npz",allow_pickle=False) as old:
        check(np.array_equal(old["states"],a["states"]) and
              np.array_equal(old["hashes"],a["hashes"][...,:229]) and
              np.array_equal(old["costs"],a["costs"][...,:229,:]),"Changed previous questions or predictions")
    check(17**17*513**4800<2**(83+9*4800),"Mixture limit drift")
    check(Fraction(83002,1000)*100/(5504+Fraction(51200,65536))<Fraction(1508,1000),
          "Fixed charge drift")
    query = a["costs"][:,:,1,:,2]
    check(np.all(query[:,:,232]-query[:,:,233]<83.002),"Observed price breaks mixture limit")


def verify(private=False):
    doc,a = home.audit(screen,private)
    provenance(doc,private)
    validate(a)
    replay_inputs(a)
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
