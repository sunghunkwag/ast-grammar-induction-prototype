"""Independent decision checks and replay of archived tree identities."""
import argparse
from fractions import Fraction
from hashlib import sha256
import re

import numpy as np

from branching import screen
from hiring.controls import check
from judge.home import audit

PREFIX = (25,100,200)
HEX = re.compile(rb"[a-f0-9]{64}")


def decode(values):
    used = set()
    def node(i,path):
        if i>=15 or not values[i]:
            return ()
        lag = int(values[i])
        check(1<=lag<=16 and lag not in path,"Invalid query lag")
        used.add(i)
        return (lag,node(2*i+1,path|{lag}),node(2*i+2,path|{lag}))
    result = node(0,set())
    check(len(used)==np.count_nonzero(values),"Unreachable question")
    return result


def _layout(a):
    dims = (16,9,2)
    expected = {
        "costs": (dims+(22,3),"<f8"), "hashes": (dims+(22,),"S64"),
        "states": (dims+(3,),"S64"), "programs": (dims+(15,15),"u1"),
        "occupancy": (dims+(15,2),"<i8"), "grown": ((9,4,3),"<f8"),
        "grown_hashes": ((9,4),"S64"), "grown_programs": ((9,4,15),"u1"),
        "changes": ((9,3),"<i8")}
    check(set(a)==set(expected),"Unknown archive fields")
    for key,(shape,dtype) in expected.items():
        arr = a[key]
        check(arr.shape==shape and arr.dtype==np.dtype(dtype),f"Bad layout {key}")
        if dtype=="S64":
            check(all(HEX.fullmatch(x) for x in arr.flat),"Invalid digest")
        if dtype=="<f8":
            delta = np.diff(arr,axis=-1,prepend=0.)
            check(np.all((delta>0)&(delta<=[3200,9600,12800])),"Bad prices")
    neutral = sha256((32768).to_bytes(2,"little")*1600).hexdigest().encode()
    check(np.all(a["hashes"][...,6]==neutral) and
          np.all(a["costs"][...,6,:]==8*np.asarray(PREFIX)),"Neutral changed")
    check(np.all((a["changes"]>=0)&(a["changes"]<=1600)) and
          np.array_equal(a["changes"]==0,a["grown_hashes"][:,:-1]==a["grown_hashes"][:,1:]),
          "Bad history differences")


def _programs(a):
    programs = a["programs"]
    p = programs[:,:,1]
    check(np.array_equal(programs[:,:,0,:13],p[:,:,:13]),"Changed programs after support")
    check(np.array_equal(programs[:,:,0,[5,7]],programs[:,:,0,13:15]),"Support fit mismatch")
    check(np.all(p[:8,:,8:11]==p[8:,:,8:11]),"Repeated donors differ")
    check(np.all(programs[:,:,:,list(range(8))+[12,13,14]]==
                 programs[:1,:,:,list(range(8))+[12,13,14]]),"Seed-dependent local programs")
    for j in range(5):
        suffix = np.zeros(15,dtype=np.uint8)
        for lag in range(1,j+1):
            suffix[2**(lag-1)-1:2**lag-1] = lag
        check(np.all(p[:,:,j]==suffix),"Changed suffix")
    for i in range(16):
        mapping = np.r_[0,np.random.Generator(np.random.PCG64(i+1)).permutation(np.arange(1,17))]
        check(np.array_equal(mapping[p[i,:,10]],p[i,:,11]),"Incorrect permutation")
    occupied,peak = a["occupancy"][...,0],a["occupancy"][...,1]
    check(np.all((occupied>=1)&(occupied<=1+np.count_nonzero(programs,axis=-1))&
                 (peak*occupied>=1600)&(peak+occupied<=1601)),"Invalid occupancy")
    for w in range(9):
        for phase in range(2):
            forecasts,prices,visits = {},{},{}
            def check_price(tree,h,c):
                decode(tree)
                check(forecasts.setdefault(tree.tobytes(),h)==h,"Same tree changed forecast")
                check(np.array_equal(prices.setdefault(h,c),c),"Repeated trajectory price changed")
            for i in range(16):
                key = i,w,phase
                for j,tree in enumerate(programs[key]):
                    check_price(tree,a["hashes"][key][7+j],a["costs"][key][7+j])
                    occupancy = a["occupancy"][key][j]
                    check(np.array_equal(visits.setdefault(tree.tobytes(),occupancy),occupancy),
                          "Occupancy changed for same tree")
                    if j in (5,8,13):
                        for d in range(4):
                            level = tree[2**d-1:2**(d+1)-1]
                            check(np.all(level==level[0]),"Fixed set not constant across branches")
            if phase:
                for j,t in enumerate(a["grown_programs"][w]):
                    check_price(t,a["grown_hashes"][w,j],a["grown"][w,j])
                    check(a["grown"][w,j,-1]>=a["costs"][0,w,1,21,-1],"History beats optimum")


def _decision(doc,c):
    menus = {prefix+key:tuple(range(n))+extra for prefix,n in (("",15),("restricted_",12))
             for key,extra in (("base",()),("full",(17,)),("null",(18,)))}
    chosen = {k:[Fraction() for _ in PREFIX] for k in menus}
    charge = 5504+Fraction(51200,65536)
    paid = gain = isolated = Fraction()
    for support,query in c.reshape(144,2,22,3):
        last = [Fraction(float(x)) for x in query[:,-1]]
        paid += last[0]+charge
        gain += min(*last[:7],last[20])-min(*last[:7],last[21])
        isolated += last[20]-last[21]
        for key,options in menus.items():
            pick = min(options,key=lambda j:support[j,-1])
            for i,value in enumerate(query[pick]):
                chosen[key][i] += Fraction(float(value))
    check(doc["decision"]==("implement" if 50*gain>=paid else "omit"),"Changed gate")
    expected = dict(gain_bits=gain,paid_bits=paid,opportunity_pct=100*gain/paid,
                    isolated_bits=isolated,isolated_pct=100*isolated/paid)
    for key,values in chosen.items():
        for n,x in zip(PREFIX,values,strict=True):
            expected[f"{key}_bpb{n}"] = x/(n*144)
    check(all(abs(float(x)-doc["pooled"][k])<=1e-8 for k,x in expected.items()),
          "Incorrect charge or support selection")


def verify(private=False):
    doc,a = audit(screen,private)
    _layout(a)
    _programs(a)
    _decision(doc,a["costs"])
    return doc


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--private",action="store_true")
    d = verify(parser.parse_args().private)
    print(d["decision"],d["pooled"]["opportunity_pct"],d["steps_with_wake"])
