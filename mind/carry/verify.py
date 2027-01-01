"""Audit the carry grid, donor exclusion and distinct forward and hindsight menus."""
import argparse
from fractions import Fraction
import json
from pathlib import Path

import numpy as np

from carry import screen
from hiring.controls import check
from judge.home import audit
from phrases.verify import inventory


UNIT = 1 << 49
# Expand each of four input-pair decisions to both incoming states.
SMALL = tuple(sum(3<<(2*k) for k in range(4) if j&(1<<k)) for j in range(16))
SUB,ADD = 178,232
CONTROLS = sorted((*SMALL,SUB,ADD))


def votes(rows):
    """Reconstruct the prior by normalizing every historical segment separately."""
    delta = rows-rows.min(axis=1,keepdims=True)
    mass = np.exp2(-delta.astype(float)/UNIT)
    normalized = mass/mass.sum(axis=1,keepdims=True)
    return normalized.mean(axis=0)*(31/32)+1/(32*rows.shape[1])


def provenance(a):
    training = a["training"]
    for w in range(9):
        other = [i for i in range(9) if i!=w]
        local = votes(training[w,:,0])
        for i in range(16):
            panel = training[other,i%8]
            f = votes(panel[:,0])
            shuffle = np.random.Generator(np.random.PCG64(i+1)).permutation(f)
            expected = np.stack((f,shuffle,local,votes(panel[:,1])))
            small = votes(panel[:,0,:][:,SMALL])
            check(np.all(a["weights"][i,w]==expected) and np.all(a["small"][i,w]==small),
                  "Donor, permutation or restricted refit mismatch")
        growing = screen.growth(training,w)
        for g in range(4):
            rows = training[other,:2*(g+1),0].reshape(-1,256)
            check(np.array_equal(growing[g],votes(rows)),"Growing panel mismatch")


def grid(a):
    """Exact sums identify each retrospective choice independently of rounded totals."""
    check(tuple(screen.CONTROLS)==tuple(CONTROLS) and screen.MEMORYLESS==SMALL and
          (screen.SUB,screen.ADD)==(SUB,ADD),"Unexpected transition rules")
    for name,n in (("training",1024),("program",1600),("grid",1600)):
        x = a[name]
        check(np.all((x>0)&(x<=n*16*UNIT)),"Invalid whole-path grid price")

    for w in range(9):
        for j in range(2):
            fixed = a["grid"][w,j]
            prog = a["program"][w,j]
            def cheapest(rules):
                return min((int(fixed[p,k]),p,k) for p in rules for k in range(32))
            control,p,k = cheapest(CONTROLS)
            full,r,t = cheapest(range(256))
            best,m = min((int(x),i) for i,x in enumerate(prog))
            xor,_,u = cheapest([0])
            check(screen.best(fixed,prog)==((p,k),(r,t),m,u),"Changed grid tie or optimum")
            c = a["costs"][:,w,j,:,2]
            h = a["hashes"][:,w,j]
            check(np.all(c[:,41:]==[x/UNIT for x in (control,full,best,xor)]),
                  "Grid replay price mismatch")
            if (p,k)==(r,t):
                check(np.all(h[:,41]==h[:,42]),"Same grid winner has two paths")
            if (p,k)==(0,u):
                check(np.all(h[:,41]==h[:,44]),"Changed XOR winner")
            # A width-averaged program can appear in the controls, the
            # hard path and the winning-program column simultaneously.
            tags = {}
            for col,rule in enumerate((0,SUB,ADD,*SMALL),11):
                check(np.all(c[:,col]==int(prog[rule])/UNIT) and
                      np.all(h[:,col]==tags.setdefault(rule,h[0,col])),"Control price or path drift")
            for i in range(16):
                hard = int(a["weights"][i,w,j,0].argmax())
                check(c[i,38]==int(prog[hard])/UNIT and
                      h[i,38]==tags.setdefault(hard,h[i,38]),"Changed highest mass program")
            check(np.all(h[:,43]==tags.setdefault(m,h[0,43])),"Changed width-averaged winner")


def validate(a):
    v = (16,9,2)
    inventory(a,dict(costs=(v+(45,3),"<f8"),hashes=(v+(45,),"S64"),states=(v+(3,),"S64"),
                     weights=(v+(4,256),"<f8"),small=(v+(16,),"<f8"),
                     grown=((9,4,3),"<f8"),grown_hashes=((9,4),"S64"),
                     changes=((9,3),"<i8"),training=((9,8,2,256),"<u8"),
                     grid=((9,2,256,32),"<u8"),program=((9,2,256),"<u8")))
    h = a["hashes"]
    fixed = [*range(7,31),32,33,36,*range(40,45)]
    paired = [31,34,37,38,39]
    check(np.all(h[...,fixed]==h[:1,...,fixed]),"Unexpected seed-dependent control")
    check(np.array_equal(h[:8,...,paired],h[8:,...,paired]),"Repeated historical panel drift")
    provenance(a)
    grid(a)


def bounds(doc,c):
    """Column 41 is a retrospective reference only. It cannot win on support."""
    menus = {prefix+name:[*range(first,34),*extra]
             for prefix,first in (("",0),("restricted_",6))
             for name,extra in (("base",()),("full",(34,)),("null",(35,)))}
    sums = {key:[Fraction()]*3 for key in menus}
    selected = {key:0 for key in ("full_adapt_selected","null_shuffle_selected",
                                 "restricted_full_adapt_selected","restricted_null_shuffle_selected")}
    original = reference = expanded = restriction = Fraction()
    improved = 0
    for support,query in c.reshape(144,2,45,3):
        whole = [Fraction(float(v)) for v in query[:,2]]
        original += whole[0]
        base = min(*whole[:34],whole[41])
        extra = min(base,whole[34],whole[37],whole[42],whole[43])
        reference += base
        expanded += extra
        restriction += whole[41]-whole[42]
        improved += int(extra<base)
        for name,cols in menus.items():
            choice = min(cols,key=lambda k:support[k,2])
            if choice in (34,35):
                selected[name+("_adapt_selected" if choice==34 else "_shuffle_selected")] += 1
            for j,x in enumerate(query[choice]):
                sums[name][j] += Fraction(float(x))
    paid = original+144*(5504+Fraction(51200,65536))
    gain = reference-expanded
    check(doc["decision"]==("implement" if 50*gain>=paid else "omit"),"Changed gate")
    expected = dict(pool_bits=original,paid_bits=paid,ref_bits=reference,oracle_bits=expanded,
                    gain_bits=gain,opportunity_pct=100*gain/paid,raw_opportunity_pct=100*gain/original,
                    restriction_bits=restriction,restriction_pct=100*restriction/paid,
                    improved=improved,**selected)
    for name,row in sums.items():
        for n,x in zip((25,100,200),row,strict=True):
            expected[f"{name}_bpb{n}"] = x/(144*n)
    check(all(abs(doc["pooled"][k]-float(value))<1e-8 for k,value in expected.items()),
          "Independent threshold or support decision drift")


def verify(private=False):
    doc,a = audit(screen,private)
    check(json.loads(Path("interleave/results/summary.json").read_text())["decision"]=="omit",
          "Conditional study inactive")
    validate(a)
    bounds(doc,a["costs"])
    return doc


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--private",action="store_true")
    d = verify(parser.parse_args().private)
    print(d["decision"],d["pooled"]["opportunity_pct"],d["steps_with_wake"])
