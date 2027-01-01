"""Offline validation of the exact home decision and exclusion of future choices."""
import argparse
from fractions import Fraction
from hashlib import sha256
import re

import numpy as np

from hiring.controls import check
from judge.home import audit
from phrases import screen


def check_gate(doc,c,ref,expand,restricted,add,shuffle):
    """Independent fractional comparison over explicit, complete wire paths."""
    menus = {prefix+k:list(start)+extra for prefix,start,no_mix in
             (("",ref,False),("restricted_",restricted,True))
             for k,extra in (("base",[]),("full",add[:1] if no_mix else add),
                             ("null",shuffle[:1] if no_mix else shuffle))}
    sums = {name:[Fraction()]*3 for name in menus}
    original = reference = expanded = Fraction()
    for support,query in c.reshape(144,2,c.shape[3],3):
        prices = [Fraction(float(v)) for v in query[:,2]]
        original += prices[0]
        best = min(prices[k] for k in ref)
        reference += best
        expanded += min(best,min(prices[k] for k in expand))
        for name,choices in menus.items():
            chosen = min(choices,key=lambda k:support[k,2])
            for j,x in enumerate(query[chosen]):
                sums[name][j] += Fraction(float(x))
    paid = original+144*(5504+Fraction(51200,65536))
    gain = reference-expanded
    decision = "implement" if 50*gain>=paid else "omit"
    check(doc["decision"]==decision,"Changed gate")
    expected = dict(pool_bits=original,paid_bits=paid,ref_bits=reference,
                    oracle_bits=expanded,gain_bits=gain,opportunity_pct=100*gain/paid)
    for name,prices in sums.items():
        for n,x in zip((25,100,200),prices,strict=True):
            expected[f"{name}_bpb{n}"] = x/(144*n)
    check(all(abs(doc["pooled"][k]-float(v))<1e-8 for k,v in expected.items()),
          "Independent decision or forward selection mismatch")


def inventory(a,layout):
    check(set(layout)==set(a),"Archive members changed")
    for name,(shape,dtype) in layout.items():
        x = a[name]
        check(x.shape==shape and x.dtype==np.dtype(dtype),f"Malformed {name}")
        if dtype=="S64":
            check(all(re.fullmatch(rb"[0-9a-f]{64}",s) for s in x.flat),"Bad digest")
        else:
            check(np.all(np.isfinite(x)&(x>=0)),f"Invalid {name}")
    neutral = sha256((32768).to_bytes(2,"little")*1600).hexdigest().encode()
    h = a["hashes"]
    check(np.all(h[...,6]==neutral) and np.all(a["costs"][...,6,:]==[200,800,1600]),
          "Changed neutral prices")
    check(np.array_equal(a["changes"]==0,a["grown_hashes"][:,1:]==a["grown_hashes"][:,:-1])
          and np.all(a["changes"]<=1600),"Inconsistent history")
    parts = np.diff(a["grown"],axis=-1,prepend=0.)
    check(np.all((parts>0)&(parts<=[3200,9600,12800])),"Invalid history prices")
    for w in range(9):
        for j in range(2):
            tags = {}
            for digest,price in zip(h[:,w,j].flat,a["costs"][:,w,j].reshape(-1,3),strict=True):
                check(np.array_equal(tags.setdefault(digest,price),price),"Duplicate prices disagree")
            if j==1:
                for digest,price in zip(a["grown_hashes"][w],a["grown"][w],strict=True):
                    check(np.array_equal(tags.setdefault(digest,price),price),"History path drift")


def validate(a):
    v = (16,9,2)
    inventory(a,dict(costs=(v+(169,3),"<f8"),hashes=(v+(169,),"S64"),
                     states=(v+(3,),"S64"),weights=(v+(3,64),"<f8"),
                     grown=((9,4,3),"<f8"),grown_hashes=((9,4),"S64"),
                     changes=((9,3),"<i8"),training=((9,8,64),"<f8"),
                     stats=((9,2,64,6),"<i8")))
    h = a["hashes"]
    fixed = [*range(7,27,2),31,*range(41,169,2)]
    check(np.all(h[...,fixed]==h[:1,...,fixed]),"Seed-dependent standalone paths")
    repeated = [27,33,35,37,39]
    check(np.array_equal(h[:8,...,repeated],h[8:,...,repeated]),"Same-panel drift")
    for j,mask in enumerate((0,63,60,48)):
        check(np.array_equal(h[...,15+2*j:17+2*j],h[...,41+2*mask:43+2*mask]),"Wrong fixed mask")
    for i in range(16):
        for w in range(9):
            rows = screen.fit((a["training"],None),w,i+1)
            check(np.all(a["weights"][i,w]==rows),"Changed prior")
            offset = 41+2*int(rows[0].argmax())
            check(np.array_equal(h[i,w,:,35:37],h[i,w,:,offset:offset+2]),"Changed hard path")
    stored,used,ticks,completed,longest,aligned = a["stats"].transpose(3,0,1,2)
    check(np.all(stored<=128) and np.all(used<=stored) and np.all(used<=ticks)
          and np.all(ticks<1600) and np.all((completed>0)&(completed<=1600))
          and np.all((longest>0)&(longest<=12)) and np.all(aligned<=200) and
          np.all(aligned<=completed),"Invalid parser usage")
    check(np.all(a["stats"][:,:,0]==[0,0,0,1600,1,200]),"No-admission parse changed")


def verify(private=False):
    doc,a = audit(screen,private)
    validate(a)
    check_gate(doc,a["costs"],range(27),[27,28,33,34,*range(41,169)],
               [6,*range(7,27,2)],[27,28],[29,30])
    return doc


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--private",action="store_true")
    d = verify(parser.parse_args().private)
    print(d["decision"],d["pooled"]["opportunity_pct"],d["steps_with_wake"])
