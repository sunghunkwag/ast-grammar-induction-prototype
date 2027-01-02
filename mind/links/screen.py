"""Price prequential forecasts from private graph links in the independent judge."""
import multiprocessing
from pathlib import Path
import sys

import numpy as np

from compare import digest
from hiring.controls import check
from hiring.run import worker_start
from innovation.screen import arrays_digest,sha
from influence.screen import bits,checkpoint
from interleave.mix import mixture
from judge import extended,home,links
from links import controls
from links.score import LABELS,summarize

ROOT = Path("local/links")
DEST = Path("links/results")
OFFSETS = (14825,15025)
FIELDS = ("costs","hashes","states","changed")
FILES = ("links/SCREEN.md","links/screen.py","links/controls.py","links/score.py",
         "judge/links.py","tests/test_links_screen.py","tests/test_links_bank.py",
         "tests/test_links_controls.py","tests/test_links_score.py",*extended.SOURCES,*controls.FILES)
SUBSETS = (*[1<<j for j in range(8)],*[m for m in range(1,256) if m.bit_count()%2==0],0)
ROUND = [SUBSETS.index(i) for i in (3,15,63,255)]


def work():
    v,p = 18*1600,288*1600
    w = np.arange(2,18)
    return dict(native_visits=864,compared_packets=p,training_segments=72,
                recipient_segments=18,external_prices=p*172,training_width_ticks=72*1024*16,
                training_events=int(72*(1024//w).sum()),fits=9*140,
                aggregated_tables=9*sum(8*max(1,m.bit_count()) for m in SUBSETS)+9*8*20,
                primary_laws=9*8,local_laws=9,grid_prices=9*1600*140,
                prefix_width_ticks=v*16,grid_terms=9*1600*140*16,
                fixed_member_prices=v*3*16,additional_member_prices=p*9*16,
                intervention_terms=p*12*16,support_audit_terms=9*1600*8*16,
                transfer_bytes_per_fit=16*16*5*2,training_count_bytes=72*16*16*5*2,
                **controls.work())


def source_id():
    return home.version({k:digest(Path(k)) for k in (*home.COMMON,*FILES)})


def training(w,signature,data=None):
    def build():
        check(len(data)==1024,"Expected only historical bytes")
        return dict(counts=np.stack([links.counts(bits(data[i:i+128]))
                                     for i in range(0,1024,128)]))
    return checkpoint(ROOT/f"train-{w:02}.npz",[signature,w],None if data is None else build)


def fit_subset(train,w,mask,growing=False):
    """Counts from past donors alone, or all eight historical local fragments for mask zero."""
    check(0<=w<9 and mask in SUBSETS,"Unregistered fit")
    selected = [i for i in range(8) if (mask>>i)&1]
    rows = train[np.arange(9)!=w][:,selected] if mask else train[w:w+1]
    counts = rows.sum(axis=(0,1),dtype=np.uint64)
    limit = (1024//np.arange(2,18))*60*8*max(1,len(selected))
    check(np.array_equal(counts.sum(axis=(1,2)),limit),"Changed volume or overflow")
    return links.normalize(counts,volume=1 if growing else max(1,len(selected)))


def start(train,prior):
    global TRAIN, PRIOR
    worker_start()
    TRAIN, PRIOR = train, prior


def record(y,f,laws,prior):
    fixed = links.fixed(f)
    q = np.stack([links.controls(f,laws[i%8],laws[135],i+1,cache=fixed)
                  for i in range(16)])
    check(q.dtype==np.int32 and q.shape==(16,len(y),12),"Wrong counterfactual inventory")
    return dict(y=y,extra=q,old=controls.record(y,prior))


def trajectories(f,laws):
    # Keep only aggregate losses and digests. Width paths remain private.
    y = f["y"]
    members = links.members(f,laws)
    check(members.shape==(len(y),140,16) and members.dtype==np.int32 and
          ((members>0)&(members<65536)).all(),"Wire path drift")
    q = np.column_stack([mixture(y,np.ascontiguousarray(members[:,k])) for k in range(140)])
    tags = np.array([[sha(path,"<u2") for path in members[:,k].T]
                     for k in (*range(8),ROUND[-1])],dtype="S64")
    diff = laws[ROUND[1:]]!=laws[ROUND[:-1]]
    return dict(policy=np.array([sha(m,"<u2") for m in laws[:136]],dtype="S64"),
                trace=home.price(y,q[:,:136]),tags=np.array([sha(p,"<u2") for p in q[:,:136].T],dtype="S64"),
                changes=np.count_nonzero(np.diff(q[:,ROUND],axis=1),axis=0),
                switches=diff.sum(axis=(1,2,3)),member_tags=tags,
                growing=home.price(y,q[:,136:]),
                growing_tags=np.array([sha(p,"<u2") for p in q[:,136:].T],dtype="S64"))


def all_fits(train,w):
    fitted = [fit_subset(train,w,m) for m in SUBSETS]
    growing = [fit_subset(train,w,SUBSETS[k],True) for k in ROUND]
    return np.stack(fitted+growing)


def build(job):
    w,signature,identity,support,query = job
    def solve():
        return dict(laws=all_fits(TRAIN,w))
    laws = checkpoint(ROOT/f"fits-{w:02}.npz",[signature,w,identity],solve)["laws"]
    visits = []
    for j,fragment in enumerate((support,query)):
        y = bits(fragment)
        f = links.features(y)
        if j==1:
            evidence = trajectories(f,laws)
            evidence["support_member_tags"] = support_tags
        else:
            support = links.members(f,laws[:8])
            support_tags = np.array([[sha(path,"<u2") for path in row.T]
                                     for row in support.transpose(1,0,2)],dtype="S64")
        visits.append(record(y,f,laws,PRIOR[w]))
        del f
    for i in range(16):
        check(sha(visits[1]["extra"][i,:,4],"<u2").encode()==evidence["tags"][i%8],
              "Transferred fit mismatch")
    print("Verified historical fits and recipient controls for home",w,flush=True)
    return evidence,visits


def prepare(data):
    old = controls.archived()
    signature = source_id()
    ctx = multiprocessing.get_context("fork")
    with ctx.Pool(4,initializer=worker_start) as pool:
        train = home.stack(pool.starmap(training,[(w,signature,buf[:1024]) for w,buf in enumerate(data)]))
        pool.close()
        pool.join()
    train = train["counts"]
    identity = arrays_digest([train])
    a,b = OFFSETS
    previous = [(old[0][w],(old[2][0][w],old[2][2][0][w])) for w in range(9)]
    jobs = [(w,signature,identity,buf[a:b],buf[b:b+200]) for w,buf in enumerate(data)]
    with ctx.Pool(4,initializer=start,initargs=(train,previous)) as pool:
        rows = pool.map(build,jobs,chunksize=1)
        pool.close()
        pool.join()
    evidence,visits = zip(*rows,strict=True)
    return dict(training=train,**home.stack(evidence)),visits,old


def fit(prepared,w,seed):
    return seed,controls.fit(prepared[2],w,seed)


def probe(prepared,rules,w,j,seed,y,native):
    row = prepared[1][w][j]
    index,old = rules
    check(index==seed and np.array_equal(row["y"],y),"Unexpected stream")
    extra = row["extra"][seed-1]
    q = np.column_stack((controls.forecasts(row["old"],old),extra))
    check(q.shape==(len(y),len(LABELS)-7),"Control inventory")
    return q,dict(changed=np.count_nonzero(extra!=extra[:,4,None],axis=0))


def diagnostics(prepared):
    return prepared[0]


def history(extras,arrays):
    forward = extras["trace"][:,ROUND]
    refs = arrays["costs"][:,:,1,167:171].mean(axis=0)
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
