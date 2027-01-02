"""Paired alignment opportunity and independent private-state controls."""
import multiprocessing
from pathlib import Path
import sys

import numpy as np

from align import capacity,score
from align.score import LABELS,MODES,summarize
from compare import digest
from edits.screen import retention,fit,probe,diagnostics,RETAIN,KEEP,FIELDS,OFFSETS
from hiring.controls import check
from hiring.run import worker_start
from influence.screen import checkpoint
from innovation.screen import sha
from judge import align as engine,extended,home
from judge.cycle import LOSS
from metastep.screen import ROUND,SUBSETS,tags
from metastep.retention import SCALE

ROOT = Path("local/align")
DEST = Path("align/results")
FILES = ("align/SCREEN.md","align/screen.py","align/score.py","align/direct.py","align/verify.py",
         "align/capacity.py","judge/align.py","edits/SCREEN.md","edits/score.py","edits/screen.py",
         "edits/results/summary.json","edits/results/paths.npz","edits/verify.py","edits/capacity.py",
         "setread/results/summary.json","setread/results/paths.npz","setread/score.py","setread/verify.py",
         "influence/screen.py","metastep/screen.py","metastep/retention.py",
         "partial/RETENTION.md","merging/ORDER.md","compare.py",
         "tests/test_align_engine.py","tests/test_align_direct.py","tests/test_align_screen.py",
         "tests/test_align_verify.py",*extended.SOURCES)
UNITS = np.floor(LOSS[1:]*SCALE+.5).astype(np.int64)
FINAL = ("shuffle","single","flat")


def work():
    train = 72*960*20
    # The six local controls share two banks plus Copy and Replay.
    # Shuffle, Single and Flat include the final pooled policy on queries.
    local = 18*1536*42
    laws = 9*1536*(136+9)
    interventions = 9*1536*(2*(4*8+20)+3)
    retention_ticks = 1260*960
    return dict(native_visits=864,compared_packets=460800,repeated_native_and_neutral=460800*7,
                inherited_non_native_prices=460800*305,added_seed_prices=460800*13,
                historical_segments=72,historical_training_ticks=72*960,
                historical_action_evaluations=train,control_transitions=local,
                recipient_transitions=laws,ablation_transitions=interventions,
                retention_transitions=retention_ticks,
                lag_state_slots=(train+local+laws+interventions+retention_ticks)*48*3,
                alignment_ticks_per_fragment=1536,grid_exact_mixtures=18*1536,
                query_historical_fits=9*136,segment_tables=72,policies_per_query_ceiling=135,
                ceiling_block_choices=9*100*135,ceiling_bit_choices=9*1600*135,
                historical_retention_passes=1260,policy_uint8_bytes=16,max_fragment_bits=1600)


def fits(training,w,net=engine):
    check(training.shape==(9,8,16,20) and 0<=w<9,"Unexpected training")
    foreign = np.delete(training,w,axis=0).sum(axis=0)
    panels = np.array([[int(m>>i&1) for i in range(8)] for m in SUBSETS[:-1]])
    stats = np.concatenate((np.tensordot(panels,foreign,axes=1),training[w].sum(axis=0,keepdims=True)))
    flat = np.repeat(stats.sum(axis=1,keepdims=True),16,axis=1)
    return net.fit(stats),net.fit(flat)


def training(y,net=engine):
    t = net.train(y)
    return dict(training=t,train_tag=np.asarray(sha(t,"<i8"),dtype="S64"))


def fragment(y,laws,flat,query,net=engine):
    idx = list(range(136)) if query else [*range(8),135]
    forecasts = net.predict(y,laws[idx])
    controls = net.controls(y)
    panel = [np.broadcast_to(np.column_stack((forecasts[:,-1],controls))[:,None,:],(len(y),8,7)),
             forecasts[:,:8,None]]
    final = []
    for mode in MODES[8:]:
        ids = [*range(8),ROUND[-1]] if query and mode in FINAL else list(range(8))
        selected = (flat if mode=="flat" else laws)[ids]
        paths = net.predict(y,selected,mode)
        if len(ids)>8:
            final.append(paths[:,-1])
        panel.append(paths[:,:8,None])
    extra = np.concatenate(panel,axis=2).transpose(1,0,2).copy()
    check(extra.shape==(8,1600,13) and (extra[:,:64]==32768).all() and
          np.all((extra>=8192)&(extra<=57344)),"Invalid alignment panel")
    out = dict(extra=extra)
    if query:
        ref = np.column_stack(final)
        actions = net.actions(y,laws)
        out.update(trace=home.price(y,forecasts),tags=tags(forecasts),
                   policy=np.asarray([sha(x,"<i8") for x in laws],dtype="S64"),
                   changes=np.count_nonzero(np.diff(forecasts[:,ROUND],axis=1),axis=0),
                   final_controls=home.price(y,ref),final_tags=tags(ref),
                   rules=tags(actions),bounds=capacity.measure(y,forecasts[:,:135]),
                   action_counts=np.array([np.bincount(r,minlength=20) for r in actions[64:].T]))
    return out


def retained(y,laws,net=engine):
    codes = net.predict(y,laws)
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
    from edits import verify as prior
    old,_ = prior.audit()
    check(old["continuation"]["logical"]==[18025,18225,18425] and
          old["continuation"]["exact_snapshot"],"Unexpected spent pair")
    signature = home.version({p:digest(Path(p)) for p in (*home.COMMON,*FILES)})
    jobs = [(f"train-{i}-{j}",data[i][128*j:128*j+128],None,signature)
            for i,j in np.ndindex(9,8)]
    with multiprocessing.get_context("fork").Pool(4,initializer=worker_start) as pool:
        t = home.stack(pool.map(run_cell,jobs,chunksize=1))
        t = {k:v.reshape(9,8,*v.shape[1:]) for k,v in t.items()}
        print("Verified 72 historical action tables",flush=True)
        models = [fits(t["training"],w) for w in range(9)]
        key = [signature,sha(t["training"],"<i8")]
        parts = [(f"fragment-{i}-{j}",data[i][k:k+200],(*models[i],bool(j)),key)
                 for i in range(9) for j,k in enumerate(OFFSETS)]
        rows = pool.map(run_cell,parts,chunksize=1)
        print("Verified all policy fits and envelopes",flush=True)
        rules = np.stack([laws[KEEP] for laws,_ in models])
        jobs = [(f"retain-{i}-{j}",data[i][128*j:128*j+128],
                 rules.reshape(-1,16) if j<2 else rules[i],key) for i,j in RETAIN]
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
    bound = capacity.analyze(extras["bounds"],c[:,:,1,:312,2])
    return dict(means=means.tolist(),adjacent=(-np.diff(means)).tolist(),capacity=bound)


if __name__=="__main__":
    extended.run(sys.modules[__name__])
