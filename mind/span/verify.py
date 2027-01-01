"""Audit span training, paired layouts, fixed-width prices and the exact gate."""
import argparse
from fractions import Fraction

import numpy as np

from carry.verify import SMALL, votes
from hiring.controls import check
from judge.home import audit
from phrases.verify import inventory
from span import score, screen

UNIT = 1<<49
LABELS = ("pool","delayed","transfer","cold","fresh0","fresh14","neutral",
          "top4","phase","shared","split","xor","sub","add",
          *(f"memory{i}" for i in range(16)),"small_private","small","uniform",
          "private","adapt","marginal","winner","runner","nearest","half","matching",
          "positive","online","graph","static","refit","arrival","reverse","random",
          "independent","span","shuffle_span","local_span","random_span","quarter",
          "half_strength","three_quarters","fixed","optimal")


def _fit(rows):
    """Accumulate each width in segment order independently of the fitter."""
    total = np.zeros((4,4))
    for segment in rows:
        for width in segment:
            total += width
    smooth = total+.5
    columns = sum(total)+.5
    return np.stack([row/sum(row) for row in smooth]),np.tile(columns/sum(columns),(4,1))


def _graph_history(encoded):
    check(encoded.shape==(9,8,48,5,2) and encoded.dtype==np.uint64 and
          np.all(encoded<1<<60),"Unexpected graph price encoding")
    x = encoded.astype(object)
    graph = x[...,0]+(1<<60)*x[...,1]
    check(np.array_equal(graph,screen.previous.unpack(encoded)) and
          np.all(graph.sum(axis=2)<=1024*32*16*UNIT) and
          np.all(graph[:,:,25]>=sum(range(2,34))*UNIT) and
          np.all(graph[:,:,24:,1]==graph[:,:,24:,3]),"Unexpected graph training totals")
    return graph


def counts(train):
    """A sequence of k complete groups contributes exactly k-1 transitions."""
    target = 1024//np.arange(2,34)-1
    check(np.isfinite(train).all() and (train>=0).all() and
          np.allclose(train.sum(axis=(-2,-1)),target,rtol=0,atol=1e-9),
          "Changed number of complete transitions")
    # Telescoping leaves the first membership minus the last membership.
    balance = train.sum(axis=-1)-train.sum(axis=-2)
    check(np.all(np.abs(balance).sum(axis=-1)<=2+1e-9),"Inconsistent transition endpoints")


def provenance(a,carry,encoded):
    train,matrices = a["training"],a["matrices"]
    counts(train)
    check(np.all(matrices>0) and np.allclose(matrices.sum(axis=-1),1,atol=1e-14,rtol=0),
          "Invalid transition probabilities")
    check(screen.MEMORYLESS==SMALL and carry.shape==(9,8,256) and
          carry.dtype==np.uint64 and np.all((carry>0)&(carry<=1024*16*UNIT)),
          "Changed recurrence training")
    graph = _graph_history(encoded)
    grown = []
    for w in range(9):
        donors = [d for d in range(9) if d!=w]
        local = _fit(train[w,:,0])[0]
        for i in range(16):
            panel = train[donors,i%8]
            foreign,independent = _fit(panel[:,0])
            random = _fit(panel[:,1])[0]
            shuffle = foreign[:,np.random.Generator(np.random.PCG64(i+1)).permutation(4)]
            expected = np.stack((independent,foreign,shuffle,local,random))
            check(np.all(matrices[i,w]==expected),"Changed donor, permutation or local fit")
            # Rebuild the inherited leave-one-home rules from their pinned totals.
            terms = graph[donors,i%8].sum(axis=0,dtype=object)
            rule = [min(range(5),key=row.__getitem__) for row in terms]
            training = carry[donors,i%8]
            m,full,small,g = screen.fit((train,None,carry,graph),w,i+1)
            check(np.array_equal(m,expected) and np.array_equal(full,votes(training)) and
                  np.array_equal(small,votes(training[:,SMALL])) and np.array_equal(g,rule),
                  "Changed inherited fit or destination exclusion")
        rules = np.stack([_fit(train[donors,:n,0].reshape(-1,32,4,4))[0] for n in (2,4,6,8)])
        check(np.array_equal(rules,screen.growth(train,w)),"Wrong accumulated transition fit")
        grown.append(rules)
    return np.stack(grown)


def grid(a):
    g = a["grid"]
    check(np.all((g>0)&(g<=1600*16*UNIT)) and np.all(g[...,:5,:]==g[:1,...,:5,:]) and
          np.array_equal(g[:8],g[8:]),"Invalid or drifting width costs")
    # When two fixed orderings coincide, their uniform predictions agree.
    for s in range(2,34):
        order = np.arange(1,s+1)
        random = np.random.Generator(np.random.PCG64(63000+s)).permutation(order)
        for k,ranks in ((2,order),(3,order[::-1])):
            if np.array_equal(random,ranks):
                check(np.array_equal(g[...,4,s-2],g[...,k,s-2]),"Changed fixed layout")
    for w in range(9):
        for j in range(2):
            tags = {}
            for i in range(16):
                raw = g[i,w,j]
                for col,methods in ((57,range(6)),(58,range(6,10))):
                    value,k,s = min((int(raw[k,s]),k,s) for k in methods for s in range(32))
                    check(a["costs"][i,w,j,col,2]==value/UNIT,"Wrong fixed-width price")
                    # Equal fixed methods at equal widths must share a digest,
                    # even when different donor panels selected those methods.
                    ident = b"" if k<5 else a["matrices"][i,w,j,int(k>=6)].tobytes()
                    key = (k,s,ident)
                    tag = a["hashes"][i,w,j,col]
                    check(tags.setdefault(key,tag)==tag,"Inconsistent winner digest")


def equivalences(a,grown):
    h = a["hashes"]
    fixed = [*range(6,31),32,33,*range(35,43),*range(44,49),52]
    paired = [31,34,43,49,50,53,54,55,56,57,58]
    check(np.all(h[...,fixed]==h[:1,...,fixed]) and
          np.array_equal(h[:8,...,paired],h[8:,...,paired]),"Unexpected seed dependence")
    check(np.all(h[...,11]==h[...,14]) and np.all(h[...,11]==h[...,35]) and
          np.array_equal(h[...,14:22],h[...,29:21:-1]),"Changed XOR or complemented predictors")
    for w in range(9):
        for j in range(2):
            tags = {}
            prices = {}
            for i in range(16):
                m = a["matrices"][i,w,j]
                for col,r in ((49,0),(50,1),(51,2),(52,3)):
                    tag = h[i,w,j,col]
                    key = m[r].tobytes()
                    check(tags.setdefault(key,tag)==tag,"Identical matrices changed predictions")
                for k in range(5,10):
                    key = (k,m[int(k>=6)].tobytes())
                    row = a["grid"][i,w,j,k]
                    check(np.array_equal(prices.setdefault(key,row),row),"Same fitted grid changed")
            if j:
                for matrix,tag in zip(grown[w],a["grown_hashes"][w],strict=True):
                    check(tags.setdefault(matrix.tobytes(),tag)==tag,"History digest mismatch")


def validate(a,carry,encoded):
    v = (16,9,2)
    inventory(a,dict(costs=(v+(59,3),"<f8"),hashes=(v+(59,),"S64"),states=(v+(3,),"S64"),
                     matrices=(v+(5,4,4),"<f8"),grid=(v+(10,32),"<u8"),
                     grown=((9,4,3),"<f8"),grown_hashes=((9,4),"S64"),changes=((9,3),"<i8"),
                     training=((9,8,2,32,4,4),"<f8")))
    grid(a)
    grown = provenance(a,carry,encoded)
    equivalences(a,grown)
    return grown


def bounds(doc,c,h):
    """Independent support and complete-trajectory calculations in rational bits."""
    menus = {name:[i] for i,name in enumerate(LABELS[:57])}
    menus.update(native=list(range(7)),previous=list(range(44)))
    for prefix,start in (("",0),("restricted_",6)):
        for name,extra in (("base",[]),("full",[50]),("null",[51])):
            menus[prefix+name] = [*range(start,50),*extra]
    check(screen.LABELS==LABELS and screen.OFFSETS==(10425,10625) and score.MENUS==menus
          and screen.STRENGTHS==(.25,.5,.75) and screen.span.LAYOUTS==("adaptive","arrival","reverse","random"),
          "Unexpected support menu, labels or offsets")
    sums = {name:[Fraction()]*3 for name in menus}
    chosen = {name:[] for name in menus}
    oracle = dict.fromkeys(menus,Fraction())
    selected = dict.fromkeys(("full_span_selected","null_shuffle_span_selected",
                              "restricted_full_span_selected","restricted_null_shuffle_span_selected"),0)
    reference = expanded = gap = Fraction()
    improved = 0
    for (support,query),tags in zip(c.reshape(144,2,59,3),h[:,:,1].reshape(144,59),strict=True):
        prices = [[Fraction(float(x)) for x in row] for row in query]
        best = min(prices[k][2] for k in [*range(50),57])
        extra = min(best,*(prices[k][2] for k in (50,54,55,56,58)))
        reference += best
        expanded += extra
        gap += prices[57][2]-prices[58][2]
        improved += int(extra<best)
        for name,cols in menus.items():
            k = min(cols,key=lambda j:support[j,2])
            if len(cols)>1 and k in (50,51):
                selected[name+"_"+LABELS[k]+"_selected"] += 1
            chosen[name].append(tags[k])
            oracle[name] += min(prices[j][2] for j in cols)
            for j,x in enumerate(prices[k]):
                sums[name][j] += x
    raw = sums["pool"][2]
    paid = raw+144*(5504+Fraction(51200,65536))
    gain = reference-expanded
    check(doc["decision"]==("implement" if 50*gain>=paid else "omit"),"Changed threshold")
    expected = dict(pool_bits=raw,paid_bits=paid,ref_bits=reference,oracle_bits=expanded,
                    gain_bits=gain,opportunity_pct=100*gain/paid,raw_opportunity_pct=100*gain/raw,
                    restriction_bits=gap,restriction_pct=100*gap/paid,improved=improved,**selected)
    for k in (57,58):
        total = sum(map(Fraction,c[:,:,1,k,2].ravel().tolist()))
        expected[LABELS[k]+"_bits"] = total
        expected[LABELS[k]+"_bpb200"] = total/(144*200)
    expected["restriction_bpb200"] = gap/(144*200)
    for key,row in sums.items():
        for n,x in zip((25,100,200),row,strict=True):
            expected[f"{key}_bpb{n}"] = x/(144*n)
    for first,second in score.PAIRS:
        expected[f"forward_{first}_vs_{second}_pct"] = 100*(sums[second][2]-sums[first][2])/paid
        expected[f"oracle_{first}_vs_{second}_pct"] = 100*(oracle[second]-oracle[first])/paid
        expected[f"{first}_changed_{second}"] = sum(x!=y for x,y in zip(chosen[first],chosen[second],strict=True))
    check(all(abs(doc["pooled"][k]-float(x))<1e-8 for k,x in expected.items()),
          "Independent price or selection mismatch")
    for label,rows in (("within",h),("causal",h[...,:57]),("query",h[:,:,1,:57])):
        distinct = sum(len(set(row)) for row in rows.reshape(-1,rows.shape[-1]))
        check(doc["distinct_"+label]==distinct and doc["duplicate_"+label]==rows.size-distinct,
              "Changed duplicate count")


def verify(private=False):
    doc,a = audit(screen,private)
    with np.load("carry/results/paths.npz",allow_pickle=False) as f:
        carry = f["training"][:,:,0]
    with np.load("edges/results/paths.npz",allow_pickle=False) as f:
        encoded = f["training"]
    grown = validate(a,carry,encoded)
    movement = np.abs(np.diff(grown,axis=1)).sum(axis=(2,3)).mean(axis=0)
    check(movement.tolist()==doc["history"]["switches"] and
          grown.mean(axis=0).tolist()==doc["history"]["matrices"],"Changed history matrices")
    bounds(doc,a["costs"],a["hashes"])
    return doc


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--private",action="store_true")
    d = verify(parser.parse_args().private)
    print(d["decision"],d["pooled"]["opportunity_pct"],d["steps_with_wake"])
