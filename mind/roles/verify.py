"""Independently audit role assignments, rank invariants and all three opportunities."""
import argparse
from fractions import Fraction

import numpy as np

from hiring.controls import check
from judge.home import audit
from phrases.verify import check_gate,inventory
from roles import screen


def assignments(a):
    v = (16,9,2)
    inventory(a,dict(costs=(v+(51,3),"<f8"),hashes=(v+(51,),"S64"),states=(v+(3,),"S64"),
                     rules=(v+(7,16),"u1"),actions=(v+(14,13),"u1"),
                     grown=((9,4,3),"<f8"),grown_hashes=((9,4),"S64"),
                     changes=((9,3),"<i8"),training=((9,8,4,16,64),"<u8"),
                     lags=((9,2,4,13,6),"u1"),cells=((9,2,4,13),"u1")))
    h = a["hashes"]
    fixed = [*range(7,31,2),39,45,47,49]
    check(np.all(h[...,fixed]==h[:1,...,fixed]),"Changed local standalone trajectory")
    foreign = [31,33,35,41,43]
    check(np.array_equal(h[:8,...,foreign],h[8:,...,foreign]),"Panel trajectory changed")
    lags,cells = a["lags"],a["cells"]
    check(np.all((lags>0)&(lags<=64)) and np.all(np.diff(np.sort(lags,axis=-1),axis=-1)>0),
          "Invalid lag identities")
    check(np.all(lags[:,:,0,0]==[1,2,3,4,5,6]) and
          np.all(lags[:,:,1]==[1,2,4,8,16,32]) and np.all(lags[:,:,3]%8!=0)
          and np.all(lags[:,:,2,:2]==lags[:,:,0,:2])
          and np.all(lags[:,:,2,2:]==lags[:,:,0,1:2]),"Changed control lag sets")
    check(np.all(cells<16) and np.all(cells[:,:,:3]==cells[:,:,:1]) and
          np.all(cells[:,:,:,0]==2) and np.all(cells%2==(np.arange(13)>=4)),"Cell drift")
    rules,act = a["rules"],a["actions"]
    check(np.all(rules<64) and np.all(act<64) and np.all(rules[:,:,0]==rules[:,:,1])
          and np.all(act[...,8:10,:]==act[...,8:10,:1]),"Bad policy")
    check(np.all(act[...,[0,8,10,12],:]==act[:1,...,[0,8,10,12],:]),"Private path drift")
    for i in range(16):
        for w in range(9):
            fit = screen.fit((a["training"],None),w,i+1)
            check(np.array_equal(rules[i,w,0],fit),"Historical rule mismatch")
            for j in range(2):
                choices = act[i,w,j]
                keys = cells[w,j]
                for k,b in enumerate((1,2,0,0,0,3,0)):
                    check(np.array_equal(choices[1+k],fit[k,keys[b]]),"Rule lookup mismatch")
                for cell in np.unique(keys[0]):
                    each = choices[10:12][:,keys[0]==cell]
                    check(np.all(each==each[:,:1]),"Oracle changed within a cell")
                expected = np.array([not np.any(keys[0,:k]==z) for k,z in enumerate(keys[0])])
                check(np.all(choices[0,expected]==0),"Private rule used future block")
    # On a fixed set of lags, the forecast is a function of the action sequence.
    for w in range(9):
        for j in range(2):
            seen = {}
            for i in range(16):
                paths = act[i,w,j]
                options = [(15+2*k,bytes([(1<<k)-1])*13) for k in range(7)]
                options.extend((29+2*k,paths[k].tobytes()) for k in (0,3,4,5,7))
                options.extend((45+k,paths[k+8].tobytes()) for k in (0,2,4))
                for col,key in options:
                    digest = h[i,w,j,col]
                    check(seen.setdefault(key,digest)==digest,"Same actions, different codes")


def bounds(d,c):
    check_gate(d,c,range(35),[47,48],[6,*range(7,35,2)],[35,36],[37,38])
    prices = c[...,2]
    for m in range(2):
        # Fixed mask, fixed cell policy and free block choices are nested.
        fixed,cell,block = [prices[...,k+m] for k in (45,47,49)]
        check(np.all(block<=cell) and np.all(cell<=fixed),"Retrospective bound drift")
        check(np.all(fixed<=prices[...,np.array([15,17,19,21,23,25,27,43])+m].min(axis=-1))
              and np.all(cell<=prices[...,np.array([35,37,39])+m].min(axis=-1))
              and np.all(block<=prices[...,29+m]),"Feasible rule beats its bound")
    query = prices[:,:,1].reshape(144,51)
    paid = 144*(5504+Fraction(51200,65536))+sum(map(Fraction,query[:,0].tolist()))
    for idx,key in ((45,"fixed_pct"),(49,"block_pct")):
        gain = Fraction()
        for row in query:
            base = Fraction(float(min(row[:35])))
            gain += max(0,base-Fraction(float(min(row[idx:idx+2]))))
        check(abs(d["pooled"][key]-float(100*gain/paid))<1e-10,"Secondary bound drift")


def verify(private=False):
    doc,a = audit(screen,private)
    assignments(a)
    bounds(doc,a["costs"])
    return doc


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--private",action="store_true")
    d = verify(parser.parse_args().private)
    print(d["decision"],*[d["pooled"][k] for k in ("fixed_pct","opportunity_pct","block_pct")])
