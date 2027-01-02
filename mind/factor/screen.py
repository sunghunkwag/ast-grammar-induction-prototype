"""Home-only pricing of generative graphs on changes with undisclosed parents."""
import multiprocessing
from pathlib import Path
import sys

import numpy as np

from compare import digest
from edits.screen import retention,fit,probe,diagnostics,RETAIN,KEEP,FIELDS,OFFSETS
from hiring.controls import check
from hiring.run import worker_start
from factor import capacity,score
from factor.score import LABELS,MODES,summarize
from influence.screen import checkpoint
from innovation.screen import sha
from judge import factor as engine,extended,home
from judge.cycle import LOSS
from metastep.screen import ROUND,SUBSETS,tags
from interleave.mix import mixture
from horizon.screen import blend
from metastep.retention import SCALE

ROOT = Path("local/factor")
DEST = Path("factor/results")
FILES = ("factor/SCREEN.md","factor/screen.py","factor/score.py","factor/direct.py","factor/verify.py",
         "factor/capacity.py","judge/factor.py",
         "horizon/SCREEN.md","horizon/score.py","horizon/screen.py","horizon/verify.py",
         "horizon/results/summary.json","horizon/results/paths.npz","horizon/capacity.py",
         "align/SCREEN.md","align/score.py","align/screen.py",
         "align/results/summary.json","align/results/paths.npz","align/verify.py","align/capacity.py",
         "edits/results/summary.json","edits/results/paths.npz","edits/score.py","edits/screen.py","edits/capacity.py",
         "setread/results/summary.json","setread/results/paths.npz","setread/score.py","setread/verify.py",
         "influence/screen.py","metastep/screen.py","metastep/retention.py","ridge/direct.py","interleave/mix.py",
         "partial/RETENTION.md","merging/ORDER.md","compare.py",
         "tests/test_factor_engine.py","tests/test_factor_direct.py","tests/test_factor_screen.py",
         "tests/test_factor_verify.py",*extended.SOURCES)
UNITS = np.floor(LOSS[1:]*SCALE+.5).astype(np.int64)
FINAL = ("shuffle","ordered","forest")
WIDTHS = range(2,9)
RECIPIENT = [*range(8),ROUND[-1]]


def work():
    paths = 9*(136+9+2*(5+8*5)+3)
    choices = [w*(1+(w-1)*w//2) for w in WIDTHS]
    refits = [len(range(32*w,1600,32*w)) for w in WIDTHS]
    def assignments(t):
        return sum(((t+w-1)//w)*(1<<w) for w in WIDTHS)
    return dict(native_visits=864,compared_packets=460800,repeated_native_and_neutral=460800*7,
                inherited_non_native_prices=460800*331,added_seed_prices=460800*13,
                historical_segments=72,historical_factor_choices=72*sum(choices),
                historical_scored_terms=72*sum((1024//w)*k for w,k in zip(WIDTHS,choices)),
                historical_graph_searches=9*(136+3*9)*7,
                historical_unrestricted_subset_states=9*136*sum((1<<w)-1 for w in WIDTHS),
                relabel_or_strip_controls=9*2*9*7,
                recipient_paths_before_blend=paths,recipient_width_predictions=paths*1600*7,
                recipient_assignment_slots=paths*assignments(1600),blend_predictions=18*1600,
                retention_paths=1260,retention_width_predictions=1260*1024*7,
                retention_assignment_slots=1260*assignments(1024),
                replay_prefix_refits_before_another_tick=18*sum(refits),
                replay_prefix_groups=18*sum(32*r*(r+1)//2 for r in refits),
                historical_policies_per_query=135,ceiling_bit_choices=9*1600*135,
                ceiling_block_choices=9*100*135,parent_mask_bytes=56,max_fragment_bits=1600)


def fits(training,w,net=engine):
    check(training.shape==(9,8,7,8,29) and 0<=w<9,"Unexpected training")
    foreign = np.delete(training,w,axis=0).sum(axis=0)
    panels = np.array([[int(m>>i&1) for i in range(8)] for m in SUBSETS[:-1]])
    stats = np.concatenate((np.tensordot(panels,foreign,axes=1),training[w].sum(axis=0,keepdims=True)))
    laws = net.fit(stats)
    base = laws[RECIPIENT]
    other = np.stack([net.transform(base,"shuffle"),net.fit(stats[RECIPIENT],"ordered"),
                      net.fit(stats[RECIPIENT],"forest"),net.fit(stats[RECIPIENT],"reverse"),
                      net.transform(base,"strip")],axis=1)
    return laws,other


def training(y,net=engine):
    t = net.train(y)
    return dict(training=t,train_tag=np.asarray(sha(t,"<i8"),dtype="S64"))


def mixed(y,bank):
    check(bank.shape==(len(y),bank.shape[1],7) and bank.dtype==np.int32
          and np.all((bank>=1)&(bank<=65535)),"Invalid graph forecast")
    return np.column_stack([mixture(y,q) for q in bank.transpose(1,0,2)]).astype(np.int32)


def posterior(y,bank,codes):
    """Independent exact check of width probabilities, including tied outputs."""
    for rows,issued in zip(bank.transpose(1,0,2),codes.T,strict=True):
        mass = [1]*7
        for b,row,code in zip(y.tolist(),rows.tolist(),issued.tolist(),strict=True):
            total = sum(mass)
            right = [w*q for w,q in zip(mass,row,strict=True)]
            check(abs(sum(right)-code*total)<=total,"Width rounding")
            mass = right if b else [(w<<16)-v for w,v in zip(mass,right,strict=True)]


def issue(y,bank,audit):
    q = mixed(y,bank)
    if audit:
        posterior(y,bank,q)
    return q


def fragment(y,laws,other,query,net=engine,audit=False):
    idx = list(range(136)) if query else [*range(8),135]
    widths = net.members(y,laws[idx])
    forecasts = issue(y,widths,audit)
    controls = issue(y,net.controls(y),audit)
    refs = np.column_stack((forecasts[:,-1],controls,blend(y,controls)))
    panel = [np.broadcast_to(refs[:,None,:],(len(y),8,7)),forecasts[:,:8,None]]
    final = []
    for k,mode in enumerate(MODES[8:]):
        size = 9 if query and mode in FINAL else 8
        paths = issue(y,net.members(y,other[:size,k]),audit)
        if size>8:
            final.append(paths[:,-1])
        panel.append(paths[:,:8,None])
    extra = np.concatenate(panel,axis=2).transpose(1,0,2).copy()
    check(extra.shape==(8,1600,13) and np.all((extra>=1)&(extra<=65535)),"Invalid forecast panel")
    out = dict(extra=extra)
    if query:
        ref = np.column_stack(final)
        out.update(trace=home.price(y,forecasts),tags=tags(forecasts),
                   policy=np.asarray([sha(x,"<i8") for x in laws],dtype="S64"),
                   changes=np.count_nonzero(np.diff(forecasts[:,ROUND],axis=1),axis=0),
                   final_controls=home.price(y,ref),final_tags=tags(ref),
                   rules=np.array([sha(x,"<u2") for x in widths.transpose(1,0,2)],dtype="S64"),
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
    from horizon import verify as prior
    old,_ = prior.audit()
    check(old["continuation"]["logical"]==[18025,18225,18425] and
          old["continuation"]["exact_snapshot"],"Unexpected spent pair")
    signature = home.version({p:digest(Path(p)) for p in (*home.COMMON,*FILES)})
    jobs = [(f"train-{i}-{j}",data[i][128*j:128*j+128],None,signature)
            for i,j in np.ndindex(9,8)]
    with multiprocessing.get_context("fork").Pool(4,initializer=worker_start) as pool:
        t = home.stack(pool.map(run_cell,jobs,chunksize=1))
        t = {k:v.reshape(9,8,*v.shape[1:]) for k,v in t.items()}
        print("Verified 72 historical graph score tables",flush=True)
        models = [fits(t["training"],w) for w in range(9)]
        key = [signature,sha(t["training"],"<i8")]
        parts = [(f"fragment-{i}-{j}",data[i][k:k+200],(*models[i],bool(j)),key)
                 for i in range(9) for j,k in enumerate(OFFSETS)]
        rows = pool.map(run_cell,parts,chunksize=1)
        print("Verified all policy fits and envelopes",flush=True)
        rules = np.stack([laws[KEEP] for laws,_ in models])
        jobs = [(f"retain-{i}-{j}",data[i][128*j:128*j+128],
                 rules.reshape(-1,7,8) if j<2 else rules[i],key) for i,j in RETAIN]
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
    bound = capacity.analyze(extras["bounds"],c[:,:,1,:338,2])
    return dict(means=means.tolist(),adjacent=(-np.diff(means)).tolist(),capacity=bound)


if __name__=="__main__":
    extended.run(sys.modules[__name__])
