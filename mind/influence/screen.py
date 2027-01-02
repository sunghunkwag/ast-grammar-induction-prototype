"""Price prequential forecasts from fixed signed maps in the independent judge."""
import json
import multiprocessing
import os
from pathlib import Path
import sys

import numpy as np

from compare import cpu,digest
from hiring.controls import check
from hiring.run import worker_start
from innovation.screen import arrays_digest,sha
from judge import extended,home,influence
from influence import controls
from influence.score import LABELS,summarize

ROOT = Path("local/influence")
DEST = Path("influence/results")
OFFSETS = (13225,13425)
FIELDS = ("costs","hashes","states","changed")
FILES = ("influence/SCREEN.md","influence/screen.py","influence/controls.py","influence/score.py",
         "judge/influence.py","tests/test_influence_screen.py","tests/test_influence_bank.py",
         "tests/test_influence_controls.py","tests/test_influence_score.py",*extended.SOURCES,*controls.FILES)
SUBSETS = (*[1<<j for j in range(8)],*[m for m in range(1,256) if m.bit_count()%2==0],0)
ROUND = [SUBSETS.index(i) for i in (3,15,63,255)]


def work():
    t,v,p = 72*1024,18*1600,288*1600
    return dict(native_visits=864,compared_packets=p,training_segments=72,
                recipient_segments=18,external_prices=p*130,
                base_terms=(t+v)*129,design_entries=(t+v)*256,
                gradient_terms=t*256,hessian_terms=t*256*256,solves=9*136,
                summed_moments=9*sum(8*max(1,m.bit_count()) for m in SUBSETS),
                online_steps=v,retrieval_comparisons=18*sum(min(64,i) for i in range(1600)),
                matrix_dot_products=9*1600*136+p*8+v,grid_prices=9*1600*136,
                stored_matrix_bytes=9*136*512,transfer_bytes_per_fit=512,
                **controls.work())


def source_id():
    return home.version({k:digest(Path(k)) for k in (*home.COMMON,*FILES)})


def bits(data):
    return np.unpackbits(np.frombuffer(data,dtype=np.uint8)).astype(np.int64)


def checkpoint(path,key,build):
    if not path.exists():
        check(build is not None,"Missing private receipt")
        start = cpu()
        row = build()
        info = dict(key=key,sha256=arrays_digest(row.values()),cpu_s=cpu()-start)
        tmp = path.with_suffix(".tmp")
        with tmp.open("wb") as f:
            np.savez_compressed(f,**row,info=json.dumps(info))
            f.flush()
            os.fsync(f.fileno())
        tmp.replace(path)
    with np.load(path,allow_pickle=False) as f:
        info = json.loads(f["info"].item())
        row = {k:f[k] for k in f.files if k!="info"}
    check(info["key"]==key and info["sha256"]==arrays_digest(row.values())
          and info["cpu_s"]>0,"Historical checkpoint drift")
    return row


def training(w,signature,data=None):
    def build():
        check(len(data)==1024,"Expected only historical bytes")
        entries = [influence.moments(influence.features(bits(data[i:i+128])))
                   for i in range(0,1024,128)]
        g,H = zip(*entries,strict=True)
        return dict(g=np.stack(g),H=np.stack(H))
    return checkpoint(ROOT/f"train-{w:02}.npz",[signature,w],None if data is None else build)


def training_tags(train):
    return np.array([[arrays_digest((g,h)) for g,h in zip(gs,hs,strict=True)]
                     for gs,hs in zip(train["g"],train["H"],strict=True)],dtype="S64")


def fit_subset(train,w,mask):
    """Zero selects all local segments. Otherwise use each selected segment of every donor."""
    check(0<=w<9 and mask in SUBSETS,"Unregistered fit")
    g = np.zeros(256)
    h = np.zeros((256,256))
    n = 0
    for d in range(9):
        if (d==w) != (mask==0):
            continue
        for i in range(8):
            if mask==0 or (mask>>i)&1:
                g += train["g"][d,i]
                h += train["H"][d,i]
                n += 1024
    check(n==8192*max(1,mask.bit_count()),"Unexpected training volume")
    return influence.fit(g,h,n)


def start(train):
    global MOMENTS
    worker_start()
    MOMENTS = train


def record(y):
    f = influence.features(y)
    return dict(f=f,cache=influence.fixed(f),old=controls.record(y))


def build(job):
    w,signature,identity,support,query = job
    def solve():
        return dict(matrices=np.stack([fit_subset(MOMENTS,w,m) for m in SUBSETS]))
    matrices = checkpoint(ROOT/f"fits-{w:02}.npz",[signature,w,identity],solve)["matrices"]
    visits = [record(bits(fragment)) for fragment in (support,query)]
    f = visits[1]["f"]
    q = influence.paths(f,matrices)
    evidence = dict(matrices=matrices,trace=home.price(f["y"],q),
                    tags=np.array([sha(p,"<u2") for p in q.T],dtype="S64"),
                    changes=np.count_nonzero(np.diff(q[:,ROUND],axis=1),axis=0))
    print("Verified training and prepared controls for home",w,flush=True)
    return evidence,visits


def prepare(data):
    old = controls.archived()
    signature = source_id()
    ctx = multiprocessing.get_context("fork")
    with ctx.Pool(4,initializer=worker_start) as pool:
        train = home.stack(pool.starmap(training,[(w,signature,buf[:1024]) for w,buf in enumerate(data)]))
        pool.close()
        pool.join()
    tags = training_tags(train)
    identity = arrays_digest([tags])
    a,b = OFFSETS
    jobs = [(w,signature,identity,buf[a:b],buf[b:b+200]) for w,buf in enumerate(data)]
    with ctx.Pool(4,initializer=start,initargs=(train,)) as pool:
        rows = pool.map(build,jobs,chunksize=1)
        pool.close()
        pool.join()
    evidence,visits = zip(*rows,strict=True)
    return dict(training=tags,**home.stack(evidence)),visits,old


def fit(prepared,w,seed):
    extras,_,old = prepared
    m = extras["matrices"][w]
    return m[(seed-1)%8],m[-1],seed,controls.fit(old,w,seed)


def probe(prepared,rules,w,j,seed,y,native):
    row = prepared[1][w][j]
    foreign,local,index,old = rules
    check(index==seed and np.array_equal(row["f"]["y"],y),"Unexpected stream")
    extra = influence.controls(row["f"],foreign,local,seed,cache=row["cache"])
    q = np.column_stack((controls.forecasts(row["old"],old),extra))
    check(q.shape==(len(y),len(LABELS)-7),"Control inventory")
    return q,dict(changed=np.count_nonzero(extra!=extra[:,4,None],axis=0))


def diagnostics(prepared):
    return prepared[0]


def history(extras,arrays):
    mats = extras["matrices"][:,ROUND]
    forward = extras["trace"][:,ROUND]
    refs = arrays["costs"][0,:,1][:,[125,126,127,128]]
    values = np.concatenate((forward,refs),axis=1)/[25,100,200]
    means = values.mean(axis=2)
    gains = -np.diff(means[:,:4],axis=1)
    omit = (gains.sum(axis=0)-gains)/8
    diff = mats[:,1:]!=mats[:,:-1]
    return dict(prefixes=values.mean(axis=0).tolist(),homes=means.tolist(),means=means.mean(axis=0).tolist(),
                adjacent=gains.mean(axis=0).tolist(),switches=diff.sum(axis=(0,2,3)).tolist(),
                rule_changes=diff.any(axis=(2,3)).sum(axis=0).tolist(),
                changes=extras["changes"].sum(axis=0).tolist(),omit_min=omit.min(axis=0).tolist(),
                omit_max=omit.max(axis=0).tolist())


if __name__=="__main__":
    extended.run(sys.modules[__name__])
