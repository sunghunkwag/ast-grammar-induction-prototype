"""Pricing reversible block models against the original home comparison."""
import multiprocessing
from pathlib import Path
import sys

import numpy as np

from compare import digest
from edits.screen import retention,fit,probe,diagnostics,RETAIN,KEEP,FIELDS,OFFSETS
from hiring.controls import check
from hiring.run import worker_start
from lift import capacity,score,mixture_check
from lift.score import LABELS,MODES,summarize
from influence.screen import checkpoint
from innovation.screen import sha
from judge import lift as engine,extended,home
from judge.cycle import LOSS
from metastep.screen import ROUND,SUBSETS,tags
from horizon.screen import blend
from interleave.mix import mixture
from metastep.retention import SCALE

ROOT = Path("local/lift")
DEST = Path("lift/results")
FILES = ("lift/SCREEN.md","lift/screen.py","lift/score.py","lift/direct.py","lift/verify.py",
         "lift/capacity.py","lift/mixture_check.py","judge/lift.py",
         "parse/SCREEN.md","parse/score.py","parse/screen.py","parse/verify.py",
         "parse/results/summary.json","parse/results/paths.npz","parse/capacity.py",
         "factor/SCREEN.md","factor/score.py","factor/screen.py","factor/verify.py",
         "factor/results/summary.json","factor/results/paths.npz","factor/capacity.py",
         "horizon/SCREEN.md","horizon/score.py","horizon/screen.py","horizon/verify.py",
         "horizon/results/summary.json","horizon/results/paths.npz","horizon/capacity.py",
         "align/SCREEN.md","align/score.py","align/screen.py",
         "align/results/summary.json","align/results/paths.npz","align/verify.py","align/capacity.py",
         "edits/results/summary.json","edits/results/paths.npz","edits/score.py","edits/screen.py","edits/capacity.py",
         "setread/results/summary.json","setread/results/paths.npz","setread/score.py","setread/verify.py",
         "influence/screen.py","metastep/screen.py","metastep/retention.py","ridge/direct.py","interleave/mix.py",
         "partial/RETENTION.md","merging/ORDER.md","compare.py",
         "tests/test_lift_engine.py","tests/test_lift_direct.py","tests/test_lift_screen.py",
         "tests/test_lift_verify.py",*extended.SOURCES)
UNITS = np.floor(LOSS[1:]*SCALE+.5).astype(np.int64)
FINAL = ("cross","single","no_update")
RECIPIENT = [*range(8),ROUND[-1]]


def work():
    # Count pre-deduplication comparisons separately from bank construction.
    paths = 9*(136+9+2*(6+8*5)+3)
    def blocks(size):
        return sum((size+n-1)//n for n in (8,12,16))
    return dict(native_visits=864,compared_packets=460800,repeated_native_and_neutral=460800*7,
                inherited_non_native_ticks=460800*357,reused_prefix_prices=288*357*3,
                added_seed_ticks=460800*13,historical_segments=72,historical_fits=9*136,
                historical_program_comparisons=9*136*108,transformed_controls=9*9*5,
                historical_program_ticks=72*1024*108,
                historical_program_blocks=72*36*blocks(1024),
                recipient_program_ticks_both_pairings=18*2*1600*108,
                recipient_program_blocks_both_pairings=18*2*36*blocks(1600),
                replay_width_refits_including_prior=18*blocks(1600),
                recipient_paths_including_blend=paths,recipient_predictions=paths*1600,
                uniform_mixture_inputs=18*1600*108,blend_inputs=18*1600*5,
                retention_program_ticks=36*1024*108,retention_paths=1260,
                retention_predictions=1260*1024,historical_policies_per_query=135,
                ceiling_bit_choices=9*1600*135,ceiling_block_choices=9*100*135,
                policy_indices=3,max_fragment_bits=1600)


def fits(training,w,net=engine):
    check(training.shape==(9,8,3,36) and 0<=w<9,"Unexpected training")
    foreign = np.delete(training,w,axis=0).sum(axis=0)
    panels = np.array([[int(m>>i&1) for i in range(8)] for m in SUBSETS[:-1]])
    stats = np.concatenate((np.tensordot(panels,foreign,axes=1),training[w].sum(axis=0,keepdims=True)))
    laws = net.fit(stats)
    base = laws[RECIPIENT]
    other = np.stack([net.transform(stats[RECIPIENT],base,mode) for mode in MODES[8:]],axis=1)
    return laws,other


def training(y,net=engine):
    t = net.train(y)
    return dict(training=t,train_tag=np.asarray(sha(t,"<i8"),dtype="S64"))


def mix3(y,paths):
    """Exact posterior over three independent width forecasts."""
    a = b = c = 1
    codes = []
    for bit,(p,q,r) in zip(y.tolist(),paths.tolist(),strict=True):
        u,v,w = a*p,b*q,c*r
        denom = a+b+c
        codes.append((u+v+w+denom//2)//denom)
        if bit:
            a,b,c = u,v,w
        else:
            a,b,c = (a<<16)-u,(b<<16)-v,(c<<16)-w
    return np.asarray(codes,np.int32)


def replay(y,bank):
    """At each width, pick by the cumulative price of earlier complete blocks."""
    fees = UNITS[np.where(y[:,None,None],bank,65536-bank)-1]
    issued = np.empty((len(y),3),np.int32)
    for j,width in enumerate((8,12,16)):
        prefix = np.vstack((np.zeros((1,36),np.int64),fees[:,j].cumsum(axis=0)))
        tick = np.arange(len(y))
        choice = prefix[(tick//width)*width].argmin(axis=1)
        issued[:,j] = bank[tick,j,choice]
    return issued


def members(y,bank,laws,net=engine):
    check(bank.shape==(len(y),3,36) and laws.ndim==2 and laws.shape[1]==3 and
          laws.min()>=0 and laws.max()<36,"Bank or policy layout")
    unique,idx = np.unique(laws,axis=0,return_inverse=True)
    paths = bank[:,np.arange(3),unique]
    calc = mix3 if net is engine else mixture_check.posterior
    q = np.column_stack([calc(y,path) for path in paths.transpose(1,0,2)])
    return q[:,idx.ravel()]


def controls(y,bank,net=engine):
    if net is engine:
        replayed = mix3(y,replay(y,bank))
    else:
        replayed = mixture_check.posterior(y,mixture_check.replay(y,bank))
    fixed = members(y,bank,np.array([[0]*3,[7]*3,[14]*3]),net)
    all_codes = bank.reshape(len(y),108)
    uniform = mixture(y,all_codes)
    if net is not engine:
        mixture_check.check_uniform(y,all_codes,uniform)
    return np.column_stack((replayed,fixed,uniform)).astype(np.int32)


def fragment(y,laws,other,query,net=engine):
    idx = list(range(136)) if query else [*range(8),135]
    bank = net.bank(y)
    crossed = net.bank(y,cross=True)
    forecasts = members(y,bank,laws[idx],net)
    private = controls(y,bank,net)
    check(forecasts.shape==(1600,len(idx)) and
          np.all((forecasts>=128)&(forecasts<=65408)),"Invalid Lift forecasts")
    refs = np.column_stack((forecasts[:,-1],private,blend(y,private)))
    panel = [np.broadcast_to(refs[:,None,:],(len(y),8,7)),forecasts[:,:8,None]]
    final = []
    for k,mode in enumerate(MODES[8:]):
        size = 9 if query and mode in FINAL else 8
        paths = members(y,crossed if mode=="cross" else bank,other[:size,k],net)
        if size>8:
            final.append(paths[:,-1])
        panel.append(paths[:,:8,None])
    extra = np.concatenate(panel,axis=2).transpose(1,0,2).copy()
    check(extra.shape==(8,1600,13) and np.all((extra>=128)&(extra<=65408)),"Invalid forecast panel")
    out = dict(extra=extra)
    if query:
        ref = np.column_stack(final)
        out.update(trace=home.price(y,forecasts),tags=tags(forecasts),
                   policy=np.asarray([sha(x,"<i8") for x in laws],dtype="S64"),
                   changes=np.count_nonzero(np.diff(forecasts[:,ROUND],axis=1),axis=0),
                   final_controls=home.price(y,ref),final_tags=tags(ref),
                   rules=np.asarray([sha(bank[:,np.arange(3),law],"<u2") for law in laws],
                                    dtype="S64"),
                   bounds=capacity.measure(y,forecasts[:,:135]))
    return out


def retained(y,laws,net=engine):
    codes = members(y,net.bank(y),laws,net)
    check(codes.shape==(1024,len(laws)) and np.all((codes>=128)&(codes<=65408)),"Retention codes")
    return UNITS[np.where(y[:,None],codes,65536-codes)-1].sum(axis=0)


def run_cell(job):
    name,data,args,key = job
    y = np.unpackbits(np.frombuffer(data,dtype=np.uint8),bitorder="big")
    def build():
        if name.startswith("train"):
            return training(y)
        if name.startswith("retain"):
            return dict(price=retained(y,args).reshape(-1,7))
        return fragment(y,*args)
    return checkpoint(ROOT/(name+".npz"),[key,name,sha(y,"u1")],build)


def prepare(data):
    from parse import verify as prior
    old,_ = prior.audit()
    check(old["continuation"]["logical"]==[18025,18225,18425] and
          old["continuation"]["exact_snapshot"],"Unexpected spent pair")
    signature = home.version({p:digest(Path(p)) for p in (*home.COMMON,*FILES)})
    jobs = [(f"train-{i}-{j}",data[i][128*j:128*j+128],None,signature)
            for i,j in np.ndindex(9,8)]
    with multiprocessing.get_context("fork").Pool(4,initializer=worker_start) as pool:
        t = home.stack(pool.map(run_cell,jobs,chunksize=1))
        t = {k:v.reshape(9,8,*v.shape[1:]) for k,v in t.items()}
        print("Verified 72 historical program price tables",flush=True)
        models = [fits(t["training"],w) for w in range(9)]
        key = [signature,sha(t["training"],"<i8")]
        parts = [(f"fragment-{i}-{j}",data[i][k:k+200],(*models[i],bool(j)),key)
                 for i in range(9) for j,k in enumerate(OFFSETS)]
        rows = pool.map(run_cell,parts,chunksize=1)
        print("Verified all policy fits and envelopes",flush=True)
        rules = np.stack([laws[KEEP] for laws,_ in models])
        jobs = [(f"retain-{i}-{j}",data[i][128*j:128*j+128],
                 rules.reshape(-1,3) if j<2 else rules[i],key) for i,j in RETAIN]
        cells = pool.map(run_cell,jobs,chunksize=1)
        pool.close()
        pool.join()
    print("Verified retention cells",flush=True)
    extra = [r.pop("extra") for r in rows]
    check(not any(rows[::2]),"Unexpected support diagnostics")
    t.update(**home.stack(rows[1::2]),retention=retention([r["price"] for r in cells]))
    t["retention_tags"] = t["policy"][:,KEEP]
    return t,extra


def history(extras,arrays):
    rates = extras["trace"][:,ROUND]/[25,100,200]
    means = rates.mean(axis=(0,2))
    c,_ = score.expand(arrays["costs"],arrays["hashes"])
    bound = capacity.analyze(extras["bounds"],c[:,:,1,:364,2])
    return dict(means=means.tolist(),adjacent=(-np.diff(means)).tolist(),capacity=bound)


if __name__=="__main__":
    extended.run(sys.modules[__name__])
