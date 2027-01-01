"""Charged home comparison for group changes with learned transition dynamics."""
import multiprocessing
from pathlib import Path
import sys

import numpy as np

from carry import reduce
from edges import screen as previous
from hiring.controls import check
from hiring.run import worker_start
from innovation.screen import sha
from interleave import mix
from judge import home, span
from judge.carry import MEMORYLESS
from span import density
from span.score import LABELS, summarize

ROOT = Path("local/span")
DEST = Path("span/results")
OFFSETS = (10425,10625)
FILES = ("span/SCREEN.md","span/screen.py","span/score.py","span/density.py","judge/span.py",
         "edges/screen.py","edges/score.py","edges/tables.py","judge/edges.py",
         "edges/results/paths.npz","edges/results/summary.json","judge/interleave.py",
         "judge/carry.py","judge/roles.py","judge/phrases.py","judge/pooling.py",
         "interleave/mix.py","carry/screen.py","carry/score.py","carry/reduce.py",
         "carry/results/paths.npz","carry/results/summary.json","pooling/tables.py",
         "tests/test_span_screen.py","tests/test_span_bank.py","tests/test_span_score.py",
         "tests/test_span_density.py")
FIELDS = ("costs","hashes","states","matrices","grid")
STRENGTHS = (.25,.5,.75)


def work():
    n = 1600
    w = range(2,34)
    t = 18*n
    all_visits = 288*n
    return dict(native_visits=864,compared_packets=288*n,training_segments=72,recipient_segments=18,
                full_groups=sum(reps*sum(length//s for s in w) for length,reps in ((1024,144),(n,72))),
                transitions=sum(reps*sum(length//s-1 for s in w) for length,reps in ((1024,144),(n,72))),
                likelihood_terms=72*sum(((n+s-1)//s*s)*(s+1)*4*2 for s in w),
                prior_fits=144*3+36,shuffles=144,private_width_codes=t*5*32,
                fitted_width_codes=all_visits*8*32,history_width_codes=36*n*32,
                history_prices=36*n,external_prices=all_visits*52,
                grid_prices=all_visits*32*10,repriced=all_visits*2,
                recurrence_bank=t*32*256,recurrence_terms=t*(16+2*256)+all_visits*(16+256),
                recurrence_fits=288,channel_codes=t*224,top_bank_terms=t*4*64,
                top_reindexed=18*128*sum(range(13))*4*64,top_suffix_codes=t*4,
                graph_edges=18*sum(s+j%s for s in w for j in range(n)),
                graph_padded=18*sum(((n+s-1)//s*s)*(2*s-1) for s in w),
                graph_fits=144,graph_private_prices=t*32*5,graph_terms=(t*8+all_visits)*32)


def controls(y):
    q,a,b = previous.previous(y)
    cells,actions,_,match,positive,_ = previous.bank(y)
    online = previous.take(actions,previous.tables.private(y,cells,actions))
    simple = [*actions.transpose(2,0,1),match,positive,online]
    graph = np.column_stack([mix.mixture(y,m) for m in simple])
    check(np.array_equal(graph[:,0],q[:,0]),"Graph marginal mismatch")
    return q,a,b,cells,actions,graph


def record(y):
    fixed = []
    detail = []
    for layout in ("adaptive","arrival","reverse","random"):
        _,prior,likelihood,online = span.bank(y,layout)
        fixed.append(density.wire(likelihood,np.full(4,.25)))
        if layout=="adaptive":
            fixed.append(density.wire(likelihood,online))
        if layout in ("adaptive","random"):
            detail.append((prior,likelihood))
    return dict(y=y,detail=detail,fixed=fixed,mixed=[mix.mixture(y,m) for m in fixed],controls=controls(y))


def build(job):
    training,visits = job
    def bits(x):
        return np.unpackbits(np.frombuffer(x,dtype=np.uint8)).astype(np.int64)
    tables = np.array([[span.train(bits(f),layout) for layout in ("adaptive","random")] for f in training])
    return tables,[record(bits(x)) for x in visits]


def prepare(data):
    jobs = [([s[k:k+128] for k in range(0,1024,128)],[s[j:j+200] for j in OFFSETS]) for s in data]
    with np.load("carry/results/paths.npz",allow_pickle=False) as f:
        carry = f["training"][:,:,0]
    with np.load("edges/results/paths.npz",allow_pickle=False) as f:
        graph = previous.unpack(f["training"])
    with multiprocessing.get_context("fork").Pool(4,initializer=worker_start) as pool:
        rows = pool.map(build,jobs,chunksize=1)
        pool.close()
        pool.join()
    return np.stack([x for x,_ in rows]),[r for _,r in rows],carry,graph


def matrices(train,w,seed):
    panel = train[np.arange(9)!=w,(seed-1)%8]
    foreign,independent = density.fit(panel[:,0])
    local = density.fit(train[w,:,0])[0]
    random = density.fit(panel[:,1])[0]
    shuffle = foreign[:,np.random.default_rng(seed).permutation(4)]
    return np.stack([independent,foreign,shuffle,local,random])


def fit(prepared,w,seed):
    train,_,carry,graph = prepared
    selector = (np.arange(9)!=w,(seed-1)%8)
    panel = carry[selector]
    return (matrices(train,w,seed),reduce.prior(panel),reduce.prior(panel[:,MEMORYLESS]),
            previous.tables.fit(graph[selector]))


def transfer(detail,matrix,strength=1.):
    prior,likelihood = detail
    return density.wire(likelihood,density.weights(prior,matrix,strength))


def forecasts(row,rules):
    weights,f,small,graph_rule = rules
    y = row["y"]
    q,a,b,cells,actions,graph = row["controls"]
    chosen = mix.mixture(y,previous.take(actions,graph_rule[cells]))
    controls = np.column_stack((a,mix.mixture(y,q[:,MEMORYLESS],small),b,mix.mixture(y,q,f),graph,chosen))
    regular,random = row["detail"]
    fitted = [transfer(regular,m) for m in weights[:4]]+[transfer(random,weights[4])]
    fitted.extend(transfer(regular,weights[1],a) for a in STRENGTHS)
    baseline,left = density.best(y,[*row["fixed"],fitted[0]])
    optimum,right = density.best(y,[fitted[1],*fitted[5:]])
    actual = np.column_stack([controls,*row["mixed"],*[mix.mixture(y,p) for p in fitted],baseline,optimum])
    return actual,dict(matrices=weights,grid=np.vstack((left,right)))


def probe(prepared,rules,w,j,seed,y,native):
    row = prepared[1][w][j]
    check(np.array_equal(row["y"],y),"Changed fragment")
    return forecasts(row,rules)


def growth(training,w):
    eligible = training[np.arange(9)!=w,:,0]
    return np.stack([density.fit(eligible[:,:2*g].reshape(-1,32,4,4))[0] for g in range(1,5)])


def diagnostics(prepared):
    training,rows,_,_ = prepared
    growing,hashes,changes = [],[],[]
    for w,(_,row) in enumerate(rows):
        y = row["y"]
        codes = np.column_stack([mix.mixture(y,transfer(row["detail"][0],m)) for m in growth(training,w)])
        growing.append(home.price(y,codes))
        hashes.append([sha(x,"<u2") for x in codes.T])
        changes.append(np.count_nonzero(codes[:,1:]!=codes[:,:-1],axis=0))
    return dict(training=training,grown=np.asarray(growing),grown_hashes=np.asarray(hashes,dtype="S64"),
                changes=np.asarray(changes))


def history(extras,arrays):
    rules = np.stack([growth(extras["training"],w) for w in range(9)])
    refs = arrays["costs"][0,:,1][:,[44,45,46,47,48,52]]
    values = np.concatenate((extras["grown"],refs),axis=1)/[25,100,200]
    means = values.mean(axis=2)
    gains = -np.diff(means[:,:4],axis=1)
    omit = (gains.sum(axis=0)-gains)/8
    return dict(prefixes=values.mean(axis=0).tolist(),homes=means.tolist(),means=means.mean(axis=0).tolist(),
                adjacent=gains.mean(axis=0).tolist(),switches=np.abs(np.diff(rules,axis=1)).sum(axis=(2,3)).mean(axis=0).tolist(),
                matrices=rules.mean(axis=0).tolist(),changes=extras["changes"].sum(axis=0).tolist(),
                omit_min=omit.min(axis=0).tolist(),omit_max=omit.max(axis=0).tolist())


if __name__=="__main__":
    home.run(sys.modules[__name__])
