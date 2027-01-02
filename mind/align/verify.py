"""Reproduce the spent-pair decision, the stored schedules and the private raw-bit replay."""
import argparse
from math import nextafter
from judge.cycle import LOSS
from fractions import Fraction
from hashlib import sha256
import json
import multiprocessing
from pathlib import Path
import signal

import numpy as np

from compare import lock
from align import direct,screen,score
from hiring.controls import check
from hiring.run import worker_start,interrupt
from judge import extended,home
from metastep import retention
from setread import verify as prior


def same(x,y,key):
    check(np.array_equal(x,y),"Mismatch in "+key)


def refit(t,w):
    def sample(m):
        rows = [t[i,j] for i,j in np.ndindex(9,8)
                if (i!=w and (m>>j)&1) or (m==0 and w==i)]
        check(len(rows)==8*max(1,m.bit_count()),"Unequal exposure")
        return sum(rows)
    data = np.stack([sample(m) for m in screen.SUBSETS])
    return direct.fit(data),direct.fit(np.repeat(data.sum(axis=1,keepdims=True),16,axis=1))


def decision(d,c):
    check(c.shape==(16,9,2,325,3),"Unexpected joined panel")
    choices = np.asarray(d["selections"])
    gain = paid = Fraction()
    hits = 0
    menus = [(start,extra) for start in (0,6) for extra in ((),(319,),(320,))]
    for i,w in np.ndindex(16,9):
        s,q = c[i,w,:,:,2]
        paid += Fraction(float(q[0]))+5504+Fraction(51200,65536)
        best = min(Fraction(float(x)) for x in q[:319])
        diff = max(0,best-Fraction(float(q[319])))
        gain += diff
        hits += int(diff>0)
        for j,(start,extra) in enumerate(menus):
            pick = min((*range(start,319),*extra),key=s.__getitem__)
            check(pick==choices[i,w,j],"Support choice drift")
    p = d["pooled"]
    check(p["opportunity_pct"]==float(100*gain/paid) and p["gain_bits"]==float(gain) and
          p["paid_bits"]==float(paid) and hits==p["improved"] and p["causal_threshold"] is (50*gain>=paid),
          "Charged comparison drift")
    check(d["decision"]==("check_capacity" if 50*gain>=paid else "omit"),"Incorrect decision")


def aliases(a):
    c,h = a["costs"],a["hashes"]
    check(c.shape==(16,9,2,325,3) and h.shape==c.shape[:-1],"Bad comparison")
    same(c[:8,:,:,312:],c[8:,:,:,312:],"panels")
    same(h[:8,:,:,312:],h[8:,:,:,312:],"repeated forecast codes")
    same(a["changed"]==0,h[:,:,:,312:]==h[:,:,:,319,None],"alias count")
    same(a["correct"][:8],a["correct"][8:],"repeated accuracy")
    same(a["tags"][:,:8].T,h[:8,:,1,319],"Align identity")
    same(a["tags"][:,135],h[0,:,1,312],"Local identity")
    check((h[:,:,:,312:319]==h[:1,:,:,312:319]).all(),"Unexpected control dependence")
    same(a["changes"]==0,a["tags"][:,screen.ROUND[:-1]]==a["tags"][:,screen.ROUND[1:]],"change counts")
    for w in range(9):
        law_paths = {}
        for law,tag in zip(a["policy"][w],a["tags"][w],strict=True):
            check(law_paths.setdefault(law,tag)==tag,"Different outcomes for the same fit")
        for j in (0,1):
            seen = {}
            def compare(tags,prices):
                for tag,row in zip(tags.flat,prices.reshape(-1,3),strict=True):
                    same(seen.setdefault(tag,row),row,"price for identical forecasts")
            compare(h[:,w,j],c[:,w,j])
            if j:
                compare(a["tags"][w],a["trace"][w])
                compare(a["final_tags"][w],a["final_controls"][w])


def inventory(a):
    sizes = dict(costs=(16,9,2,20,3),hashes=(16,9,2,20),states=(16,9,2,3),
                 changed=(16,9,2,13),correct=(16,9,2,13,3),training=(9,8,16,20),
                 train_tag=(9,8),policy=(9,136),
                 trace=(9,136,3),tags=(9,136),changes=(9,3),rules=(9,136),
                 action_counts=(9,136,20),bounds=(9,4),
                 final_controls=(9,3,3),final_tags=(9,3),retention=(9,7,3,16),retention_tags=(9,7))
    same(sorted(sizes),sorted(a),"archive fields")
    for k,shape in sizes.items():
        x = a[k]
        same(x.shape,shape,k)
        if k.endswith(("tag","tags")) or k in ("policy","hashes","states","rules"):
            check(x.dtype==np.dtype("S64") and (np.char.str_len(x)==64).all(),"Invalid "+k)
        elif k in ("costs","trace","bounds","final_controls"):
            check(x.dtype==np.float64 and np.isfinite(x).all() and np.all(x>=0),"Invalid "+k)
        else:
            check(x.dtype==np.int64,"Invalid integer dtype for "+k)
    correct = np.diff(a["correct"],axis=-1,prepend=0)
    check(((correct>=0)&(correct<=[200,600,800])).all() and
          (a["action_counts"]>=0).all() and (a["action_counts"].sum(axis=2)==1536).all(),
          "Invalid observation count")
    check((a["training"]>=0).all() and (a["training"].sum(axis=2)<=960*3*(1<<20)).all(),
          "Training cost bounds")
    for i,j in np.ndindex(9,8):
        same(sha256(a["training"][i,j].astype("<i8").tobytes()).hexdigest().encode(),
             a["train_tag"][i,j],"training digest")
    for w in range(9):
        laws,_ = refit(a["training"],w)
        expected = [sha256(row.astype("<i8").tobytes()).hexdigest().encode() for row in laws]
        same(a["policy"][w],expected,"policy refit")
        best = a["trace"][w,:135,2].min()
        check(0 < best-a["bounds"][w,0] < .000002,"Foreign best drift")
        used = {}
        for tag,rule,path in zip(a["policy"][w],a["rules"][w],a["tags"][w],strict=True):
            check(used.setdefault(tag,rule)==rule and used.setdefault((rule,),path)==path,
                  "Changed choices or forecasts under identical conditions")


def envelopes(y,q):
    """Independent rational calculation without the primary fixed-point conversion."""
    cost = [[Fraction(float(LOSS[int(x if bit else 65536-x)])) for x in row]
            for bit,row in zip(y,q,strict=True)]
    whole = min(map(sum,zip(*cost,strict=True)))
    blocked = sum(min(map(sum,zip(*cost[i:i+16],strict=True))) for i in range(0,len(y),16))
    per_tick = sum(map(min,cost))
    norm = Fraction()
    for bit,row in zip(y,q,strict=True):
        a,b = int(row.max()),65536-int(row.min())
        code = int(Fraction(65536*a,a+b)+Fraction(1,2))
        norm += Fraction(float(LOSS[code if bit else 65536-code]))
    return [nextafter(float(v-Fraction(1,10**6)),0) for v in (whole,blocked,per_tick,norm)]


def wake(y,rule,expected):
    """Stream the 81-byte boundary using only 64 bits of history and filter state."""
    state = None
    c = direct.context(y)
    previous = y[:64].copy()
    for t in range(64,len(y)):
        if t%16 == 0:
            state = screen.engine.initial(previous)
        if t==648:
            # Restore the entire working memory from its little-endian byte image.
            raw = previous.tobytes()+state.astype("<i8").tobytes()
            previous = np.frombuffer(raw[:64],dtype="u1").copy()
            state = np.frombuffer(raw[64:],dtype="<i8").copy().reshape(1,1,3,48)
        # Reconstruct the context using only the saved history and a dummy suffix.
        group = screen.engine.context(np.pad(previous,(0,16)))[64]
        check(group==c[t],"Suffix changed context")
        p,moved = screen.engine.step(state,previous,rule[group])
        check(p==expected[t],"Mid-block restore changed forecast")
        state = screen.engine.observe(moved,previous,y[t])
        previous = np.append(previous[1:],y[t])


def private_job(job):
    name,i,j,buf = job
    y = np.unpackbits(np.frombuffer(buf,dtype=np.uint8),bitorder="big")
    sig = _SIGN if name=="train" else [_SIGN,screen.sha(_A["training"],"<i8")]
    tag = f"{name}-{i}-{j}"
    stored = screen.checkpoint(screen.ROOT/(tag+".npz"),[sig,tag,screen.sha(y,"u1")],None)
    if name=="train":
        row = screen.training(y,direct)
        for k,x in row.items():
            same(x,_A[k][i,j],k)
        count = 0
    elif name=="fragment":
        row = screen.fragment(y,*_FITS[i],bool(j),net=direct)
        count = len(y)*((136+3 if j else 9)+6+5*8)
        for k,x in row.items():
            if k=="extra":
                for m,paths in enumerate(x):
                    same(screen.tags(paths),_A["hashes"][m,i,j,312:],"new paths")
                    same(home.price(y,paths),_A["costs"][m,i,j,312:],"new prices")
                    same(np.count_nonzero(paths!=paths[:,7,None],axis=0),_A["changed"][m,i,j],"change counts")
                    same(np.array([((paths[:n]>=32768)==y[:n,None]).sum(axis=0)
                                   for n in (200,800,1600)]).T,_A["correct"][m,i,j],"accuracy")
            else:
                same(x,_A[k][i],k)
        if j:
            simulated = direct.predict(y,_FITS[i][0][:135])
            same(envelopes(y,simulated),row["bounds"],"rational bounds")
        if (i,j)==(0,0):
            wake(y,_FITS[i][0][7],row["extra"][7,:,7])
    else:
        indices = list(range(9)) if j<2 else [i]
        laws = np.concatenate([_FITS[w][0][screen.KEEP] for w in indices])
        prices = screen.retained(y,laws,direct).reshape(-1,7)
        count = len(y)*len(laws)
        row = dict(price=prices)
        for w,price in zip(indices,prices,strict=True):
            if w==i:
                slot,g = j%2,1 if j<2 else 2
            else:
                slot,g = 2*[n for n in range(9) if n!=w].index(i)+j,0
            same(price,_A["retention"][w,:,g,slot],"historical prices")
    same(sorted(row),sorted(stored),"checkpoint members")
    for k,x in row.items():
        same(stored[k],x,tag+" "+k)
    return count


def start(a,signature):
    global _A,_FITS,_SIGN
    worker_start()
    _A,_SIGN = a,signature
    _FITS = [refit(a["training"],w) for w in range(9)]


def replay(a,d):
    data,source = extended.verify_inputs(screen.OFFSETS)
    check(json.loads(json.dumps(source))==d["continuation"],"Weather input change")
    jobs = [("train",i,j,data[i][128*j:128*j+128]) for i,j in np.ndindex(9,8)]
    jobs += [("fragment",i,j,data[i][offset:offset+200])
             for i in range(9) for j,offset in enumerate(screen.OFFSETS)]
    jobs += [("retain",i,j,data[i][128*j:128*j+128]) for i,j in screen.RETAIN]
    with multiprocessing.get_context("fork").Pool(4,initializer=start,initargs=(a,home.version(d["files"]))) as pool:
        counts = pool.map(private_job,jobs,chunksize=1)
        pool.close()
        pool.join()
    check(sum(counts)==9*(185+55)*1600+1260*1024,"Incomplete replay")
    print("Verified",len(jobs),"private cells and",sum(counts),"path predictions including retention and 952 restored alignment predictions")


def audit(private=False):
    d,a = home.audit(screen,private)
    old = json.loads(Path("edits/results/summary.json").read_text())
    check(d["continuation"]==old["continuation"] and d["wake"]==old["wake"] and
          old["labels"]==list(score.PRIOR) and old["evidence"]["paths.npz"]==d["files"][str(score.ORIGINAL)],
          "Earlier provenance or costs changed")
    prior.provenance(d,private)
    check(old["files"]["setread/results/paths.npz"]==d["files"]["setread/results/paths.npz"],
          "Changed underlying Set prices")
    with np.load(score.ORIGINAL,allow_pickle=False) as orig:
        same(a["states"],orig["states"],"native states")
    inventory(a)
    a["costs"],a["hashes"] = score.expand(a["costs"],a["hashes"])
    decision(d,a["costs"])
    aliases(a)
    retention.analyze(a["retention"],a["retention_tags"],a["policy"])
    if private:
        replay(a,d)
    return d,a


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--private",action="store_true")
    if parser.parse_args().private:
        with lock():
            signal.signal(signal.SIGTERM,interrupt)
            doc,_ = audit(True)
    else:
        doc,_ = audit()
    print(doc["decision"],doc["pooled"]["opportunity_pct"],doc["history"]["capacity"]["bounds"][0])
