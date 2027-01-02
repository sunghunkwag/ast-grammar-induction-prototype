"""Audit the recurrent update policies, training subsets and paired charges."""
import argparse
from fractions import Fraction
from hashlib import sha256
import json
from pathlib import Path
import re

import numpy as np

from metastep import controls,score,screen
from hiring.controls import check
from judge import extended,home
from featurefit import verify as prior
from worlds import continuation

LABELS = prior.LABELS+("local_step","replay_step","online_step","step","scrambled_step","mean_step",
          "memoryless_step","plain_step","truncated_step","erase_step","no_momentum_step",
          "no_surprise_step","fixed_step")
WINDOWS = ("feature","random_feature","replay_feature","ridge",*LABELS[255:258],*LABELS[259:])
SUBSETS = (*[2**i for i in range(8)],*[i for i in range(1,256) if i.bit_count()%2==0],0)
ROUND = [SUBSETS.index(m) for m in (3,15,63,255)]


def provenance(doc,private):
    info = doc["continuation"]
    source = info["source"]
    check(info["exact_snapshot"] and extended.START==11625 and screen.OFFSETS==(17225,17425)
          and info["logical"]==[17225,17425,17625] and info["weather"]==[5600,5800,6000]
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
    layout = dict(costs=(v+(268,3),"<f8"),hashes=(v+(268,),"S64"),states=(v+(3,),"S64"),
                  changed=(v+(13,),"<i8"),training=((9,8,5,8),"<i2"),learning=((9,8,5,5),"<f8"),
                  final_mean=((9,3),"<f8"),final_mean_tags=((9,),"S64"),
                  policy=((9,136),"S64"),replay_tags=((9,2,2,6),"S64"),
                  member_tags=((9,9,16),"S64"),support_member_tags=((9,8,16),"S64"),
                  switches=((9,3),"<i8"),trace=((9,136,3),"<f8"),tags=((9,136),"S64"),
                  changes=((9,3),"<i8"))
    check(screen.SUBSETS==SUBSETS and screen.ROUND==ROUND,"Unexpected subsets")
    check(set(a)==set(layout),"Archive members changed")
    for key,(shape,dtype) in layout.items():
        x = a[key]
        check(x.shape==shape and x.dtype==np.dtype(dtype),f"Malformed {key}")
        if dtype=="S64":
            check(all(re.fullmatch(rb"[0-9a-f]{64}",s) for s in x.flat),f"Invalid {key} digest")
        elif key=="training":
            check((x>=-8192).all() and (x<=8192).all(),"Unbounded matrix")
        else:
            check(np.isfinite(x).all() and (x>=0).all(),f"Invalid {key}")
    check(np.allclose(a["learning"][:,:,:1,0],a["learning"][:,:,[0,2,4],0],atol=1e-12,rtol=0)
          and np.allclose(a["learning"][:,:,1,0],a["learning"][:,:,3,0],atol=1e-12,rtol=0)
          and (a["learning"][:,:,0,0]<=a["learning"][:,:,1,0]+1e-12).all(),
          "Different initialization or exposure")
    for key in ("trace","costs","final_mean"):
        delta = np.diff(a[key],axis=-1,prepend=0.)
        check(((delta>0)&(delta<=[3200,9600,12800])).all(),"Invalid prefix prices")
    neutral = sha256((32768).to_bytes(2,"little")*1600).hexdigest().encode()
    check(np.all(a["hashes"][...,6]==neutral) and np.all(a["costs"][...,6,:]==[200,800,1600])
          and np.all(a["hashes"][...,252]==neutral),"Changed neutral forecast")


def inherited(doc,h):
    prior.inherited(doc,h)
    folder = Path("featurefit/results")
    receipt = json.loads((folder/"summary.json").read_text())
    check(doc["files"][str(folder/"paths.npz")]==receipt["evidence"]["paths.npz"],
          "Changed Feature archive")
    old = controls.archived()
    with np.load(folder/"paths.npz",allow_pickle=False) as f:
        for w in range(9):
            check(np.array_equal(old[0][w],prior.refits(f,w)),"Changed previous policy")


def aliases(a):
    c,h = a["costs"],a["hashes"]
    fixed = [*range(6,31),32,33,*range(35,43),*range(44,49),*range(51,55),57,
             *range(62,70),72,*range(76,84),86,*range(90,96),98,*range(103,107),109,*range(114,118),120,*range(125,129),135,137,138,139,147,148,149,156,157,158,159,160,166,167,168,169,170,179,180,181,182,190,191,192,193,194,202,203,204,205,206,215,216,217,218,219,228,229,230,231,232,242,243,244,245,252,254,255,256,257,267]
    paired = [31,34,43,49,50,55,58,59,60,61,70,73,74,75,84,87,88,89,96,99,100,101,102,107,*range(110,114),118,*range(121,125),129,*range(131,135),136,140,141,143,144,145,146,150,151,153,154,155,161,163,164,165,*range(171,178),183,*range(185,190),*range(195,202),*range(207,215),*range(220,228),*range(233,242),*range(246,252),253,*range(258,267)]
    check(np.all(h[...,fixed]==h[:1,...,fixed]) and
          np.array_equal(h[:8,...,paired],h[8:,...,paired]),"Unexpected dependence on seed")
    check(np.all(h[...,11,None]==h[...,[14,35,51,64]]) and
          np.array_equal(h[...,14:22],h[...,29:21:-1]),"Changed inherited phase forecasts")
    check(np.all(c[...,66:77,0]==c[...,66,None,0]),"Changed forecasts before first proposal")
    check(np.array_equal(h[...,91],h[...,114]) and np.array_equal(h[...,125],h[...,135]),
          "Missing greedy or erased-trace alias")
    check(np.array_equal(h[...,6],h[...,156]),"Uniform distribution drift")
    check(np.all(a["changed"]<=1598) and
          np.array_equal(a["changed"]==0,h[...,255:]==h[...,258,None]),
          "Inconsistent forecast change counts")
    check(np.array_equal(a["tags"][:,-1],h[0,:,1,255]) and
          np.array_equal(a["tags"][:,np.arange(16)%8].T,h[:,:,1,258]),"Archived fit mismatch")
    for w,j in np.ndindex(9,2):
        observed,policies = {},{}
        def price(tag,row):
            check(np.array_equal(observed.setdefault(tag,row),row),"Duplicate prices disagree")
        if j==1:
            price(a["final_mean_tags"][w],a["final_mean"][w])
            for key,tag,row in zip(a["policy"][w],a["tags"][w],a["trace"][w],strict=True):
                price(tag,row)
                check(policies.setdefault(key,tag)==tag,"Identical fitted counts disagree")
        for i in range(16):
            tags = h[i,w,j]
            for tag,row in zip(tags,c[i,w,j],strict=True):
                price(tag,row)
            counts = {}
            for tag,n in zip(tags[255:],a["changed"][i,w,j],strict=True):
                check(counts.setdefault(tag,n)==n,"Alias change count drift")
    check(np.array_equal(h[...,267],h[...,243]),"Fixed forecast drift")
    grown = a["tags"][:,ROUND]
    check(np.array_equal(a["changes"]==0,grown[:,:-1]==grown[:,1:]) and
          np.all(a["changes"]<=1598),"Inconsistent historical changes")


def validate(a):
    inventory(a)
    aliases(a)


def refits(a,w):
    from metastep.direct import average
    x = a["training"]
    def one(mask,kind):
        rows = [x[i,j,kind] for i in range(9) for j in range(8)
                if ((i!=w and (mask>>j)&1) or (mask==0 and i==w))]
        check(len(rows)==8*max(1,mask.bit_count()),"Wrong volume")
        return average(np.stack(rows))
    models = [one(m,0) for m in SUBSETS]
    check(np.array_equal([sha256(m.astype("<i2").tobytes()).hexdigest().encode() for m in models],
                         a["policy"][w]),"Different historical policy")
    return np.stack(models+[one(m,k) for k in range(1,5) for m in SUBSETS[:8]]+[one(255,1)])


def history(doc,a):
    seen = doc["history"]
    mats = np.stack([refits(a,w)[ROUND] for w in range(9)])
    switches = np.count_nonzero(mats[:,1:]!=mats[:,:-1],axis=2)
    check(np.array_equal(switches,a["switches"]) and switches.sum(axis=0).tolist()==seen["switches"] and
          (switches>0).sum(axis=0).tolist()==seen["rule_changes"] and
          a["changes"].sum(axis=0).tolist()==seen["changes"],"Changed historical decisions")
    references = a["costs"][:,:,1,[243,267,255,256,257]].mean(axis=0)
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
    menus.update(native=list(range(7)),previous=list(range(255)))
    for prefix,start in (("",0),("restricted_",6)):
        for name,extra in (("base",[]),("full",[258]),("null",[259])):
            menus[prefix+name] = [*range(start,258),*extra]
    check(screen.LABELS==LABELS and score.MENUS==menus and score.WINDOWS==WINDOWS,
          "Unexpected support menu or labels")
    sums = {name:[Fraction()]*3 for name in menus}
    chosen = {name:[] for name in menus}
    oracle = dict.fromkeys(menus,Fraction())
    selected = dict.fromkeys(("full_step_selected","null_scrambled_step_selected",
                              "restricted_full_step_selected","restricted_null_scrambled_step_selected"),0)
    reference = expanded = Fraction()
    improved = 0
    seeds = {name:np.empty((16,9,3)) for name in menus}
    for i,w in np.ndindex(16,9):
        support,query = c[i,w]
        prices = [[Fraction(float(x)) for x in row] for row in query]
        best = min(row[2] for row in prices[:258])
        extra = min(best,prices[258][2])
        reference += best
        expanded += extra
        improved += int(extra<best)
        for name,cols in menus.items():
            k = min(cols,key=lambda j:support[j,2])
            if len(cols)>1 and k in (258,259):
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
        delta = seeds[control]-seeds["step"]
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
    from metastep import direct
    y,maps,losses = job
    drift = []
    for i in range(5):
        m,v = direct.fit(y,kind=i)
        check(np.array_equal(m,maps[i]),"Historical map drift")
        drift.append(np.abs(v-losses[i]).max())
    check(max(drift)<1e-10,"Training objective drift")
    return float(max(drift))


def refit(doc,a):
    import multiprocessing
    jobs = []
    signature = screen.source_id()
    check(signature==home.version(doc["files"]),"Training version drift")
    identity = screen.arrays_digest([a["training"]])
    for w,buf in enumerate(extended.supplied()):
        saved = screen.training(w,signature)
        check(set(saved)=={"training","learning"} and
              all(np.array_equal(saved[k],a[k][w]) for k in saved),"Changed historical receipt")
        for i in range(8):
            y = screen.bits(buf[128*i:128*(i+1)])
            jobs.append((y,saved["training"][i],saved["learning"][i]))
        row = screen.checkpoint(screen.ROOT/f"fits-{w:02}.npz",[signature,w,identity],None)
        check(set(row)=={"laws"} and np.array_equal(row["laws"],refits(a,w)),"Private refit disagrees")
        for j,offset in enumerate(screen.OFFSETS):
            y = screen.bits(buf[offset:offset+200])
            key = [signature,w,j,identity,screen.sha(y,"u1")]
            stored = screen.checkpoint(screen.ROOT/f"fragment-{w:02}-{j}.npz",key,None)
            for i,q in enumerate(stored["extra"]):
                check(np.array_equal(screen.tags(q),a["hashes"][i,w,j,255:]),"Fragment drift")
            check(np.array_equal(stored["replay_tags"],a["replay_tags"][w,j]),"Replay tag drift")
    with multiprocessing.get_context("fork").Pool(3) as pool:
        errors = pool.map(historical_check,jobs,chunksize=1)
        pool.close()
        pool.join()
    print("Verified historical segments",len(errors),"maximum error",max(errors))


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
