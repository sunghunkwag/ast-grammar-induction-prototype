"""Recompute registered gates, support choices and fitted loss intervals."""
import argparse
from fractions import Fraction
from hashlib import sha256
from math import log2
import re

import numpy as np

from automata import screen
from hiring.controls import check
from judge.home import audit


def inventory(a):
    visits = (16,9,2)
    layout = dict(costs=(visits+(37,3),"<f8"),hashes=(visits+(37,),"S64"),
                  states=(visits+(3,),"S64"),priors=(visits+(3,4),"S64"),
                  bounds=(visits+(3,3),"<f8"),first=(visits+(3,),"<i8"),
                  grown=((9,2,3,4,3),"<f8"),grown_hashes=((9,2,3,4),"S64"),
                  changes=((9,3,3),"<i8"),movement=((9,3,3),"<f8"),fit_stats=((3,6,4),"<i8"))
    check(set(a)==set(layout),"Unexpected archive inventory")
    for k,(shape,dtype) in layout.items():
        z = a[k]
        check(z.shape==shape and z.dtype==np.dtype(dtype),f"Invalid {k} layout")
        if dtype=="S64":
            check(all(re.fullmatch(rb"[0-9a-f]{64}",v) for v in z.flat),f"Bad {k} digest")
        else:
            check(np.all(np.isfinite(z)&(z>=0)),f"Invalid {k} number")
    flat = a["fit_stats"]
    count = np.array([72,72,9,54,18,36])
    iterations = count*[16,16,16,16,128,16]
    factor = np.array([513,5,513,513,513,513])*[16,16,16,16,128,16]
    check(np.all(flat[...,0]==count) and np.all(flat[...,2]==iterations) and
          np.array_equal(flat[:,0,1],flat[:,1,1]) and np.all(flat[...,3]==flat[...,1]*factor),
          "EM work mismatch")
    depth = np.array(screen.DEPTHS)
    check(np.all((a["first"]>0)&(a["first"]<=2**depth)),"Invalid first observations")
    for field in ("first","bounds"):
        check(np.all(a[field]==a[field][:1]),"Seed-dependent private fit")
    p = a["priors"]
    check(np.all(p[:,:,0]==p[:,:,1]) and np.all(p[...,2]==p[:1,...,2])
          and np.all(p[:8,...,[0,3]]==p[8:,...,[0,3]]),"Repeated fit drift")
    h = a["hashes"]
    independent = [6,*range(7,19),*range(25,28),*range(34,37)]
    shared = [*range(19,22),*range(28,34)]
    check(np.all(h[...,independent]==h[:1,...,independent]) and
          np.array_equal(h[:8,...,shared],h[8:,...,shared]),"Repeated path drift")
    neutral = sha256((32768).to_bytes(2,"little")*1600).hexdigest().encode()
    check(np.all(h[...,6]==neutral) and np.all(a["costs"][...,6,:]==[200,800,1600]),
          "Neutral prediction changed")
    changes = a["changes"]
    growing = a["grown_hashes"][:,1]
    check(np.all((changes<=1599)&(a["movement"]<=2+1e-12)) and
          np.array_equal(changes==0,growing[:,:,1:]==growing[:,:,:-1]) and
          np.all((a["movement"]>0)|(changes==0)),"Bad history movement")
    increment = np.diff(a["grown"],axis=-1,prepend=0.)
    check(np.all((increment>0)&(increment<=[3200,9600,12800])),"Changed history prices")
    for w in range(9):
        for j in range(2):
            prices,trajectories = {},{}
            for i in range(16):
                for label,row in zip(h[i,w,j],a["costs"][i,w,j],strict=True):
                    check(np.array_equal(prices.setdefault(label,row),row),"Duplicate price changed")
                for d in range(3):
                    for model,start in enumerate((19,22,25,31)):
                        key = d,p[i,w,j,d,model]
                        v = h[i,w,j,start+d]
                        check(trajectories.setdefault(key,v)==v,"Recurrent posterior drift")
            for label,row in zip(a["grown_hashes"][w,j].flat,a["grown"][w,j].reshape(-1,3),strict=True):
                check(np.array_equal(prices.setdefault(label,row),row),"Growing price drift")


def check_bound(d,a):
    loss,gap,allow = a["bounds"].transpose(4,0,1,2,3)
    check(np.allclose(allow,1600*log2(1+1/(131072*.125)),rtol=0,atol=1e-11),
          "Wrong wire allowance")
    c = a["costs"][...,-1]
    check(np.all(np.abs(loss-c[...,34:37])<=allow+1e-7),"Unrounded price disagrees")
    floor = np.maximum(0,loss-gap-allow)
    for start in (13,19,22,25,31,34):
        check(np.all(c[...,start:start+3]>=floor-1e-7),"Another static prior beats tangent")
    check(np.all(a["grown"][...,-1]>=floor[0,...,None]-1e-7),"Growing fit beats tangent")
    paid = d["pooled"]["paid_bits"]
    total = sum(max(0.,min(row[:19])-min(f)) for row,f in
                zip(c[:,:,1].reshape(-1,37),floor[:,:,1].reshape(-1,3),strict=True))
    check(abs(100*total/paid-d["history"]["upper_pct"])<1e-9 and
          d["history"]["upper_pct"]+1e-8>=d["pooled"]["opportunity_pct"],
          "Incorrect numerical upper estimate")


def check_gate(doc,costs):
    menus = {prefix+k:tuple(range(first,19))+addition
             for prefix,first in (("",0),("restricted_",6))
             for k,addition in (("base",()),("full",(19,20,21)),("null",(22,23,24)))}
    chosen = {k:[Fraction() for _ in range(3)] for k in menus}
    raw = original = expanded = Fraction()
    for s,q in costs.reshape(144,2,37,3):
        end = [Fraction(float(x)) for x in q[:,-1]]
        raw += end[0]
        original += min(end[:19])
        expanded += min(end[:22]+end[34:])
        for k,ids in menus.items():
            best = min(ids,key=lambda i:s[i,2])
            for i,x in enumerate(q[best]):
                chosen[k][i] += Fraction(float(x))
    paid = raw+144*(5504+Fraction(51200,65536))
    gain = original-expanded
    check(doc["decision"]==("implement" if 50*gain>=paid else "omit"),"Decision changed")
    expected = dict(pool_bits=raw,paid_bits=paid,gain_bits=gain,ref_bits=original,
                    oracle_bits=expanded,opportunity_pct=100*gain/paid)
    for k,row in chosen.items():
        for value,n in zip(row,(25,100,200),strict=True):
            expected[f"{k}_bpb{n}"] = value/(144*n)
    check(all(abs(doc["pooled"][k]-float(value))<1e-8 for k,value in expected.items()),
          "Gate or support decision mismatch")


def verify(private=False):
    doc,a = audit(screen,private)
    inventory(a)
    check_bound(doc,a)
    check_gate(doc,a["costs"])
    return doc


if __name__=="__main__":
    args = argparse.ArgumentParser(description=__doc__)
    args.add_argument("--private",action="store_true")
    doc = verify(args.parse_args().private)
    print(doc["decision"],doc["pooled"]["opportunity_pct"],doc["history"]["upper_pct"])
