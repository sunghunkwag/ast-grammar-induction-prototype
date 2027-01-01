"""Recompute the opportunity and validate switching controls from compact evidence."""
import argparse
from fractions import Fraction

import numpy as np

from hiring.controls import check
from judge.home import audit
from phrases.verify import check_gate,inventory
from interleave import screen


def validate(a):
    v = (16,9,2)
    inventory(a,dict(costs=(v+(87,3),"<f8"),hashes=(v+(87,),"S64"),states=(v+(3,),"S64"),
                     weights=(v+(4,25),"<f8"),grown=((9,4,3),"<f8"),grown_hashes=((9,4),"S64"),
                     changes=((9,3),"<i8"),training=((9,8,2,25),"<f8"),
                     removed=((9,2,2,8,3),"<f8"),removed_hashes=((9,2,2,8),"S64")))
    h = a["hashes"]
    fixed = [*range(7,21,2),25,33,*range(35,87,2)]
    check(np.all(h[...,fixed]==h[:1,...,fixed]),"Seed-dependent private path")
    recurring = [21,27,29,31]
    check(np.array_equal(h[:8,...,recurring],h[8:,...,recurring]),"Donor panel mismatch")
    check(np.array_equal(h[...,15:17],h[...,35:37]),"No-switch path mismatch")
    parts = np.diff(a["removed"],axis=-1,prepend=0.)
    check(np.all((parts>0)&(parts<=[3200,9600,12800])),"Invalid exclusion costs")
    for w in range(9):
        for j in range(2):
            seen = dict(zip(h[0,w,j,7::2],a["costs"][0,w,j,7::2]))
            for tag,row in zip(a["removed_hashes"][w,j].flat,a["removed"][w,j].reshape(-1,3),strict=True):
                check(np.array_equal(seen.setdefault(tag,row),row),"Removal price drift")
        for i in range(16):
            p = screen.fit((a["training"],None),w,i+1)
            check(np.all(a["weights"][i,w]==p),"Prior mismatch")
            k = 35+2*int(p[0].argmax())
            check(np.array_equal(h[i,w,:,29:31],h[i,w,:,k:k+2]),"Changed hard choice")


def bounds(d,c):
    check_gate(d,c,range(21),[21,22,27,28,*range(35,85)],[6,*range(7,21,2)],[21,22],[23,24])
    for b in range(2):
        inside = np.array([*range(11,31,2),*range(35,85,2)])+b
        check(np.all(c[...,85+b,:]<=c[...,inside,:].min(axis=-2)),"Endpoint bound violated")
    query = c[:,:,1,:,-1].reshape(144,87)
    paid = 144*(5504+Fraction(51200,65536))+sum(map(Fraction,query[:,0].tolist()))
    gain = sum(max(0,Fraction(float(min(row[:21])))-Fraction(float(min(row[85:]))))
               for row in query)
    check(abs(float(100*gain/paid)-d["pooled"]["bit_pct"])<1e-10,"Changed bit bound")


def verify(private=False):
    doc,a = audit(screen,private)
    validate(a)
    bounds(doc,a["costs"])
    return doc


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--private",action="store_true")
    d = verify(parser.parse_args().private)
    print(d["decision"],d["pooled"]["opportunity_pct"],d["pooled"]["bit_pct"])
