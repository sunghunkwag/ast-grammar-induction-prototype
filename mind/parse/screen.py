"""Home-only pricing of bounded recursive forecasts with private terminal counts."""
from hashlib import sha256
import multiprocessing
from pathlib import Path
import sys

import numpy as np

from compare import digest
from edits.screen import retention,fit,probe,diagnostics,RETAIN,KEEP,FIELDS,OFFSETS
from hiring.controls import check
from hiring.run import worker_start
from parse import capacity,score
from parse.score import LABELS,MODES,summarize
from influence.screen import checkpoint
from innovation.screen import sha
from judge import parse as engine,extended,home
from judge.cycle import LOSS
from metastep.screen import ROUND,SUBSETS,tags
from horizon.screen import blend
from metastep.retention import SCALE

ROOT = Path("local/parse")
DEST = Path("parse/results")
FILES = ("parse/SCREEN.md","parse/screen.py","parse/score.py","parse/direct.py","parse/verify.py",
         "parse/capacity.py","judge/parse.py",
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
         "tests/test_parse_engine.py","tests/test_parse_direct.py","tests/test_parse_screen.py",
         "tests/test_parse_verify.py",*extended.SOURCES)
UNITS = np.floor(LOSS[1:]*SCALE+.5).astype(np.int64)
FINAL = ("shuffle","flat","leaf")
RECIPIENT = [*range(8),ROUND[-1]]


def work():
    # Logical slots before memoization. Root posterior fits also need an outside pass.
    paths = 9*(136+9+2*(6+8*5)+3)
    forecast_roots = (paths-18*5)*50 + 1260*32
    posterior_roots = 72*32 + 18*50
    return dict(native_visits=864,compared_packets=460800,repeated_native_and_neutral=460800*7,
                inherited_non_native_prices=460800*344,added_seed_prices=460800*13,
                historical_segments=72,historical_roots=72*32,training_posteriors=posterior_roots,
                historical_grammar_fits=9*136,transformed_controls=9*9*5,
                recipient_paths_including_blend=paths,recipient_predictions=paths*1600,
                blend_predictions=18*1600,retention_paths=1260,retention_predictions=1260*1024,
                replay_fits_including_prior=18*50,forecast_roots=forecast_roots,
                inside_typed_cells=(forecast_roots+posterior_roots)*20,
                inside_production_slots=(forecast_roots+posterior_roots)*160,
                outside_production_slots=posterior_roots*160,
                historical_policies_per_query=135,ceiling_bit_choices=9*1600*135,
                ceiling_block_choices=9*100*135,active_grammar_bytes=80,max_fragment_bits=1600)


def fits(training,w,net=engine):
    check(training.shape==(9,8,4,2,16) and 0<=w<9,"Unexpected training")
    foreign = np.delete(training,w,axis=0).sum(axis=0)
    panels = np.array([[int(m>>i&1) for i in range(8)] for m in SUBSETS[:-1]])
    stats = np.concatenate((np.tensordot(panels,foreign,axes=1),training[w].sum(axis=0,keepdims=True)))
    laws = net.fit(stats)
    base = laws[RECIPIENT]
    other = np.stack([net.transform(base,mode) for mode in MODES[8:]],axis=1)
    return laws,other


def training(y,net=engine):
    t = net.counts(y).sum(axis=0)
    return dict(training=t,train_tag=np.asarray(sha(t,"<i8"),dtype="S64"))


def likelihood_tags(nums):
    check(nums.shape[0]==50 and np.all((nums>0)&(nums<1<<249)),"Root masses")
    return np.asarray([sha256(b"".join(int(x).to_bytes(32,"little") for x in col)).hexdigest()
                       for col in nums.T],dtype="S64")


def fragment(y,laws,other,query,net=engine):
    idx = list(range(136)) if query else [*range(8),135]
    forecasts,nums = net.members(y,laws[idx],details=True)
    controls = np.column_stack((net.replay(y),net.terminals(y)*1024)).astype(np.int32)
    check(forecasts.shape==(1600,len(idx)) and nums.shape==(50,len(idx))
          and np.all((forecasts>=1024)&(forecasts<=64512)),"Invalid grammar forecasts")
    refs = np.column_stack((forecasts[:,-1],controls,blend(y,controls)))
    panel = [np.broadcast_to(refs[:,None,:],(len(y),8,7)),forecasts[:,:8,None]]
    final = []
    for k,mode in enumerate(MODES[8:]):
        size = 9 if query and mode in FINAL else 8
        paths = net.members(y,other[:size,k])
        if size>8:
            final.append(paths[:,-1])
        panel.append(paths[:,:8,None])
    extra = np.concatenate(panel,axis=2).transpose(1,0,2).copy()
    check(extra.shape==(8,1600,13) and np.all((extra>=1024)&(extra<=64512)),"Invalid forecast panel")
    out = dict(extra=extra)
    if query:
        ref = np.column_stack(final)
        out.update(trace=home.price(y,forecasts),tags=tags(forecasts),
                   policy=np.asarray([sha(x,"<i8") for x in laws],dtype="S64"),
                   changes=np.count_nonzero(np.diff(forecasts[:,ROUND],axis=1),axis=0),
                   final_controls=home.price(y,ref),final_tags=tags(ref),
                   rules=likelihood_tags(nums),
                   bounds=capacity.measure(y,forecasts[:,:135]))
    return out


def retained(y,laws,net=engine):
    codes = net.members(y,laws)
    check(codes.shape==(1024,len(laws)) and np.all((codes>=1024)&(codes<=64512)),"Retention codes")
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
    from factor import verify as prior
    old,_ = prior.audit()
    check(old["continuation"]["logical"]==[18025,18225,18425] and
          old["continuation"]["exact_snapshot"],"Unexpected spent pair")
    signature = home.version({p:digest(Path(p)) for p in (*home.COMMON,*FILES)})
    jobs = [(f"train-{i}-{j}",data[i][128*j:128*j+128],None,signature)
            for i,j in np.ndindex(9,8)]
    with multiprocessing.get_context("fork").Pool(4,initializer=worker_start) as pool:
        t = home.stack(pool.map(run_cell,jobs,chunksize=1))
        t = {k:v.reshape(9,8,*v.shape[1:]) for k,v in t.items()}
        print("Verified 72 historical grammar statistics",flush=True)
        models = [fits(t["training"],w) for w in range(9)]
        key = [signature,sha(t["training"],"<i8")]
        parts = [(f"fragment-{i}-{j}",data[i][k:k+200],(*models[i],bool(j)),key)
                 for i in range(9) for j,k in enumerate(OFFSETS)]
        rows = pool.map(run_cell,parts,chunksize=1)
        print("Verified all policy fits and envelopes",flush=True)
        rules = np.stack([laws[KEEP] for laws,_ in models])
        jobs = [(f"retain-{i}-{j}",data[i][128*j:128*j+128],
                 rules.reshape(-1,4,2,16) if j<2 else rules[i],key) for i,j in RETAIN]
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
    bound = capacity.analyze(extras["bounds"],c[:,:,1,:351,2])
    return dict(means=means.tolist(),adjacent=(-np.diff(means)).tolist(),capacity=bound)


if __name__=="__main__":
    extended.run(sys.modules[__name__])
