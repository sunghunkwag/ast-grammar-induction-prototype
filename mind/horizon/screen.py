"""Home-only pricing of private counts under a delayed historical projection."""
import multiprocessing
from pathlib import Path
import sys

import numpy as np

from compare import digest
from edits.screen import retention,fit,probe,diagnostics,RETAIN,KEEP,FIELDS,OFFSETS
from hiring.controls import check
from hiring.run import worker_start
from horizon import capacity,score
from horizon.score import LABELS,MODES,summarize
from influence.screen import checkpoint
from innovation.screen import sha
from judge import horizon as engine,extended,home
from judge.cycle import LOSS
from metastep.screen import ROUND,SUBSETS,tags,mixed
from metastep.retention import SCALE
from ridge.direct import posterior

ROOT = Path("local/horizon")
DEST = Path("horizon/results")
FILES = ("horizon/SCREEN.md","horizon/screen.py","horizon/score.py","horizon/direct.py","horizon/verify.py",
         "horizon/capacity.py","judge/horizon.py","align/SCREEN.md","align/score.py","align/screen.py",
         "align/results/summary.json","align/results/paths.npz","align/verify.py","align/capacity.py",
         "edits/results/summary.json","edits/results/paths.npz","edits/score.py","edits/screen.py","edits/capacity.py",
         "setread/results/summary.json","setread/results/paths.npz","setread/score.py","setread/verify.py",
         "influence/screen.py","metastep/screen.py","metastep/retention.py","ridge/direct.py","interleave/mix.py",
         "partial/RETENTION.md","merging/ORDER.md","compare.py",
         "tests/test_horizon_engine.py","tests/test_horizon_direct.py","tests/test_horizon_screen.py",
         "tests/test_horizon_verify.py",*extended.SOURCES)
UNITS = np.floor(LOSS[1:]*SCALE+.5).astype(np.int64)
FINAL = ("permute","immediate","read")


def work():
    starts = range(128,1600,128)
    paths = 9*(136+9+2*(5+8*5)+3)
    return dict(native_visits=864,compared_packets=460800,repeated_native_and_neutral=460800*7,
                inherited_non_native_prices=460800*318,added_seed_prices=460800*13,
                historical_segments=72,historical_windows=72*984,historical_width_windows=72*984*16,
                historical_gram_matrices=72*4,historical_projections=9*136*4,
                recipient_paths_before_blend=paths,recipient_width_predictions=paths*1600*16,
                blend_predictions=18*1600,retention_paths=1260,retention_width_predictions=1260*1024*16,
                replay_prefix_refits=18*len(starts),replay_width_windows=18*16*sum(t-40 for t in starts),
                replay_count_rebuild_width_ticks=18*16*sum(starts),
                historical_policies_per_query=135,ceiling_bit_choices=9*1600*135,
                ceiling_block_choices=9*100*135,projection_int16_bytes=512,max_fragment_bits=1600)


def fits(training,w,net=engine):
    check(training.shape==(9,8,4,16,16) and 0<=w<9,"Unexpected training")
    foreign = np.delete(training,w,axis=0).sum(axis=0)
    panels = np.array([[int(m>>i&1) for i in range(8)] for m in SUBSETS[:-1]])
    stats = np.concatenate((np.tensordot(panels,foreign,axes=1),training[w].sum(axis=0,keepdims=True)))
    laws = net.fit(stats)
    return laws[:,0],laws[:,1:]


def training(y,net=engine):
    t = net.train(y)
    return dict(training=t,train_tag=np.asarray(sha(t,"<i8"),dtype="S64"))


def blend(y,codes):
    """A posterior over five independently adapting private reference paths."""
    weights = [1]*5
    result = []
    for bit,row in zip(y.tolist(),codes.tolist(),strict=True):
        denom = sum(weights)
        right = [w*q for w,q in zip(weights,row,strict=True)]
        result.append((sum(right)+denom//2)//denom)
        weights = right if bit else [(w<<16)-r for w,r in zip(weights,right,strict=True)]
    return np.array(result,dtype=np.int32)


def issue(y,bank,audit):
    q = mixed(y,bank)
    if audit:
        posterior(y,bank,q)
    return q


def fragment(y,laws,other,query,net=engine,audit=False):
    idx = list(range(136)) if query else [*range(8),135]
    forecasts = issue(y,net.members(y,laws[idx]),audit)
    controls = issue(y,net.controls(y),audit)
    refs = np.column_stack((forecasts[:,-1],controls,blend(y,controls)))
    panel = [np.broadcast_to(refs[:,None,:],(len(y),8,7)),forecasts[:,:8,None]]
    final = []
    for mode in MODES[8:]:
        ids = [*range(8),ROUND[-1]] if query and mode in FINAL else list(range(8))
        if mode in ("read","write"):
            bank = net.members(y,laws[ids],mode)
        else:
            k = ("permute","immediate","late").index(mode)
            bank = net.members(y,other[ids,k])
        paths = issue(y,bank,audit)
        if len(ids)>8:
            final.append(paths[:,-1])
        panel.append(paths[:,:8,None])
    extra = np.concatenate(panel,axis=2).transpose(1,0,2).copy()
    check(extra.shape==(8,1600,13) and np.all((extra>=512)&(extra<=65024)),"Invalid forecast panel")
    out = dict(extra=extra)
    if query:
        ref = np.column_stack(final)
        addr = net.addresses(y,laws)
        check(addr.shape==(1600,136,16) and np.all((addr>=0)&(addr<=15)),"Address range")
        out.update(trace=home.price(y,forecasts),tags=tags(forecasts),
                   policy=np.asarray([sha(x,"<i8") for x in laws],dtype="S64"),
                   changes=np.count_nonzero(np.diff(forecasts[:,ROUND],axis=1),axis=0),
                   final_controls=home.price(y,ref),final_tags=tags(ref),
                   rules=np.array([sha(x,"u1") for x in addr.transpose(1,0,2)],dtype="S64"),
                   bounds=capacity.measure(y,forecasts[:,:135]))
    return out


def retained(y,laws,net=engine,audit=False):
    codes = issue(y,net.members(y,laws),audit)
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
    from align import verify as prior
    old,_ = prior.audit()
    check(old["continuation"]["logical"]==[18025,18225,18425] and
          old["continuation"]["exact_snapshot"],"Unexpected spent pair")
    signature = home.version({p:digest(Path(p)) for p in (*home.COMMON,*FILES)})
    jobs = [(f"train-{i}-{j}",data[i][128*j:128*j+128],None,signature)
            for i,j in np.ndindex(9,8)]
    with multiprocessing.get_context("fork").Pool(4,initializer=worker_start) as pool:
        t = home.stack(pool.map(run_cell,jobs,chunksize=1))
        t = {k:v.reshape(9,8,*v.shape[1:]) for k,v in t.items()}
        print("Verified 72 historical predictive matrices",flush=True)
        models = [fits(t["training"],w) for w in range(9)]
        key = [signature,sha(t["training"],"<i8")]
        parts = [(f"fragment-{i}-{j}",data[i][k:k+200],(*models[i],bool(j)),key)
                 for i in range(9) for j,k in enumerate(OFFSETS)]
        rows = pool.map(run_cell,parts,chunksize=1)
        print("Verified all policy fits and envelopes",flush=True)
        rules = np.stack([laws[KEEP] for laws,_ in models])
        jobs = [(f"retain-{i}-{j}",data[i][128*j:128*j+128],
                 rules.reshape(-1,16,16) if j<2 else rules[i],key) for i,j in RETAIN]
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
    bound = capacity.analyze(extras["bounds"],c[:,:,1,:325,2])
    return dict(means=means.tolist(),adjacent=(-np.diff(means)).tolist(),capacity=bound)


if __name__=="__main__":
    extended.run(sys.modules[__name__])
