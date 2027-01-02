"""Public opportunity only. Replay the native controls and price private program edits."""
import multiprocessing
from pathlib import Path
import sys

import numpy as np

from compare import digest
from edits import capacity,score
from edits.score import LABELS,MODES,summarize
from hiring.controls import check
from hiring.run import worker_start
from influence.screen import bits,checkpoint
from innovation.screen import sha
from judge import edits as engine,extended,home
from judge.cycle import LOSS
from metastep.screen import SUBSETS,ROUND,tags,mixed
from metastep.retention import MASKS,SCALE

ROOT = Path("local/edits")
DEST = Path("edits/results")
OFFSETS = (18025,18225)
FIELDS = ("costs","hashes","states","correct","changed")
FILES = ("edits/SCREEN.md","edits/screen.py","edits/score.py","edits/direct.py","edits/verify.py",
         "edits/capacity.py","judge/edits.py","setread/SCREEN.md","setread/score.py",
         "setread/results/summary.json","setread/results/paths.npz","setread/verify.py",
         "influence/screen.py","metastep/screen.py","interleave/mix.py","metastep/retention.py",
         "ridge/direct.py","partial/RETENTION.md","merging/ORDER.md","compare.py",
         "tests/test_edits_engine.py","tests/test_edits_direct.py","tests/test_edits_capacity.py",
         "tests/test_edits_screen.py","tests/test_edits_verify.py",*extended.SOURCES)
KEEP = [SUBSETS.index(m) for m in MASKS]
UNITS = np.floor(LOSS[1:]*SCALE+.5).astype(np.int64)
FINAL = ("shuffle","shallow","direct")
RETAIN = [(w,j) for w in range(9) for j in (0,1,6,7)]


def work():
    n = 72*1024+18*1600
    return dict(native_visits=864,compared_packets=460800,repeated_native_and_neutral=460800*7,
                inherited_non_native_prices=460800*292,added_seed_prices=460800*13,
                historical_segments=72,historical_training_targets=72*7*16*73*8,
                historical_banks=72,retention_banks_rebuilt=len(RETAIN),recipient_banks=18,
                width_program_codes=(n+len(RETAIN)*1024)*16*585,
                training_and_recipient_edge_blocks=(72*8+18*13)*16*584,
                retention_edge_blocks=len(RETAIN)*8*16*584,
                recipient_refit_pairs=18*sum(range(11))*16*584,
                query_program_block_products=9*13*16*585,
                query_histories=9*136,support_histories=9*9,
                recipient_extra_paths=18*(6+5*8)+9*3,
                repeated_retention_segments=9*7*20,retention_width_ticks=9*7*20*1024*16,
                history_projections=9*136,policy_bytes=3*8*4*8,
                max_programs_per_width=585,max_fragment_bits=1600)


def source_id():
    return home.version({p:digest(Path(p)) for p in (*home.COMMON,*FILES)})


def fits(training,w,net=engine):
    check(training.shape==(9,8,3,8,4,2) and 0<=w<9,"Unexpected training")
    foreign = np.delete(training,w,axis=0).sum(axis=0)
    panels = np.array([[int(m>>i&1) for i in range(8)] for m in SUBSETS[:-1]])
    pooled = np.tensordot(panels,foreign,axes=1)
    all_stats = np.concatenate((pooled,training[w].sum(axis=0,keepdims=True)))
    return net.fit(all_stats),net.fit(foreign,no_bin=True)


def training(y,net=engine):
    q = net.bank(y)
    g = net.gain(y,q)
    return dict(training=net.stats(g),train_tag=np.asarray(sha(q,"<u2"),dtype="S64"),
                gain_tag=np.asarray(sha(g,"<i8"),dtype="S64"))


def members(q,active):
    # The blocks point to nodes, never to observed outcomes.
    t = np.arange(len(q))
    return q[t[:,None,None],np.arange(16),active[t//128]].astype(np.int32)


def trials(g,active,action,mode):
    """Counts per rule and new depth and operator. Include the last partial test block."""
    check(active.shape==action.shape and active.shape[0]==len(g),"Schedule layout")
    # Proposed, validated, won, changed, won again, tied again, validation gain,
    # subsequent gain and number of subsequent width ticks on accepted branches.
    out = np.zeros((active.shape[1],3,2,9),dtype=np.int64)
    b,k,w = np.where(action>=0)
    if len(b)==0:
        return out
    i = b if mode=="exhaustive" else b+1
    p,a = active[i,k,w],action[b,k,w]
    check((i+1<len(g)).all() and (p<73).all() and (p>=0).all() and
          (a<8).all(),"Invalid trial")
    validate = g[i,w,p,a]
    after = g[i+1,w,p,a]
    changed = active[i+1,k,w]!=p
    check(np.array_equal(changed,(validate>0)|(mode=="unchecked")) and
          np.array_equal(active[i+1,k,w],np.where(changed,8*p+a+1,p)) and
          np.count_nonzero(np.diff(active,axis=0))==changed.sum(),"Acceptance drift")
    depth = np.where(p==0,0,np.where(p<9,1,2))
    rows = np.stack([np.ones_like(b),np.ones_like(b),validate>0,changed,
                     changed&(after>0),changed&(after==0),validate,changed*after,
                     changed*np.where(i+2==len(g),64,128)],axis=1)
    np.add.at(out,(k,depth,a//4),rows)
    return out


def fragment(y,laws,flat,query,net=engine,check_codes=False):
    q = net.bank(y)
    g = net.gain(y,q)
    idx = list(range(136)) if query else [*range(8),135]
    def execute(selected,mode):
        active,action = net.schedule(g,selected,mode,return_actions=True)
        check(active.shape==(13,len(selected),16) and not active[0].any() and
              np.all((0<=active)&(active<585)),"Schedule range")
        trial = trials(g,active,action,mode)
        bank = members(q,active)
        paths = mixed(y,bank)
        if check_codes:
            from ridge.direct import posterior
            posterior(y,bank,paths)
        return paths,trial,active
    forecasts,counts,active = execute(laws[idx],"edit")
    extra,details,final = [],[],[]
    for mode in MODES:
        if mode in ("local","edit"):
            k = slice(-1,None) if mode=="local" else slice(8)
            x,stat = forecasts[:,k],counts[k]
        else:
            selected = laws[-1:] if mode in MODES[1:7] else laws[:8]
            if mode=="no_bin":
                selected = flat
            if query and mode in FINAL:
                selected = np.vstack((selected,laws[ROUND[-1]:ROUND[-1]+1]))
            x,stat,_ = execute(selected,mode)
            if query and mode in FINAL:
                final.append(x[:,-1])
                x,stat = x[:,:8],stat[:8]
        extra.append(np.broadcast_to(x,(len(y),8)))
        details.append(np.broadcast_to(stat,(8,3,2,9)))
    out = dict(extra=np.stack(extra,axis=2).transpose(1,0,2).copy(),
               trials=np.stack(details,axis=1),bank_tag=np.asarray(sha(q,"<u2"),dtype="S64"))
    if query:
        ref = np.column_stack(final)
        out.update(trace=home.price(y,forecasts),tags=tags(forecasts),
                   policy=np.asarray([sha(x,"<i8") for x in laws],dtype="S64"),
                   changes=np.count_nonzero(np.diff(forecasts[:,ROUND],axis=1),axis=0),
                   final_controls=home.price(y,ref),final_tags=tags(ref),
                   rounds=counts[ROUND],rules=np.asarray([sha(z,"<i2") for z in active.transpose(1,0,2)],dtype="S64"),
                   bounds=capacity.measure(y,q),distinct=np.array([len(set(tags(q[:,w]))) for w in range(16)]))
    return out


def retained(y,laws,net=engine,check_codes=False):
    q = net.bank(y)
    g = net.gain(y,q)
    active = net.schedule(g,laws)
    bank = members(q,active)
    codes = mixed(y,bank)
    if check_codes:
        from ridge.direct import posterior
        posterior(y,bank,codes)
    return UNITS[np.where(y[:,None],codes,65536-codes)-1].sum(axis=0)


def retention(a):
    """Invert the fold mapping so each historical fragment needs just one replay."""
    result = np.zeros((9,7,3,16),dtype=np.int64)
    for (i,j),row in zip(RETAIN,a,strict=True):
        for w,price in zip(range(9) if j<2 else [i],row,strict=True):
            if w==i:
                result[w,:,1+(j>=6),j%2] = price
            else:
                result[w,:,0,2*(i-(i>w))+j] = price
    return result


def run_cell(job):
    name,data,args,key = job
    y = bits(data)
    def build():
        if name.startswith("train"):
            return training(y)
        if name.startswith("retain"):
            return dict(price=retained(y,args).reshape(-1,7))
        return fragment(y,*args)
    return checkpoint(ROOT/(name+".npz"),[key,name,sha(y,"u1")],build)


def prepare(data):
    from setread import verify as prior
    old,_ = prior.audit()
    check(old["continuation"]["logical"]==[18025,18225,18425] and
          old["continuation"]["exact_snapshot"],"Unexpected spent pair")
    signature = source_id()
    jobs = [(f"train-{i}-{j}",data[i][128*j:128*j+128],None,signature)
            for i,j in np.ndindex(9,8)]
    with multiprocessing.get_context("fork").Pool(4,initializer=worker_start) as pool:
        t = home.stack(pool.map(run_cell,jobs,chunksize=1))
        t = {k:v.reshape(9,8,*v.shape[1:]) for k,v in t.items()}
        print("Verified 72 historical credit tables",flush=True)
        models = [fits(t["training"],w) for w in range(9)]
        key = [signature,sha(t["training"],"<i8")]
        parts = [(f"fragment-{i}-{j}",data[i][k:k+200],(*models[i],bool(j)),key)
                 for i in range(9) for j,k in enumerate(OFFSETS)]
        rows = pool.map(run_cell,parts,chunksize=1)
        print("Verified both fragments per destination and schedule bounds",flush=True)
        rules = np.stack([laws[KEEP] for laws,_ in models])
        jobs = [(f"retain-{i}-{j}",data[i][128*j:128*j+128],
                 rules.reshape(-1,3,8,4) if j<2 else rules[i],key) for i,j in RETAIN]
        cells = pool.map(run_cell,jobs,chunksize=1)
        pool.close()
        pool.join()
    print("Verified retention cells",flush=True)
    extra = [r.pop("extra") for r in rows]
    trials = np.asarray([r.pop("trials") for r in rows]).reshape(9,2,8,13,3,2,9)
    bank_tags = np.asarray([r.pop("bank_tag") for r in rows]).reshape(9,2)
    check(not any(rows[::2]),"Extra support diagnostics")
    t.update(**home.stack(rows[1::2]),trials=trials,bank_tags=bank_tags,
             retention=retention([r["price"] for r in cells]))
    t["retention_tags"] = t["policy"][:,KEEP]
    return t,extra


def fit(prepared,w,seed):
    return (seed-1)%8


def probe(prepared,panel,w,j,seed,y,native):
    q = prepared[1][w*2+j][panel]
    return q,dict(correct=((q>=32768)==y[:,None]).cumsum(axis=0)[[199,799,1599]].T,
                  changed=np.count_nonzero(q!=q[:,7,None],axis=0))


def diagnostics(prepared):
    return prepared[0]


def history(extras,arrays):
    rates = extras["trace"][:,ROUND]/[25,100,200]
    means = rates.mean(axis=(0,2))
    with np.load(score.ORIGINAL,allow_pickle=False) as prior:
        bound = capacity.analyze(extras["bounds"],prior["costs"][:,:,1,:,2])
    return dict(means=means.tolist(),adjacent=(-np.diff(means)).tolist(),capacity=bound)


if __name__=="__main__":
    extended.run(sys.modules[__name__])
