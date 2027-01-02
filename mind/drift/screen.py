"""Evaluate transferred dynamics with an external judge on paired home fragments."""
from math import fsum
import multiprocessing
from pathlib import Path
import sys

import numpy as np

from compare import digest
from drift import controls, envelope
from drift.score import LABELS, MODES, summarize
from hiring.controls import check
from hiring.run import worker_start
from influence.screen import bits, checkpoint
from innovation.screen import arrays_digest, sha
from interleave.mix import mixture
from judge import drift as net, extended, home
from judge.cycle import LOSS
from metastep.screen import SUBSETS, ROUND, BOUNDARIES, mixed, tags
from metastep.retention import MASKS, SCALE

ROOT = Path("local/drift")
DEST = Path("drift/results")
OFFSETS = (17625,17825)
FIELDS = ("costs","hashes","states","changed","correct")
FILES = ("drift/SCREEN.md","drift/screen.py","drift/controls.py","drift/score.py","drift/verify.py",
         "drift/direct.py","drift/envelope.py","judge/drift.py","metastep/retention.py",
         "metastep/verify.py","featurefit/verify.py","ridge/direct.py","partial/RETENTION.md",
         "tests/test_drift_core.py","tests/test_drift_direct.py","tests/test_drift_screen.py",
         "tests/test_drift_verify.py","tests/test_drift_envelope.py","drift/replay.py","tests/test_drift_replay.py",*extended.SOURCES,*controls.FILES)
KEEP = [SUBSETS.index(i) for i in MASKS]
FINAL_MODES = ("error","scramble","constant")
TARIFF = np.floor(LOSS[1:]*SCALE+.5).astype(np.int64)


def work():
    n = 18*1600
    return dict(native_visits=864,compared_packets=n*16,external_prices=n*16*(284-7),
                historical_segments=72,historical_grid_paths=72*27,
                historical_width_ticks=72*28*1024*16,historical_grid_mix_terms=72*1024*27,
                foreign_and_local_policies=9*136,query_width_ticks=9*136*1600*16,
                support_width_ticks=9*9*1600*16,intervention_width_ticks=16*(80*n+3*9*1600),
                private_grid_width_ticks=27*n*16,grid_mix_terms=27*n,
                online_width_ticks=n*16,replay_refits=18*6,
                replay_width_ticks=18*sum(min(k+256,1600) for k in BOUNDARIES)*16,
                retention_width_ticks=9*20*7*1024*16,envelope_codes=9*135*1600,
                transfer_bytes_per_fit=6,private_state_scalars=152*(6+36+1),**controls.work())


def source_id():
    return home.version({k:digest(Path(k)) for k in (*home.COMMON,*FILES)})


def prices(y,q):
    return np.array([fsum(row.tolist()) for row in LOSS[np.where(y[:,None],q,65536-q)].T])


def train(y):
    q = mixed(y,net.members(y,net.GRID))
    cost = prices(y,q)
    theta = net.estimate(cost)
    grid = mixture(y,q)
    fitted = mixed(y,net.members(y,theta[None]))[:,0]
    trio = np.column_stack((q[:,13],grid,fitted))
    return dict(training=theta,grid_loss=cost,learning=prices(y,trio),
                historical_correct=np.count_nonzero((trio>=32768)==y[:,None],axis=0))


def training(w,signature,data):
    check(len(data)==1024,"Unexpected historical volume")
    key = [signature,w,sha(np.frombuffer(data,dtype='u1'),"u1")]
    return checkpoint(ROOT/f"train-{w:02}.npz",key,lambda:home.stack(
        [train(bits(data[i:i+128])) for i in range(0,1024,128)]))


def all_fits(training,w):
    check(0<=w<9 and training.shape==(9,8,3),"Training inventory")
    donors = np.delete(training,w,axis=0)
    def one(mask):
        if not mask:
            return net.average(training[w])
        idx = [i for i in range(8) if mask>>i&1]
        return net.average(donors[:,idx].reshape(-1,3))
    return np.stack([one(m) for m in SUBSETS])


def scratch(y):
    """Reuse the full grid's issued prices. At tick t access only rows before t."""
    bank = net.members(y,net.GRID)
    q = mixed(y,bank)
    evidence = LOSS[np.where(y[:,None],q,65536-q)]
    past = np.zeros_like(evidence)
    past[1:] = evidence[:-1].cumsum(axis=0)
    laws = net.estimate(past)
    check(np.array_equal(laws[0],net.GRID[13]),"Wrong initial policy")
    online = net.members(y,laws[:,None,:])
    replay = bank[:,13:14].copy()
    for t in BOUNDARIES:
        if t>=len(y):
            break
        end = min(t+256,len(y))
        replay[t:end] = net.members(y[:end],laws[t:t+1])[t:end]
    outputs = np.column_stack((mixed(y,replay),mixed(y,online),mixture(y,q),q[:,13]))
    return outputs,np.asarray(sha(laws,"<i2"),dtype="S64")


def fragment(y,laws,query):
    """Only aggregate prices and commitments leave the private checkpoint."""
    idx = list(range(136)) if query else [*range(8),135]
    bank = net.members(y,laws[idx])
    q = mixed(y,bank)
    base,online_tag = scratch(y)
    actions = np.repeat(laws[:8],len(MODES),axis=0)
    modes = MODES*8
    if query:
        actions = np.vstack((actions,np.repeat(laws[ROUND[-1]:ROUND[-1]+1],3,axis=0)))
        modes += FINAL_MODES
    altered = mixed(y,net.members(y,actions,mode=modes))
    common = np.column_stack((q[:,-1],base))
    extra = np.concatenate((np.broadcast_to(common[:,None],(len(y),8,5)),q[:,:8,None],
                            altered[:,:80].reshape(len(y),8,10)),axis=2)
    subset = [*range(8),ROUND[-1]] if query else range(8)
    out = dict(extra=extra.transpose(1,0,2),online_tag=online_tag,
               member_tags=np.stack([tags(bank[:,i]) for i in subset]))
    if query:
        out.update(trace=home.price(y,q),tags=tags(q),final_controls=home.price(y,altered[:,-3:]),
                   final_tags=tags(altered[:,-3:]),envelope=envelope.measure(y,q[:,:135]),
                   changes=np.count_nonzero(np.diff(q[:,ROUND],axis=1),axis=0),
                   policy=np.array([sha(m,"<i2") for m in laws],dtype="S64"))
    return out


def remember(w,laws):
    """Seven fixed policies per fold, each scored with a clean state on 20 segments."""
    groups = ([(i,j) for i in range(9) if i!=w for j in (0,1)],[(w,0),(w,1)],[(w,6),(w,7)])
    result = np.zeros((7,3,16),dtype=np.int64)
    for k,group in enumerate(groups):
        for idx,(i,j) in enumerate(group):
            y = bits(PAST[i][j*128:(j+1)*128])
            q = mixed(y,net.members(y,laws[KEEP]))
            result[:,k,idx] = TARIFF[np.where(y[:,None],q,65536-q)-1].sum(axis=0)
    return dict(retention=result)


def start(train,old,past):
    global TRAIN,PRIOR,PAST
    worker_start()
    TRAIN,PRIOR,PAST = train,old,past


def build(job):
    w,signature,identity,support,query = job
    key = [signature,w,identity]
    laws = checkpoint(ROOT/f"fits-{w:02}.npz",key,lambda:dict(laws=all_fits(TRAIN,w)))["laws"]
    saved = checkpoint(ROOT/f"retention-{w:02}.npz",key,lambda:remember(w,laws))
    visits,receipts = [],[]
    for j,data in enumerate((support,query)):
        y = bits(data)
        rec = checkpoint(ROOT/f"fragment-{w:02}-{j}.npz",key+[j,sha(y,"u1")],
                         lambda:fragment(y,laws,j))
        visits.append(dict(y=y,extra=rec.pop("extra"),old=controls.record(y,PRIOR[w])))
        receipts.append(rec)
    a,b = receipts
    b["support_member_tags"] = a["member_tags"]
    b["online_tag"] = np.stack((a["online_tag"],b["online_tag"]))
    b.update(**saved,retention_tags=b["policy"][KEEP])
    check(np.array_equal(tags(visits[1]["extra"][:,:,5].T),b["tags"][:8]),"Foreign path drift")
    print("Verified home",w,flush=True)
    return b,visits


def prepare(data):
    old = controls.archived()
    signature = source_id()
    ctx = multiprocessing.get_context("fork")
    past = [buf[:1024] for buf in data]
    with ctx.Pool(4,initializer=worker_start) as pool:
        t = home.stack(pool.starmap(training,[(w,signature,buf) for w,buf in enumerate(past)]))
        pool.close()
        pool.join()
    print("Verified historical training on 72 segments",flush=True)
    identity = arrays_digest([t["training"]])
    a,b = OFFSETS
    def previous_models(chain,w,depth):
        if depth==0:
            return chain[0][w]
        return chain[0][w],previous_models(chain[2],w,depth-1)
    previous = [previous_models(old,w,10) for w in range(9)]
    jobs = [(w,signature,identity,buf[a:b],buf[b:b+200]) for w,buf in enumerate(data)]
    with ctx.Pool(4,initializer=start,initargs=(t["training"],previous,past)) as pool:
        rows = pool.map(build,jobs,chunksize=1)
        pool.close()
        pool.join()
    evidence,visits = zip(*rows,strict=True)
    return dict(**t,**home.stack(evidence)),visits,old


def fit(prepared,w,seed):
    return seed,controls.fit(prepared[2],w,seed)


def probe(prepared,rules,w,j,seed,y,native):
    row = prepared[1][w][j]
    index,old = rules
    check(index==seed and np.array_equal(row["y"],y),"Unexpected stream")
    extra = row["extra"][(seed-1)%8]
    q = np.column_stack((controls.forecasts(row["old"],old),extra))
    check(q.shape==(len(y),len(LABELS)-7),"Control inventory")
    correct = ((extra>=32768)==y[:,None]).cumsum(axis=0)[[199,799,1599]].T
    return q,dict(changed=np.count_nonzero(extra!=extra[:,5,None],axis=0),correct=correct)


def diagnostics(prepared):
    return prepared[0]


def history(extras,arrays):
    forward = extras["trace"][:,ROUND]
    refs = arrays["costs"][:,:,1,[268,269,270,271,272]].mean(axis=0)
    values = np.concatenate((forward,refs),axis=1)/[25,100,200]
    means = values.mean(axis=2)
    gains = -np.diff(means[:,:4],axis=1)
    omit = (gains.sum(axis=0)-gains)/8
    return dict(prefixes=values.mean(axis=0).tolist(),homes=means.tolist(),means=means.mean(axis=0).tolist(),
                adjacent=gains.mean(axis=0).tolist(),changes=extras["changes"].sum(axis=0).tolist(),
                omit_min=omit.min(axis=0).tolist(),omit_max=omit.max(axis=0).tolist())


if __name__=="__main__":
    extended.run(sys.modules[__name__])
