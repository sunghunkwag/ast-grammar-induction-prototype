"""Audit the public pooling archive and the implementation decision.

Table digests and aggregate occupancies cannot establish per-tick causal timing
or reconstruct the support losses for every lag of the growing rule.
"""
import argparse
from fractions import Fraction
from hashlib import sha256
import re

import numpy as np

from hiring.controls import check
from judge.home import audit
from pooling import screen


_VISITS = (16,9,2)
_LAYOUT = {
    "costs": (_VISITS+(183,3), "<f8"),
    "hashes": (_VISITS+(183,), "S64"),
    "states": (_VISITS+(3,), "S64"),
    "rules": (_VISITS+(3,64), "u1"),
    "occupancy": (_VISITS+(64,), "<i8"),
    "optima": (_VISITS+(16,), "S64"),
    "usage": (_VISITS+(4,5), "<i8"),
    "grown": ((9,4,3), "<f8"),
    "grown_hashes": ((9,4), "S64"),
    "grown_rules": ((9,4,64), "u1"),
    "lags": ((9,), "<i8"),
    "changes": ((9,3), "<i8"),
}
_HEX = re.compile(rb"[a-f0-9]{64}")
_PREFIX = (25,100,200)


def _layout(a):
    check(set(a)==set(_LAYOUT),"Unexpected archive inventory")
    for key,(shape,dtype) in _LAYOUT.items():
        z = a[key]
        check(z.shape==shape and z.dtype==np.dtype(dtype),f"Bad {key} layout")
        if dtype=="S64":
            check(all(_HEX.fullmatch(v) for v in z.flat),f"Invalid {key} digest")
        elif dtype=="<f8":
            increment = np.diff(z,axis=-1,prepend=0.)
            check(np.all((increment>0)&(increment<=[3200,9600,12800])),f"Invalid {key} cost")
        elif dtype=="u1":
            check(np.all(z<=4),"Invalid table action")
    neutral = sha256((32768).to_bytes(2,"little")*1600).hexdigest().encode()
    check(np.all(a["hashes"][...,6]==neutral) and
          np.all(a["costs"][...,6,:]==8*np.array(_PREFIX)),"Changed neutral path")


def _tables(a):
    rules = a["rules"]
    check(np.array_equal(rules[:,:,0],rules[:,:,1]),"Different support and query tables")
    check(np.array_equal(rules[:8,...,0,:],rules[8:,...,0,:]),"Changed donor panel")
    check(np.all(rules[...,2,:]==rules[:1,...,2,:]),"Changed destination table")
    for seed,bank in enumerate(rules,1):
        permutation = np.random.Generator(np.random.PCG64(seed)).permutation(64)
        check(np.array_equal(bank[...,1,:],bank[...,0,:][...,permutation]),"Wrong shuffle")
    n,usage = a["occupancy"],a["usage"]
    for counts in (n,usage):
        check(np.all((counts>=0)&(counts<=12800)) and np.all(counts.sum(axis=-1)==12800),
              "Invalid visit totals")
    check(np.all(n==n[:1]) and np.all(usage[...,0,:]==usage[:1,...,0,:]),
          "Private events changed across seeds")
    # On the first tick neither member has appeared. Every lag uses the same
    # active count bin on every tick. Two empty members cannot disagree.
    check(np.all(n[...,0]>=8) and np.all(n[...,1:4]==0) and np.all(usage[...,0,0]>=8)
          and np.all(n.reshape(*_VISITS,4,16).sum(axis=-1)%8==0),"Invalid private evidence")
    for action in range(5):
        expected = ((rules==action)*n[...,None,:]).sum(axis=-1)
        check(np.array_equal(expected,usage[...,1:,action]),"Usage disagrees with fitted table")

    changes,lags = a["changes"],a["lags"]
    check(np.all((lags>=1)&(lags<=8)) and np.all((changes>=0)&(changes<=1599)),
          "Invalid growing lag or change count")
    check(np.array_equal(changes==0,a["grown_hashes"][:,1:]==a["grown_hashes"][:,:-1]),
          "Changed wire count contradicts digest")
    tables = a["grown_rules"]
    # An unseen partner always gives m=p, even when the decision changes.
    informative = (np.arange(64)//4)%4!=0
    changed = (tables[:,1:]!=tables[:,:-1]) & informative
    check(np.all(changes<=(changed*n[0,:,1,None,:]).sum(axis=-1)),
          "More forecast changes than visits to altered cells")


def _paths(a):
    constants = np.repeat(np.arange(5,dtype=np.uint8)[:,None],64,axis=1)
    for w in range(9):
        for phase in range(2):
            prices,programs,optima,native = {},{},{},{}
            active = (a["occupancy"][0,w,phase]>0)&((np.arange(64)//4)%4!=0)

            def check_cost(h,c):
                check(np.array_equal(prices.setdefault(h,c),c),"Identical forecasts differ in cost")

            def check_table(table,lag,offset,h):
                key = table[active].tobytes(),lag,offset
                check(programs.setdefault(key,h)==h,"Identical table inputs changed forecasts")

            for s in range(16):
                idx = s,w,phase
                c,h = a["costs"][idx],a["hashes"][idx]
                for path,loss in zip(h,c,strict=True):
                    check_cost(path,loss)
                for trace,slots in ((0,slice(0,4)),(2,slice(4,6))):
                    packet = (trace,a["states"][idx][trace])
                    columns = tuple(h[slots])
                    check(native.setdefault(packet,columns)==columns,"Repeated packet changed")
                fixed = np.concatenate((constants,a["rules"][idx]))
                for first,offset in ((0,None),(8,h[1])):
                    check(np.all(h[7+first:15+first]==h[7+first]),"Separate rate depends on lag")
                    for lag in range(8):
                        j = first+lag
                        for group,table in zip((0,1,2,3,4,7,8,9),fixed,strict=True):
                            k = 7+group*16+j
                            check_table(table,lag,offset,h[k])
                            check(c[167+j,2]<=c[k,2],"Fixed rule beats optimum")
                        for group in (5,6):
                            path = h[7+group*16+j]
                            key = group,lag,offset
                            check(programs.setdefault(key,path)==path,"Repeated control drift")
                        result = a["optima"][idx][j],h[167+j]
                        check(optima.setdefault((lag,offset),result)==result,"Changed optimum")
            if phase==1:
                lag = a["lags"][w]-1
                for g,table in enumerate(a["grown_rules"][w]):
                    digest,loss = a["grown_hashes"][w,g],a["grown"][w,g]
                    check_cost(digest,loss)
                    check_table(table,lag,None,digest)
                    check(loss[2]>=a["costs"][0,w,1,167+lag,2],"Growing path beats optimum")


def _decision(doc,costs):
    # Construct both menus independently of the scoring module. No query
    # entry may influence the choice of index for the three query prefixes.
    menus = {}
    for prefix,width,original in (("",16,range(7)),("restricted_",8,(6,))):
        base = tuple(original)+tuple(7+16*g+j for g in range(7) for j in range(width))
        menus[prefix+"base"] = base
        menus[prefix+"full"] = base+tuple(range(119,119+width))
        menus[prefix+"null"] = base+tuple(range(135,135+width))
    chosen = {key:[Fraction() for _ in _PREFIX] for key in menus}
    additions = {key:0 for key in menus}
    raw = ref = bound = Fraction()
    improved = 0
    for support,query in costs.reshape(144,2,183,3):
        raw += Fraction(float(query[0,2]))
        reference = min(query[:119,2])
        best = min(reference,min(query[167:183,2]))
        ref += Fraction(float(reference))
        bound += Fraction(float(best))
        improved += int(best<reference)
        for name,ids in menus.items():
            pick = min(ids,key=lambda k:support[k,2])
            additions[name] += int(pick>=119)
            for j,x in enumerate(query[pick]):
                chosen[name][j] += Fraction(float(x))
    paid = raw + 144*(5504+Fraction(51200,65536))
    gain = ref-bound
    check(doc["decision"]==("implement" if 50*gain>=paid else "omit"),"Wrong 2% decision")
    totals = dict(pool_bits=raw,paid_bits=paid,ref_bits=ref,oracle_bits=bound,gain_bits=gain,
                  opportunity_pct=100*gain/paid,raw_opportunity_pct=100*gain/raw,improved=improved)
    for key,values in chosen.items():
        for n,v in zip(_PREFIX,values,strict=True):
            totals[f"{key}_bpb{n}"] = v/(144*n)
    for prefix in ("","restricted_"):
        full = prefix+"full"
        totals[full+"_adapt_selected"] = additions[full]
        totals[prefix+"null_shuffle_selected"] = additions[prefix+"null"]
        for other in (prefix+"base",prefix+"null"):
            totals[f"forward_{full}_vs_{other}_pct"] = 100*(chosen[other][-1]-chosen[full][-1])/paid
    check(all(abs(float(value)-doc["pooled"][k])<=1e-8 for k,value in totals.items()),
          "Changed gate arithmetic or support selection")


def verify(private=False):
    doc,a = audit(screen,private)
    _layout(a)
    _tables(a)
    _paths(a)
    _decision(doc,a["costs"])
    return doc


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--private",action="store_true",help="Also check local donor and seed receipts")
    result = verify(parser.parse_args().private)
    print(result["decision"],result["pooled"]["opportunity_pct"],result["steps_with_wake"])
