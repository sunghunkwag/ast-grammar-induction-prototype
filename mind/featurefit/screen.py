"""Evaluate learned feature maps in the external home opportunity calculation."""
import multiprocessing
from pathlib import Path
import sys

import numpy as np

from compare import digest
from featurefit import controls
from featurefit.score import LABELS,summarize
from hiring.controls import check
from hiring.run import worker_start
from innovation.screen import arrays_digest,sha
from influence.screen import bits,checkpoint
from interleave.mix import mixture
from judge import extended,home,featurefit as net

ROOT = Path("local/featurefit")
DEST = Path("featurefit/results")
OFFSETS = (16825,17025)
FIELDS = ("costs","hashes","states","changed")
FILES = ("featurefit/SCREEN.md","featurefit/screen.py","featurefit/controls.py","featurefit/score.py",
         "judge/featurefit.py","tests/test_featurefit_screen.py","tests/test_featurefit_bank.py",
         "tests/test_featurefit_score.py",*extended.SOURCES,*controls.FILES)
SUBSETS = (*[1<<j for j in range(8)],*[m for m in range(1,256) if m.bit_count()%2==0],0)
ROUND = [SUBSETS.index(i) for i in (3,15,63,255)]
MODES = ("displaced","no_prefix","no_past","linear","no_update","permuted")
BOUNDARIES = tuple(range(256,1600,256))


def work():
    v,p = 18*1600,288*1600
    return dict(native_visits=864,compared_packets=p,external_prices=p*248,
                training_segments=72,training_maps=144,historical_adam_steps=144*8,
                historical_objective_width_ticks=144*9*1024*16,
                historical_scored_width_ticks=144*9*768*16,
                replay_prefixes=18*6,online_prefixes=18*6,
                replay_adam_steps=18*6*8,online_adam_steps=18*6,
                replay_objective_width_ticks=18*9*sum(BOUNDARIES)*16,
                online_objective_width_ticks=18*2*sum(BOUNDARIES)*16,
                prefix_rebuild_width_ticks=2*18*sum(BOUNDARIES)*16,
                recipient_segments=18,primary_maps=9*136,detached_maps=9*9,
                grid_prices=9*1600*136,grid_terms=9*1600*136*16,
                support_maps=9*9,transfer_bytes_per_fit=288,
                private_readout_scalars=13*152,
                paired_intervention_width_ticks=6*8*v*16,
                **controls.work())


def source_id():
    return home.version({k:digest(Path(k)) for k in (*home.COMMON,*FILES)})


def training(w,signature,data=None):
    def build():
        check(len(data)==1024,"Expected only historical bytes")
        fitted = [[net.fit(bits(data[i:i+128]),detached=flag) for flag in (False,True)]
                  for i in range(0,1024,128)]
        return dict(training=np.stack([[r[0] for r in row] for row in fitted]),
                    learning=np.stack([[r[1] for r in row] for row in fitted]))
    return checkpoint(ROOT/f"train-{w:02}.npz",[signature,w],None if data is None else build)


def fit_subset(training,w,mask,detached=False):
    check(0<=w<9 and mask in SUBSETS and training.shape==(9,8,2,12,12),"Unknown fit")
    if mask:
        chosen = [j for j in range(8) if mask>>j&1]
        rows = np.delete(training,w,axis=0)[:,chosen,int(detached)].reshape(-1,12,12)
    else:
        rows = training[w,:,int(detached)]
    check(rows.shape==(8*max(mask.bit_count(),1),12,12),"Exposure drift")
    return net.average(rows)


def all_fits(train,w):
    return np.stack([fit_subset(train,w,m) for m in SUBSETS]+
                    [fit_subset(train,w,m,True) for m in (*SUBSETS[:8],255)])


def start(train,prior):
    global TRAIN,PRIOR
    worker_start()
    TRAIN,PRIOR = train,prior


def mixed(y,bank):
    check(bank.ndim==3 and bank.shape[::2]==(len(y),16) and bank.dtype==np.int32
          and bank.min()>=512 and bank.max()<=65024,"Unexpected member forecast")
    return np.column_stack([mixture(y,np.ascontiguousarray(m))
                            for m in bank.transpose(1,0,2)]).astype(np.int32)


def tags(paths):
    return np.asarray([sha(col,"<u2") for col in paths.T],dtype="S64")


def replay(y,random,steps):
    """Refit before each new block. Keep width-mixing evidence from the actual past."""
    q = random.copy()
    ids = []
    for t in BOUNDARIES:
        if t>=len(y):
            break
        mat,_ = net.fit(y[:t],steps=steps,warmup=t//4)
        ids.append(sha(mat,"<i2"))
        end = min(t+256,len(y))
        q[t:end] = net.members(y[:end],mat[None])[t:end]
    return mixed(y,q)[:,0],np.array(ids,dtype="S64")


def fragment(y,laws,query):
    idx = list(range(145)) if query else [*range(8),135,*range(136,144)]
    bank = net.members(y,laws[idx])
    q = mixed(y,bank)
    local = q[:,135 if query else 8]
    detached = q[:,136:144] if query else q[:,9:]
    random = net.members(y,(net.initial()*4096).astype(np.int16)[None])
    offline,trained = replay(y,random,8)
    online,live = replay(y,random,1)
    raw = mixed(y,net.members(y,laws[:1],mode="raw"))[:,0]
    cold = mixed(y,random)[:,0]
    repeat = lambda m: np.broadcast_to(m[:,None],(len(y),8))
    others = [mixed(y,net.members(y,laws[:8],mode=kind)) for kind in MODES]
    extra = np.stack([repeat(raw),repeat(cold),repeat(local),repeat(offline),q[:,:8],
                      others[0],detached,*others[1:],repeat(online)],axis=-1).transpose(1,0,2)
    check(extra.shape==(8,len(y),13) and np.all(extra[:,:,10]==32768),"Intervention drift")
    which = [*range(8),ROUND[-1]] if query else range(8)
    member = np.stack([tags(bank[:,k]) for k in which])
    out = dict(extra=extra,member_tags=member,replay_tags=np.stack([trained,live]))
    if query:
        diff = laws[ROUND[1:]]!=laws[ROUND[:-1]]
        out.update(final_detached=home.price(y,q[:,-1:])[0],final_detached_tags=tags(q[:,-1:])[0],
                   policy=np.asarray([sha(m,"<i2") for m in laws[:136]],dtype="S64"),
                   trace=home.price(y,q[:,:136]),tags=tags(q[:,:136]),
                   changes=np.count_nonzero(np.diff(q[:,ROUND],axis=1),axis=0),
                   switches=diff.sum(axis=(1,2)))
    return out


def build(job):
    w,signature,identity,support,query = job
    laws = checkpoint(ROOT/f"fits-{w:02}.npz",[signature,w,identity],
                      lambda:dict(laws=all_fits(TRAIN,w)))["laws"]
    visits,receipts = [],[]
    for j,data in enumerate((support,query)):
        y = bits(data)
        rec = checkpoint(ROOT/f"fragment-{w:02}-{j}.npz",[signature,w,j,identity,sha(y,"u1")],
                         lambda:fragment(y,laws,j))
        visits.append(dict(y=y,extra=rec.pop("extra"),old=controls.record(y,PRIOR[w])))
        receipts.append(rec)
    a,b = receipts
    b["support_member_tags"] = a["member_tags"]
    b["replay_tags"] = np.stack((a["replay_tags"],b["replay_tags"]))
    check(np.array_equal(tags(visits[1]["extra"][:,:,4].T),b["tags"][:8]),"Foreign path drift")
    print("Verified home",w,flush=True)
    return b,visits


def prepare(data):
    old = controls.archived()
    signature = source_id()
    ctx = multiprocessing.get_context("fork")
    with ctx.Pool(4,initializer=worker_start) as pool:
        t = home.stack(pool.starmap(training,[(w,signature,buf[:1024]) for w,buf in enumerate(data)]))
        pool.close()
        pool.join()
    print("Verified historical training on 72 segments",flush=True)
    identity = arrays_digest([t["training"]])
    a,b = OFFSETS
    def previous_models(chain,w,depth):
        if depth==0:
            return chain[0][w]
        return chain[0][w],previous_models(chain[2],w,depth-1)
    previous = [previous_models(old,w,8) for w in range(9)]
    jobs = [(w,signature,identity,buf[a:b],buf[b:b+200]) for w,buf in enumerate(data)]
    with ctx.Pool(4,initializer=start,initargs=(t["training"],previous)) as pool:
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
    return q,dict(changed=np.count_nonzero(extra!=extra[:,4,None],axis=0))


def diagnostics(prepared):
    return prepared[0]


def history(extras,arrays):
    forward = extras["trace"][:,ROUND]
    refs = arrays["costs"][:,:,1,[242,243,244,245,254]].mean(axis=0)
    values = np.concatenate((forward,refs),axis=1)/[25,100,200]
    means = values.mean(axis=2)
    gains = -np.diff(means[:,:4],axis=1)
    omit = (gains.sum(axis=0)-gains)/8
    diff = extras["switches"]
    return dict(prefixes=values.mean(axis=0).tolist(),homes=means.tolist(),means=means.mean(axis=0).tolist(),
                adjacent=gains.mean(axis=0).tolist(),switches=diff.sum(axis=0).tolist(),
                rule_changes=(diff>0).sum(axis=0).tolist(),
                changes=extras["changes"].sum(axis=0).tolist(),omit_min=omit.min(axis=0).tolist(),
                omit_max=omit.max(axis=0).tolist())


if __name__=="__main__":
    extended.run(sys.modules[__name__])
