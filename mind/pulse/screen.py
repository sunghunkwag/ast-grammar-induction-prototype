"""Pricing shared movement states against the original home comparison."""
import multiprocessing
from pathlib import Path
import sys

import numpy as np

from compare import digest
from edits.screen import retention,fit,probe,diagnostics,RETAIN,KEEP,FIELDS,OFFSETS
from hiring.controls import check
from hiring.run import worker_start
from pulse import capacity,score,mixture_check
from pulse.score import LABELS,MODES,summarize
from influence.screen import checkpoint
from innovation.screen import sha
from judge import pulse as engine,extended,home
from judge.cycle import LOSS
from metastep.screen import ROUND,SUBSETS,tags
from horizon.screen import blend
from metastep.retention import SCALE

ROOT = Path("local/pulse")
DEST = Path("pulse/results")
FILES = ("pulse/SCREEN.md","pulse/screen.py","pulse/score.py","pulse/direct.py","pulse/verify.py",
         "pulse/capacity.py","pulse/mixture_check.py","judge/pulse.py",
         "lift/SCREEN.md","lift/score.py","lift/screen.py","lift/verify.py",
         "lift/results/summary.json","lift/results/paths.npz","lift/capacity.py",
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
         "tests/test_pulse_engine.py","tests/test_pulse_direct.py","tests/test_pulse_screen.py",
         "tests/test_pulse_verify.py",*extended.SOURCES)
UNITS = np.floor(LOSS[1:]*SCALE+.5).astype(np.int64)
FINAL = ("shuffled","independent","reset")
RECIPIENT = [*range(8),ROUND[-1]]


def work():
    # Count pre-deduplication comparisons separately from bank construction.
    paths = 9*(136+9+2*(6+8*5)+3)
    def blocks(size):
        return sum((size+n-1)//n for n in (8,12,16))
    return dict(native_visits=864,compared_packets=460800,repeated_native_and_neutral=460800*7,
                inherited_non_native_ticks=460800*370,reused_prefix_prices=288*370*3,
                added_seed_ticks=460800*13,historical_segments=72,historical_fits=9*136,
                historical_width_blocks=72*sum(1024//n for n in (8,12,16)),
                historical_transition_pairs_both_orders=72*2*sum(1024//n-1 for n in (8,12,16)),
                transformed_controls=9*9*5,
                replay_width_refits_including_prior=18*blocks(1600),
                private_width_refits_including_prior=4*18*blocks(1600),
                recipient_paths_including_blend=paths,recipient_predictions=paths*1600,
                recipient_width_predictions=(paths-18)*1600*3,
                recipient_width_blocks=(paths-18)*blocks(1600),blend_inputs=18*1600*5,
                retention_paths=1260,retention_predictions=1260*1024,
                retention_width_predictions=1260*1024*3,retention_width_blocks=1260*blocks(1024),
                historical_policies_per_query=135,
                ceiling_bit_choices=9*1600*135,ceiling_block_choices=9*100*135,
                policy_units_including_padding=3*2*5*16,max_fragment_bits=1600)


def fits(training,w,net=engine):
    check(training.shape==(9,8,3,2,6,16) and 0<=w<9,"Unexpected training")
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


def combine(y,widths,net):
    check(widths.shape==(len(y),widths.shape[1],3) and widths.dtype==np.int32 and
          np.all((widths>=1024)&(widths<=64512)),"Invalid individual width forecast")
    calc = mix3 if net is engine else mixture_check.posterior
    return np.column_stack([calc(y,path) for path in widths.transpose(1,0,2)])


def fragment(y,laws,other,query,net=engine):
    idx = list(range(136)) if query else [*range(8),135]
    widths = net.members(y,laws[idx])
    forecasts = combine(y,widths,net)
    private = combine(y,net.controls(y),net)
    refs = np.column_stack((forecasts[:,-1],private,blend(y,private)))
    panel = [np.broadcast_to(refs[:,None,:],(len(y),8,7)),forecasts[:,:8,None]]
    final = []
    for k,mode in enumerate(MODES[8:]):
        size = 9 if query and mode in FINAL else 8
        paths = combine(y,net.members(y,other[:size,k],mode),net)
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
                   rules=np.asarray([sha(row,"<u2") for row in widths.transpose(1,0,2)],
                                    dtype="S64"),
                   bounds=capacity.measure(y,forecasts[:,:135]))
    return out


def retained(y,laws,net=engine):
    codes = combine(y,net.members(y,laws),net)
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
    from lift import verify as prior
    old,_ = prior.audit()
    check(old["continuation"]["logical"]==[18025,18225,18425] and
          old["continuation"]["exact_snapshot"],"Unexpected spent pair")
    signature = home.version({p:digest(Path(p)) for p in (*home.COMMON,*FILES)})
    jobs = [(f"train-{i}-{j}",data[i][128*j:128*j+128],None,signature)
            for i,j in np.ndindex(9,8)]
    with multiprocessing.get_context("fork").Pool(4,initializer=worker_start) as pool:
        t = home.stack(pool.map(run_cell,jobs,chunksize=1))
        t = {k:v.reshape(9,8,*v.shape[1:]) for k,v in t.items()}
        print("Verified 72 historical count tables",flush=True)
        models = [fits(t["training"],w) for w in range(9)]
        key = [signature,sha(t["training"],"<i8")]
        parts = [(f"fragment-{i}-{j}",data[i][k:k+200],(*models[i],bool(j)),key)
                 for i in range(9) for j,k in enumerate(OFFSETS)]
        rows = pool.map(run_cell,parts,chunksize=1)
        print("Verified all policy fits and envelopes",flush=True)
        rules = np.stack([laws[KEEP] for laws,_ in models])
        jobs = [(f"retain-{i}-{j}",data[i][128*j:128*j+128],
                 rules.reshape(-1,3,2,5,16) if j<2 else rules[i],key) for i,j in RETAIN]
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
    bound = capacity.analyze(extras["bounds"],c[:,:,1,:377,2])
    return dict(means=means.tolist(),adjacent=(-np.diff(means)).tolist(),capacity=bound)


if __name__=="__main__":
    extended.run(sys.modules[__name__])
