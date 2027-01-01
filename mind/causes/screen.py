"""Prequential home measurement of a transferred cause-birth decision."""
import multiprocessing
from pathlib import Path
import sys

import numpy as np

from causes import policies
from causes.score import LABELS,summarize
from hiring.controls import check
from hiring.run import worker_start
from innovation.screen import sha
from interleave import mix
from judge import causes,home
from judge.carry import MEMORYLESS
from span import density,screen as earlier

ROOT = Path("local/causes")
DEST = Path("causes/results")
OFFSETS = (10825,11025)
FILES = ("causes/SCREEN.md","causes/screen.py","causes/score.py","causes/policies.py",
         "judge/causes.py","span/screen.py","span/score.py","span/results/paths.npz",
         "span/results/summary.json","tests/test_causes_bank.py","tests/test_causes_screen.py",
         "tests/test_causes_policies.py","tests/test_causes_score.py",*earlier.FILES)
FIELDS = ("costs","hashes","states","rules","choices")
PRIVATE = np.tile(np.array([0,0,1],dtype=np.uint8),4)
STAGES = (8,16,32,64)


def work():
    w = range(2,34)
    t = 18*1600
    paired = 288*1600
    base = earlier.work()
    paths = 72*1024*5+18*1600*18
    return dict(native_visits=864,compared_packets=288*1600,training_segments=72,
                recipient_segments=18,configuration_terms=paths*32*4,
                candidate_codes=paths*32,background_codes=t*32,
                complete_updates=sum(reps*k*sum(n//s for s in w)
                                     for n,reps,k in ((1024,72,5),(1600,18,18))),
                decision_points=sum(reps*sum(k*s<n for k in STAGES for s in w)
                                    for n,reps in ((1024,72),(1600,18))),
                historical_prices=72*1024*32*5,grid_prices=t*32*9,
                private_terms=t*32*5,fitted_terms=paired*32*6,
                masks=18*4096,repriced=t*3,history_terms=36*1600*32,
                history_prices=36*1600,external_prices=paired*57,
                fits=144*2+36,permutations=144,
                span_likelihood_terms=base["likelihood_terms"],span_terms=t*32*5+paired*32*2,
                span_fits=144,**{key:base[key] for key in ("recurrence_bank","recurrence_terms",
                    "recurrence_fits","channel_codes","top_bank_terms","top_reindexed","top_suffix_codes",
                    "graph_edges","graph_padded","graph_fits","graph_private_prices","graph_terms")})


def choose(codes,indices,offset=0):
    columns = np.where(indices>0,indices+offset,0)
    return codes[:,np.arange(32),columns]


def record(y):
    codes,bins,stats = causes.bank(y)
    private = policies.picks(bins,PRIVATE)
    methods = [codes[:,:,j] for j in (17,0,18)]+[choose(codes,private)]
    fixed,left = density.best(y,methods)
    optimal,right = density.best(y,list(codes[:,:,:5].transpose(2,0,1)))
    exhaustive,search = policies.search(y,codes[:,:,:5],bins)
    grid = np.vstack((left,right))
    check(np.array_equal(grid[1],grid[4]),"One-cause price mismatch")
    controls = earlier.record(y)
    check(np.array_equal(mix.mixture(y,methods[0]),controls["controls"][0][:,0]),
          "Independent probability changed")
    old = dict(controls=controls["controls"],regular=controls["detail"][0],mixed=controls["mixed"])
    return dict(y=y,codes=codes,bins=bins,stats=stats,search=search,grid=grid,old=old,
                baseline=np.column_stack([mix.mixture(y,q) for q in methods]),
                hindsight=np.column_stack((fixed,optimal,exhaustive)))


def build(job):
    train,visits = job
    def bits(x):
        return np.unpackbits(np.frombuffer(x,dtype=np.uint8)).astype(np.int64)
    bins,prices = [],[]
    for source in train:
        y = bits(source)
        codes,b,_ = causes.bank(y,training=True)
        bins.append(b)
        prices.append(policies.prices(y,codes))
    return np.stack(bins),np.stack(prices),[record(bits(x)) for x in visits]


def archived():
    with np.load("carry/results/paths.npz",allow_pickle=False) as f:
        carry = f["training"][:,:,0]
    with np.load("edges/results/paths.npz",allow_pickle=False) as f:
        graph = earlier.previous.unpack(f["training"])
    with np.load("span/results/paths.npz",allow_pickle=False) as f:
        spans = f["training"][:,:,0]
    return spans,carry,graph


def prepare(data):
    jobs = [([s[k:k+128] for k in range(0,1024,128)],[s[j:j+200] for j in OFFSETS]) for s in data]
    old = archived()
    with multiprocessing.get_context("fork").Pool(4,initializer=worker_start) as pool:
        rows = pool.map(build,jobs,chunksize=1)
        pool.close()
        pool.join()
    bins,prices,visits = zip(*rows,strict=True)
    return (np.stack(bins),np.stack(prices)),visits,old


def fit(prepared,w,seed):
    (bins,prices),_,(spans,carry,graph) = prepared
    panel = (np.arange(9)!=w,(seed-1)%8)
    foreign = policies.fit(bins[panel],prices[panel])
    local = policies.fit(bins[w],prices[w])
    rules = np.stack([foreign,np.random.default_rng(seed).permutation(foreign),local])
    historical = carry[panel]
    return (rules,density.fit(spans[panel]),earlier.reduce.prior(historical),
            earlier.reduce.prior(historical[:,MEMORYLESS]),earlier.previous.tables.fit(graph[panel]))


def controls(y,row,weights):
    (foreign,independent),prior,small,graph_rule = weights
    q,a,b,cells,actions,graph = row["controls"]
    chosen = mix.mixture(y,earlier.previous.take(actions,graph_rule[cells]))
    spans = [mix.mixture(y,earlier.transfer(row["regular"],m)) for m in (independent,foreign)]
    return np.column_stack((a,mix.mixture(y,q[:,MEMORYLESS],small),b,mix.mixture(y,q,prior),
                            graph,chosen,*row["mixed"],*spans))


def forecasts(row,rules):
    y,codes = row["y"],row["codes"]
    selected = np.stack([policies.picks(row["bins"],rule) for rule in rules[0]])
    paths = [mix.mixture(y,choose(codes,ids)) for ids in selected]
    paths += [mix.mixture(y,choose(codes,selected[0],j)) for j in (4,8,12)]
    return np.column_stack((controls(y,row["old"],rules[1:]),row["baseline"],*paths,row["hindsight"])),dict(
        rules=rules[0],choices=selected.astype(np.uint8))


def probe(prepared,rules,w,j,seed,y,native):
    row = prepared[1][w][j]
    check(np.array_equal(row["y"],y),"Private input drift")
    return forecasts(row,rules)


def growth(training,w):
    bins,prices = [np.delete(a,w,axis=0) for a in training]
    return np.stack([policies.fit(bins[:,:2*g].reshape(-1,32,4),prices[:,:2*g].reshape(-1,32,5))
                     for g in range(1,5)])


def diagnostics(prepared):
    (bins,prices),rows,_ = prepared
    growing,hashes,changes,decisions = [],[],[],[]
    for w,(_,row) in enumerate(rows):
        y = row["y"]
        ids = np.stack([policies.picks(row["bins"],rule) for rule in growth((bins,prices),w)])
        q = np.column_stack([mix.mixture(y,choose(row["codes"],i)) for i in ids])
        decisions.append(ids)
        growing.append(home.price(y,q))
        hashes.append([sha(x,"<u2") for x in q.T])
        changes.append(np.count_nonzero(q[:,1:]!=q[:,:-1],axis=0))
    arrays = {k:np.asarray([[r[k] for r in pair] for pair in rows]) for k in ("bins","grid","search","stats")}
    return dict(training=prices,train_bins=bins,grown=np.asarray(growing),grown_hashes=np.asarray(hashes,dtype="S64"),
                changes=np.asarray(changes),grown_choices=np.asarray(decisions,dtype=np.uint8),**arrays)


def history(extras,arrays):
    rules = np.stack([growth((extras["train_bins"],extras["training"]),w) for w in range(9)])
    refs = arrays["costs"][0,:,1][:,[51,52,53,54,57]]
    values = np.concatenate((extras["grown"],refs),axis=1)/[25,100,200]
    means = values.mean(axis=2)
    gains = -np.diff(means[:,:4],axis=1)
    omit = (gains.sum(axis=0)-gains)/8
    ids = extras["grown_choices"]
    return dict(prefixes=values.mean(axis=0).tolist(),homes=means.tolist(),means=means.mean(axis=0).tolist(),
                adjacent=gains.mean(axis=0).tolist(),switches=(rules[:,1:]!=rules[:,:-1]).sum(axis=(0,2)).tolist(),
                choices=(ids[:,1:]!=ids[:,:-1]).sum(axis=(0,2)).tolist(),
                changes=extras["changes"].sum(axis=0).tolist(),omit_min=omit.min(axis=0).tolist(),
                omit_max=omit.max(axis=0).tolist())


if __name__=="__main__":
    home.run(sys.modules[__name__])
