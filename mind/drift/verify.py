"""Audit the uncertainty dynamics, training subsets and paired charges."""
import argparse
from fractions import Fraction
from hashlib import sha256
import json
from pathlib import Path
import re

import numpy as np

from drift import controls,score,screen,direct,envelope
from compare import lock
from metastep import retention
from hiring.controls import check
from judge import extended,home
from metastep import verify as prior
from worlds import continuation

LABELS = prior.LABELS+("local_drift","replay_drift","online_drift","grid_drift","center_drift",
                       "drift","scramble_drift","constant_drift","static_drift","fixed_drift",
                       "scalar_drift","diagonal_drift","point_drift","error_drift","isotropic_drift","reverse_drift")
WINDOWS = ("step","local_step","replay_feature","ridge",*LABELS[268:273],*LABELS[274:])
SUBSETS = (*[2**i for i in range(8)],*[i for i in range(1,256) if i.bit_count()%2==0],0)
ROUND = [SUBSETS.index(m) for m in (3,15,63,255)]


def provenance(doc,private):
    info = doc["continuation"]
    source = info["source"]
    check(info["exact_snapshot"] and extended.START==11625 and screen.OFFSETS==(17625,17825)
          and info["logical"]==[17625,17825,18025] and info["weather"]==[6000,6200,6400]
          and info["years"]==list(range(2016,2026)),"Changed continuation offsets")
    check(info["historical"]==list(continuation.MONTHS) and info["stream"]==list(continuation.STREAM)
          and len(source)==2 and type(source[0]) is int and source[0]>=continuation.MONTHS[0]
          and re.fullmatch("[0-9a-f]{64}",source[1])
          and info["exact_snapshot"] is (tuple(source)==continuation.SNAPSHOT),"Weather provenance drift")
    if private:
        _,verified = extended.verify_inputs(screen.OFFSETS)
        check(json.loads(json.dumps(verified))==info,"Private weather provenance changed")


def inherited(doc,h):
    prior.inherited(doc,h)
    folder = Path("metastep/results")
    receipt = json.loads((folder/"summary.json").read_text())
    check(doc["files"][str(folder/"paths.npz")]==receipt["evidence"]["paths.npz"],
          "Changed MetaStep archive")
    old = controls.archived()
    with np.load(folder/"paths.npz",allow_pickle=False) as f:
        for w in range(9):
            check(np.array_equal(old[0][w],prior.refits(f,w)),"Changed previous policy")


def bounds(doc,c,h):
    """Choose by support alone. Charge whole-query opportunity as exact fractions."""
    menus = {name:[i] for i,name in enumerate(LABELS)}
    menus.update(native=list(range(7)),previous=list(range(268)))
    for prefix,start in (("",0),("restricted_",6)):
        for name,extra in (("base",[]),("full",[273]),("null",[274])):
            menus[prefix+name] = [*range(start,273),*extra]
    check(screen.LABELS==LABELS and score.MENUS==menus and score.WINDOWS==WINDOWS,
          "Unexpected support menu or labels")
    sums = {name:[Fraction()]*3 for name in menus}
    chosen = {name:[] for name in menus}
    oracle = dict.fromkeys(menus,Fraction())
    selected = dict.fromkeys(("full_drift_selected","null_scramble_drift_selected",
                              "restricted_full_drift_selected","restricted_null_scramble_drift_selected"),0)
    reference = expanded = Fraction()
    improved = 0
    seeds = {name:np.empty((16,9,3)) for name in menus}
    for i,w in np.ndindex(16,9):
        support,query = c[i,w]
        prices = [[Fraction(float(x)) for x in row] for row in query]
        best = min(row[2] for row in prices[:273])
        extra = min(best,prices[273][2])
        reference += best
        expanded += extra
        improved += int(extra<best)
        for name,cols in menus.items():
            k = min(cols,key=lambda j:support[j,2])
            if len(cols)>1 and k in (273,274):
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
        delta = seeds[control]-seeds["drift"]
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


def refits(a,w):
    def one(mask):
        rows = [a["training"][i,j] for i,j in np.ndindex(9,8)
                if (i!=w and mask>>j&1) or (not mask and i==w)]
        check(len(rows)==8*max(1,mask.bit_count()),"Different exposure")
        return np.floor(np.mean(rows,axis=0)+.5).astype(np.int16)
    return np.stack([one(m) for m in SUBSETS])


def inventory(a):
    v = (16,9,2)
    layout = dict(costs=(v+(284,3),"<f8"),hashes=(v+(284,),"S64"),states=(v+(3,),"S64"),
                  correct=(v+(16,3),"<i8"),changed=(v+(16,),"<i8"),training=((9,8,3),"<i2"),
                  historical_correct=((9,8,3),"<i8"),learning=((9,8,3),"<f8"),
                  grid_loss=((9,8,27),"<f8"),policy=((9,136),"S64"),tags=((9,136),"S64"),
                  trace=((9,136,3),"<f8"),changes=((9,3),"<i8"),online_tag=((9,2),"S64"),
                  retention=((9,7,3,16),"<i8"),retention_tags=((9,7),"S64"),
                  final_controls=((9,3,3),"<f8"),final_tags=((9,3),"S64"),envelope=((9,3,8),"<f8"),
                  member_tags=((9,9,16),"S64"),support_member_tags=((9,8,16),"S64"))
    check(screen.SUBSETS==SUBSETS and screen.ROUND==ROUND and set(a)==set(layout),"Archive layout")
    for key,(shape,dtype) in layout.items():
        x = a[key]
        check(x.shape==shape and x.dtype==np.dtype(dtype),f"Malformed {key}")
        if dtype=="S64":
            check(all(re.fullmatch(rb"[0-9a-f]{64}",s) for s in x.flat),f"Malformed {key} digest")
        elif key!="training":
            check(np.isfinite(x).all() and (x>=0).all(),f"Invalid {key}")
    for key in ("trace","costs","final_controls"):
        diff = np.diff(a[key],axis=-1,prepend=0.)
        check(((diff>0)&(diff<=[3200,9600,12800])).all(),"Bad cumulative prices")
    diff = np.diff(a["correct"],axis=-1,prepend=0)
    check(((diff>=0)&(diff<=[200,600,800])).all() and
          np.all(a["historical_correct"]<=1024),"Invalid correct counts")
    check(np.array_equal(direct.estimate(a["grid_loss"]),a["training"]) and
          np.array_equal(a["grid_loss"][:,:,13],a["learning"][:,:,0]) and
          np.all(a["grid_loss"]>0) and np.all(a["learning"]>0),"Training drift")


def aliases(a):
    c,h = a["costs"],a["hashes"]
    check(np.all(h[...,268:273]==h[:1,...,268:273]) and np.array_equal(h[:8,...,273:],h[8:,...,273:])
          and np.array_equal(a["correct"][:8],a["correct"][8:]),"Seed pairing drift")
    check(np.all(c[...,6,:]==[200,800,1600]) and np.array_equal(h[...,243],h[...,267]),
          "Inherited neutral or fixed path drift")
    check(np.array_equal(a["changed"]==0,h[...,268:]==h[...,273,None])
          and np.all(a["changed"]<=1598),"Changed path count drift")
    check(np.array_equal(a["tags"][:,-1],h[0,:,1,268]) and
          np.array_equal(a["tags"][:,np.arange(16)%8].T,h[:,:,1,273]) and
          np.array_equal(a["trace"][:,-1],c[0,:,1,268]) and
          np.array_equal(a["trace"][:,np.arange(16)%8].transpose(1,0,2),c[:,:,1,273]),"Panel drift")
    for w in range(9):
        expected = [sha256(m.astype("<i2").tobytes()).hexdigest().encode() for m in refits(a,w)]
        check(np.array_equal(expected,a["policy"][w]),"Different historical policy")
        by_law = {}
        for law,tag in zip(expected,a["tags"][w],strict=True):
            check(by_law.setdefault(law,tag)==tag,"Identical parameters, different forecasts")
        for j in (0,1):
            seen = {}
            def price(tag,row):
                check(np.array_equal(seen.setdefault(tag,row),row),"Duplicate price drift")
            for tag,row in zip(h[:,w,j].flat,c[:,w,j].reshape(-1,3),strict=True):
                price(tag,row)
            if j:
                for field,values in (("tags","trace"),("final_tags","final_controls")):
                    for tag,row in zip(a[field][w],a[values][w],strict=True):
                        price(tag,row)
    check(np.array_equal(a["changes"]==0,a["tags"][:,ROUND[:-1]]==a["tags"][:,ROUND[1:]]) and np.all(a["changes"]<=1598),"Round changes")


def private_cells(doc,a):
    signature = home.version(doc["files"])
    identity = screen.arrays_digest([a["training"]])
    data = extended.supplied()
    for w,buf in enumerate(data):
        def cell(name,key):
            return screen.checkpoint(screen.ROOT/(name+".npz"),key,None)
        key = [signature,w,identity]
        train = cell(f"train-{w:02}",[signature,w,screen.sha(np.frombuffer(buf[:1024],dtype="u1"),"u1")])
        check(set(train)=={"training","grid_loss","learning","historical_correct"} and
              all(np.array_equal(x,a[k][w]) for k,x in train.items()),"Training cell drift")
        check(np.array_equal(cell(f"fits-{w:02}",key)["laws"],refits(a,w)),"Fit cell drift")
        check(np.array_equal(cell(f"retention-{w:02}",key)["retention"],a["retention"][w]),
              "Retention cell drift")
        for j,start in enumerate(screen.OFFSETS):
            y = screen.bits(buf[start:start+200])
            stored = cell(f"fragment-{w:02}-{j}",key+[j,screen.sha(y,"u1")])
            for i,q in enumerate(stored["extra"]):
                check(np.array_equal(screen.tags(q),a["hashes"][i,w,j,268:]),"Fragment drift")


def audit(private=False):
    doc,a = home.audit(screen,private)
    provenance(doc,private)
    inventory(a)
    aliases(a)
    bounds(doc,a["costs"],a["hashes"])
    inherited(doc,a["hashes"])
    envelope.validate(a,a)
    retention.analyze(a["retention"],a["retention_tags"],a["policy"])
    if private:
        from drift import replay
        private_cells(doc,a)
        replay.run(a)
    return doc,a


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--private",action="store_true")
    if parser.parse_args().private:
        with lock():
            receipt,_ = audit(True)
    else:
        receipt,_ = audit()
    print(receipt["decision"],receipt["pooled"]["opportunity_pct"],receipt["steps_with_wake"])
