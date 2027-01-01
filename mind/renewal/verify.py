"""Recheck the renewal decision and public trajectory consistency.

A public audit cannot reconstruct a hidden suffix, the fitted prior, or the
full set of segment prices. Those require an independent replay.
"""
import argparse
from fractions import Fraction
from hashlib import sha256
import re

import numpy as np

from hiring.controls import check
from judge.home import audit
from renewal import screen


_VISITS = (16,9,2)
_LAYOUT = {
    "costs": (_VISITS+(40,3), "<f8"),
    "hashes": (_VISITS+(40,), "S64"),
    "states": (_VISITS+(3,), "S64"),
    "rates": (_VISITS+(3,), "S64"),
    "resets": (_VISITS+(13,), "<i8"),
    "schedules": (_VISITS+(13,), "S64"),
    "grown": ((9,4,3), "<f8"),
    "grown_hashes": ((9,4), "S64"),
    "grown_resets": ((9,4), "<i8"),
    "switches": ((9,3), "<i8"),
}
_HEX = re.compile(rb"[a-f0-9]{64}")
_PREFIX = (25,100,200)


def _layout(a):
    check(set(a)==set(_LAYOUT), "Unexpected archive inventory")
    for k,(shape,dtype) in _LAYOUT.items():
        z = a[k]
        check(z.shape==shape and z.dtype==np.dtype(dtype),f"Bad {k} layout")
        if dtype=="S64":
            check(all(_HEX.fullmatch(x) for x in z.flat),f"Bad digest in {k}")
        elif dtype=="<f8":
            delta = np.diff(z,axis=-1,prepend=0.)
            check(np.all((delta>0)&(delta<=[3200,9600,12800])),f"Invalid prices in {k}")
        else:
            check(np.all((0<=z)&(z<=99)),f"Invalid count in {k}")
    neutral = sha256((32768).to_bytes(2,"little")*1600).hexdigest().encode()
    check(np.all(a["hashes"][...,6]==neutral) and
          np.all(a["costs"][...,6,:]==8*np.array(_PREFIX)), "Neutral forecast changed")
    rates = a["rates"]
    check(np.array_equal(rates[:,:,0],rates[:,:,1]),"Support and query priors differ")
    check(np.array_equal(rates[:8,...,0],rates[8:,...,0]),"Repeated donor panel changed")
    check(np.all(rates[...,2]==rates[:1,...,2]),"Historical destination prior changed")
    left,right = a["grown_resets"][:,:-1],a["grown_resets"][:,1:]
    d = a["switches"]
    check(np.all((abs(left-right)<=d) & (d<=left+right) & (d<=198-left-right) &
                 ((left+right-d)%2==0)), "Impossible number of changed boundaries")
    check(np.all((d>0) | (a["grown_hashes"][:,:-1]==a["grown_hashes"][:,1:])),
          "Unchanged decisions changed the prediction")


def _schedules(a):
    counts = a["resets"]
    masks = a["schedules"]
    known = {}
    for s in range(16):
        block = np.arange(1,100)
        expected = [block==0,block>0,block%4==0,block%16==0,
                    np.random.Generator(np.random.PCG64(s+1)).random(99)<.125]
        for i,z in enumerate(expected):
            label = sha256(z.astype("u1").tobytes()).hexdigest().encode()
            check(np.all(masks[s,...,i]==label) and np.all(counts[s,...,i]==z.sum()),
                  "Changed fixed or constant-hazard schedule")
    for label,n in zip(masks.flat,counts.flat,strict=True):
        check(known.setdefault(label,n)==n, "Same reset schedule has different counts")
    for n,j in ((0,0),(99,1)):
        check(np.all(masks[counts==n]==masks[0,0,0,j]),"Invalid extremal schedule")

    for w in range(9):
        for phase in (0,1):
            prices,by_schedule,by_prior,optima,native = {},{},{},{},{}
            for s in range(16):
                key = (s,w,phase)
                costs,hashes = a["costs"][key],a["hashes"][key]
                for trace,slots in ((0,slice(0,4)),(2,slice(4,6))):
                    packet = (trace,a["states"][key][trace])
                    columns = tuple(hashes[slots])
                    check(native.setdefault(packet,columns)==columns,
                          "Repeated native packet changed its selected slots")
                for path,loss in zip(hashes,costs,strict=True):
                    check(np.array_equal(prices.setdefault(path,loss),loss),
                          "Same wire predictions have different prices")
                initial,shuffled,local = a["rates"][key]
                for rule,prior in ((5,None),(6,initial),(7,initial),(8,shuffled),(9,local)):
                    which = ("fixed" if rule==7 else "adaptive",prior)
                    value = (masks[key][rule],hashes[7+3*rule])
                    check(by_prior.setdefault(which,value)==value,
                          "Repeated prior changed the standalone trajectory")
                for mix,baseline in enumerate((None,hashes[1],hashes[5])):
                    best = 37+mix
                    check(costs[best,2]<=min(costs[7+mix:37:3,2]),
                          "Causal endpoint beats its own hindsight optimum")
                    pair = (masks[key][10+mix],hashes[best])
                    check(optima.setdefault(baseline,pair)==pair,"Repeated optimum changed")
                    for rule in range(11):
                        path = hashes[7+3*rule+mix]
                        schedule = masks[key][rule if rule<10 else 10+mix]
                        check(by_schedule.setdefault((schedule,baseline),path)==path,
                              "Repeated schedule and offset changed forecasts")
            if phase==1:
                for path,loss in zip(a["grown_hashes"][w],a["grown"][w],strict=True):
                    check(np.array_equal(prices.setdefault(path,loss),loss),
                          "Growing path has inconsistent prices")
                    check(loss[2]>=a["costs"][0,w,1,37,2],
                          "A growing schedule beats its own hindsight optimum")


def _decision(doc,costs):
    # Scalar arithmetic on the recorded binary64 prices. The optimistic bound
    # and the feasible expanded menu deliberately use different columns.
    base = tuple(range(25))
    menus = dict(base=base,full=base+(25,26,27),null=base+(31,32,33))
    charge = 5504+Fraction(51200,65536)
    raw = ref = bound = Fraction()
    seen = improved = 0
    chosen = {key:[Fraction() for _ in _PREFIX] for key in menus}
    extra = dict(full=0,null=0)
    for support,query in costs.reshape(-1,2,40,3):
        seen += 1
        raw += Fraction(float(query[0,2]))
        best = min(query[j,2] for j in base)
        hindsight = min(best,*query[37:,2])
        ref += Fraction(float(best))
        bound += Fraction(float(hindsight))
        improved += int(hindsight<best)
        for key,ids in menus.items():
            winner = min(ids,key=lambda j:support[j,2])
            if key in extra:
                extra[key] += int(winner>=25)
            for k,x in enumerate(query[winner]):
                chosen[key][k] += Fraction(float(x))
    paid = raw + seen*charge
    gain = ref-bound
    check(seen==144 and doc["decision"]==("implement" if 50*gain>=paid else "omit"),
          "Incorrect implementation decision")
    totals = dict(pool_bits=raw,paid_bits=paid,ref_bits=ref,oracle_bits=bound,
                  gain_bits=gain,opportunity_pct=100*gain/paid,raw_opportunity_pct=100*gain/raw,
                  improved=improved,full_adapt_selected=extra["full"],null_shuffle_selected=extra["null"])
    for key,values in chosen.items():
        for n,loss in zip(_PREFIX,values,strict=True):
            totals[f"{key}_bpb{n}"] = loss/(n*seen)
    for other in ("base","null"):
        totals[f"forward_full_vs_{other}_pct"] = 100*(chosen[other][-1]-chosen["full"][-1])/paid
    check(all(abs(float(v)-doc["pooled"][k])<=1e-8 for k,v in totals.items()),
          "Incorrect charged totals or support choices")


def verify(private=False):
    doc,a = audit(screen,private)
    _layout(a)
    _schedules(a)
    _decision(doc,a["costs"])
    return doc


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--private",action="store_true",help="Also verify local seed and donor receipts")
    result = verify(parser.parse_args().private)
    print(result["decision"],result["pooled"]["opportunity_pct"],result["steps_with_wake"])
