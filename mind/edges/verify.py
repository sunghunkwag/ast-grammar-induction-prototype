"""Audit graph fitting, grid prices and the charged decision from compact evidence."""
import argparse
from fractions import Fraction

import numpy as np

from carry.verify import SMALL, votes
from edges import score, screen
from hiring.controls import check
from judge.home import audit
from phrases.verify import inventory

UNIT = 1<<49
LABELS = ("pool","delayed","transfer","cold","fresh0","fresh14","neutral",
          "top4","phase","shared","split","xor","sub","add",
          *(f"memory{i}" for i in range(16)),"small_private","small","uniform",
          "private","adapt","marginal","winner","runner","nearest","half","matching",
          "positive","online","graph","shuffle_graph","local_graph","random_graph",
          "fixed","optimal")


def _policy(rows):
    """Sum Python integers across specified segments, with first action on ties."""
    sums = rows.reshape(-1,48,5).sum(axis=0,dtype=object)
    return np.array([min(range(5),key=row.__getitem__) for row in sums],dtype=np.uint8)


def provenance(a,historical):
    encoded = a["training"]
    check(np.all(encoded<1<<60),"Invalid high or low limb")
    x = encoded.astype(object)
    train = x[...,0]+(1<<60)*x[...,1]
    check(np.all(train.sum(axis=2)<=1024*32*16*UNIT) and
          np.all(train[:,:,25]>=sum(range(2,34))*UNIT) and
          np.all(train[:,:,24:,1]==train[:,:,24:,3]),"Invalid historical cell totals")
    check(screen.MEMORYLESS==SMALL and historical.shape==(9,8,256) and
          historical.dtype==np.uint64 and np.all((historical>0)&(historical<=1024*16*UNIT)),
          "Changed recurrence training")
    grown = []
    for w in range(9):
        donors = [k for k in range(9) if k!=w]
        local = _policy(train[w])
        for i in range(16):
            rule = _policy(train[donors,i%8])
            shuffled = np.random.Generator(np.random.PCG64(i+1)).permutation(rule)
            expected = np.stack((rule,shuffled,local))
            check(np.all(a["rules"][i,w]==expected),"Changed panel, permutation or local fit")
            # Recurrence weights are reconstructed from the earlier pinned archive.
            panel = historical[donors,i%8]
            r,full,small = screen.fit((train,None,historical),w,i+1)
            check(np.array_equal(r,expected) and np.array_equal(full,votes(panel)) and
                  np.array_equal(small,votes(panel[:,SMALL])),"Changed historical fit")
        rules = np.stack([_policy(train[donors,:n]) for n in (2,4,6,8)])
        check(np.array_equal(screen.growth(train,w),rules),"Wrong accumulated history")
        grown.append(rules)
    return np.stack(grown)


def grid(a):
    """Reconstruct all constant and table search costs without uint64 reduction."""
    for w in range(9):
        for j in range(2):
            g = a["grid"][w,j]
            p = a["prices"][w,j].astype(object)
            check(np.all((g>0)&(g<=1600*16*UNIT)) and np.all(p.sum(axis=1)==g[:,:5])
                  and np.all(p.min(axis=2).sum(axis=1)==g[:,7]),"Invalid grid prices")
            # Every node first visits cell 25. In cells 24 through 47 the
            # winning edge is the nearest parent by construction.
            check(np.all(p[:,25]>=np.arange(2,34)[:,None]*UNIT) and
                  np.all(p[:,24:,1]==p[:,24:,3]) and
                  np.all((p==0)==(p[:,:,:1]==0)),"Impossible cell prices")
            for col,choices in enumerate((range(7),[7])):
                value,s,k = min((int(g[s,k]),s,k) for s in range(32) for k in choices)
                check(a["indices"][w,j,col].tolist()==[s,k] and
                      np.all(a["costs"][:,w,j,47+col,2]==value/UNIT),"Wrong optimum or tie")


def structure(a):
    u = a["usage"].astype(np.int64)
    s = a["structure"].astype(np.int64)
    near,change,add,drop,replace = np.moveaxis(s,-1,0)
    nodes = sum(range(2,34))
    active = 1600*32-u[...,0]
    check(np.all(u.sum(axis=-1)==1600*32) and np.all(u[...,0,0]>=32) and
          np.all((near>=u[...,3])&(near<=active)) and np.all(change==add+drop+replace)
          and np.all(change<=1600*32-nodes) and np.all(np.abs(add-drop)<=nodes)
          and np.all(np.maximum(add,drop)<=u[...,0]) and
          np.all(np.maximum(add,drop)+replace<=active),"Impossible graph activity")
    rule = a["rules"]
    check(np.all(rule<5) and np.all(np.take_along_axis(u[...,1:,:],rule[...,25:26],axis=-1)>=nodes),
          "Invalid first-visit action")
    for k in range(5):
        check(np.all((u[...,1:,k]==0)|(rule==k).any(axis=-1)),"Missing action in rule")
    for x in (s,u):
        check(np.all(x[...,0,:]==x[:1,...,0,:]) and np.all(x[...,3,:]==x[:1,...,3,:])
              and np.array_equal(x[:8,...,1,:],x[8:,...,1,:]),"Repeated graph statistics changed")


def _key(rule,observed):
    # Ignore empty cells. Action A and the nearest edge coincide when A has lag one.
    canonical = rule.copy()
    tail = canonical[24:]
    tail[tail==3] = 1
    return canonical[observed].tobytes()


def equivalences(a,grown):
    h = a["hashes"]
    fixed = [*range(6,31),32,33,*range(35,43),45,47,48]
    paired = [31,34,43,46]
    check(np.all(h[...,fixed]==h[:1,...,fixed]) and
          np.array_equal(h[:8,...,paired],h[8:,...,paired]),"Unexpected seed dependence")
    check(np.all(h[...,11]==h[...,14]) and np.all(h[...,11]==h[...,35]) and
          np.array_equal(h[...,14:22],h[...,29:21:-1]),"Changed XOR or complemented predictors")
    increments = np.diff(a["removed"],axis=-1,prepend=0.)
    check(np.all((increments>0)&(increments<=[3200,9600,12800])),"Invalid exclusion costs")
    for w in range(9):
        for j in range(2):
            prices = a["prices"][w,j,:,:,0]
            seen = prices.any(axis=0)
            hashes = h[:,w,j]
            paths = {_key(np.full(48,k,dtype=np.uint8),seen):hashes[0,35+k] for k in range(5)}
            counters = {}
            for i in range(16):
                for r,rule in enumerate(a["rules"][i,w,j]):
                    tag = hashes[i,43+r]
                    key = _key(rule,seen)
                    check(paths.setdefault(key,tag)==tag,"Equivalent policies differ")
                    stats = a["structure"][i,w,j,r+1].tolist()
                    check(counters.setdefault(key,stats)==stats,"Equivalent graph activity differs")
                if a["usage"][i,w,j,1,0]==1600*32:
                    check(hashes[i,43]==hashes[i,46],"Inactive graph changed by displacement")
            if j==0:
                continue
            for rule,tag in zip(grown[w],a["grown_hashes"][w],strict=True):
                check(paths.setdefault(_key(rule,seen),tag)==tag,"Accumulated rule path drift")
            tags = dict(zip(hashes.flat,a["costs"][:,w,1].reshape(-1,3),strict=True))
            tags.update(zip(a["grown_hashes"][w],a["grown"][w],strict=True))
            for residue in range(8):
                subset = prices[np.arange(2,34)%8!=residue].any(axis=0)
                paths = {}
                for i in range(9):
                    tag = a["removed_hashes"][w,i,residue]
                    c = a["removed"][w,i,residue]
                    check(np.array_equal(tags.setdefault(tag,c),c),"Exclusion digest price conflict")
                    if i:
                        key = _key(a["rules"][i-1,w,1,0],subset)
                        check(paths.setdefault(key,tag)==tag,"Equivalent exclusion paths differ")


def validate(a,historical):
    v = (16,9,2)
    inventory(a,dict(costs=(v+(49,3),"<f8"),hashes=(v+(49,),"S64"),states=(v+(3,),"S64"),
                     rules=(v+(3,48),"u1"),usage=(v+(4,5),"<u4"),structure=(v+(4,5),"<u4"),
                     grown=((9,4,3),"<f8"),grown_hashes=((9,4),"S64"),changes=((9,3),"<i8"),
                     training=((9,8,48,5,2),"<u8"),grid=((9,2,32,8),"<u8"),
                     prices=((9,2,32,48,5),"<u8"),indices=((9,2,2,2),"u1"),
                     removed=((9,9,8,3),"<f8"),removed_hashes=((9,9,8),"S64")))
    grid(a)
    structure(a)
    grown = provenance(a,historical)
    equivalences(a,grown)
    return grown


def bounds(doc,c,h):
    """Independent support and complete-trajectory calculations in rational bits."""
    menus = {name:[i] for i,name in enumerate(LABELS[:47])}
    menus.update(native=list(range(7)),previous=list(range(35)))
    for prefix,start in (("",0),("restricted_",6)):
        for name,extra in (("base",[]),("full",[43]),("null",[44])):
            menus[prefix+name] = [*range(start,43),*extra]
    check(screen.LABELS==LABELS and screen.OFFSETS==(10025,10225) and score.MENUS==menus,
          "Unexpected support menu, labels or offsets")
    sums = {name:[Fraction()]*3 for name in menus}
    chosen = {name:[] for name in menus}
    oracle = dict.fromkeys(menus,Fraction())
    selected = dict.fromkeys(("full_graph_selected","null_shuffle_graph_selected",
                              "restricted_full_graph_selected","restricted_null_shuffle_graph_selected"),0)
    reference = expanded = gap = Fraction()
    improved = 0
    for (support,query),tags in zip(c.reshape(144,2,49,3),h[:,:,1].reshape(144,49),strict=True):
        prices = [[Fraction(float(x)) for x in row] for row in query]
        best = min(prices[k][2] for k in [*range(43),47])
        extra = min(best,prices[43][2],prices[48][2])
        reference += best
        expanded += extra
        gap += prices[47][2]-prices[48][2]
        improved += int(extra<best)
        for name,cols in menus.items():
            k = min(cols,key=lambda j:support[j,2])
            if len(cols)>1 and k in (43,44):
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
    for key,row in sums.items():
        for n,x in zip((25,100,200),row,strict=True):
            expected[f"{key}_bpb{n}"] = x/(144*n)
    for first,second in score.PAIRS:
        expected[f"forward_{first}_vs_{second}_pct"] = 100*(sums[second][2]-sums[first][2])/paid
        expected[f"oracle_{first}_vs_{second}_pct"] = 100*(oracle[second]-oracle[first])/paid
        expected[f"{first}_changed_{second}"] = sum(x!=y for x,y in zip(chosen[first],chosen[second],strict=True))
    check(all(abs(doc["pooled"][k]-float(x))<1e-8 for k,x in expected.items()),
          "Independent price or selection mismatch")
    for label,rows in (("within",h),("causal",h[...,:47]),("query",h[:,:,1,:47])):
        distinct = sum(len(set(row)) for row in rows.reshape(-1,rows.shape[-1]))
        check(doc["distinct_"+label]==distinct and doc["duplicate_"+label]==rows.size-distinct,
              "Changed duplicate count")


def verify(private=False):
    doc,a = audit(screen,private)
    with np.load("carry/results/paths.npz",allow_pickle=False) as f:
        historical = f["training"][:,:,0]
    grown = validate(a,historical)
    changes = np.count_nonzero(grown[:,1:]!=grown[:,:-1],axis=(0,2))
    check(changes.tolist()==doc["history"]["switches"],"Wrong accumulated rule changes")
    bounds(doc,a["costs"],a["hashes"])
    return doc


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--private",action="store_true")
    d = verify(parser.parse_args().private)
    print(d["decision"],d["pooled"]["opportunity_pct"],d["steps_with_wake"])
