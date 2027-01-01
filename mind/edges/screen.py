"""Measure the charged opportunity of adaptive dependency graphs on home streams."""
import multiprocessing
from pathlib import Path
import sys

import numpy as np

from carry import reduce, screen as carry
from edges import tables
from edges.score import LABELS, summarize
from hiring.controls import check
from hiring.run import worker_start
from innovation.screen import sha
from interleave import mix
from judge import home, roles
from judge.carry import MEMORYLESS, SUB, ADD
from judge.edges import bank
from judge.interleave import bank as channels
from pooling.tables import _PRICES, _UNIT

ROOT = Path("local/edges")
DEST = Path("edges/results")
OFFSETS = (10025,10225)
FILES = ("edges/SCREEN.md","edges/screen.py","edges/score.py","edges/tables.py",
         "judge/edges.py","judge/interleave.py","judge/carry.py","judge/roles.py",
         "judge/phrases.py","judge/pooling.py","interleave/mix.py","carry/screen.py",
         "carry/score.py","carry/reduce.py","carry/results/paths.npz","carry/results/summary.json",
         "pooling/tables.py","tests/test_edges_screen.py","tests/test_edges_bank.py",
         "tests/test_edges_tables.py","tests/test_edges_score.py")
FIELDS = ("costs","hashes","states","rules","usage","structure")
WIDTHS = np.arange(2,34)
BASE = 1<<60


def work():
    ticks = 72*1024+18*1600
    valid = padded = 0
    for n,count in ((1024,72),(1600,18)):
        valid += count*sum(s+t%s for s in range(2,34) for t in range(n))
        padded += count*sum(((n+s-1)//s*s)*(2*s-1) for s in range(2,34))
    return dict(native_visits=864,compared_packets=288*1600,training_segments=72,
                recipient_segments=18,valid_edges=valid,padded_edges=padded,
                marginal=ticks*32,actions=ticks*32*5,training_prices=72*1024*32*5,
                online_prices=18*1600*32*5,search_cells=18*32*48,
                grid_prices=18*1600*32*7,audit_prices=18*1600*32*5,
                winner_prices=18*1600*2,private_graph_terms=18*1600*8*32,
                fitted_graph_terms=288*1600*4*32,graph_fits=144*2+36+72*2,shuffles=144+72,
                history_terms=36*1600*32,removed_terms=9*9*8*28*1600,
                external_prices=288*1600*42,history_prices=36*1600,
                removed_prices=9*9*8*1600,recurrence_bank=18*1600*32*256,
                recurrence_rules=18*1600*256,recurrence_private_terms=18*1600*(16+2*256),
                recurrence_fitted_terms=288*1600*(16+256),recurrence_fits=288,
                channel_codes=18*1600*224,top_bank_terms=18*1600*4*64,
                top_reindexed=18*128*sum(range(13))*4*64,top_suffix_codes=18*1600*4)


def pack(x):
    """Encode nonnegative Python integers without wrapping any 64-bit sums."""
    x = np.asarray(x,dtype=object)
    check(all(0<=int(v)<BASE**2 for v in x.flat),"Loss overflow")
    return np.stack((x%BASE,x//BASE),axis=-1).astype(np.uint64)


def unpack(x):
    check(x.dtype==np.uint64 and x.shape[-1]==2 and np.all(x<BASE),"Price encoding")
    a,b = x.astype(object).transpose(-1,*range(x.ndim-1))
    return a+b*BASE


def take(actions,indices):
    return np.take_along_axis(actions,indices[...,None].astype(np.int64),axis=2)[...,0]


def usage(ids,lags):
    """Count parent changes between successive visits to the same node."""
    lag = np.where(ids==0,0,np.where(ids==3,1,np.where(ids==2,lags[:,:,1],lags[:,:,0])))
    change = add = drop = replace = 0
    for i,w in enumerate(range(2,34)):
        before,after = lag[:-w,i],lag[w:,i]
        change += np.count_nonzero(before!=after)
        add += np.count_nonzero((before==0)&(after>0))
        drop += np.count_nonzero((before>0)&(after==0))
        replace += np.count_nonzero((before>0)&(after>0)&(before!=after))
    return np.bincount(ids.ravel().astype(int),minlength=5), [np.count_nonzero(lag==1),change,add,drop,replace]


def evidence(y,cells,actions):
    prices = np.zeros((32,48,5),dtype=np.uint64)
    for j in range(5):
        a = actions[:,:,j].astype(np.int64)
        np.add.at(prices[:,:,j],(np.arange(32),cells),_PRICES[np.where(y[:,None],a,65536-a)])
    return prices


def previous(y):
    q = reduce.collapse(y,carry.raw_bank(y,False))[0]
    shared,split,phase = channels(y)
    partial = q[:,MEMORYLESS]
    a = np.column_stack((roles.bank(y)[0][0,:,15],mix.mixture(y,phase),mix.mixture(y,shared),
                         mix.mixture(y,split),q[:,0],q[:,SUB],q[:,ADD],partial,mix.mixture(y,partial)))
    b = np.column_stack((mix.frozen(q,np.full(256,1/256)),mix.mixture(y,q)))
    return q,a,b


def record(y):
    cells,actions,rotated,match,positive,lags = bank(y)
    ids = tables.private(y,cells,actions)
    online = take(actions,ids)
    graph = np.column_stack([mix.mixture(y,m) for m in
                            [*actions.transpose(2,0,1),match,positive,online]])
    winners,grid,indices = tables.optimal(y,cells,actions,match,positive)
    prices = evidence(y,cells,actions)
    check(np.array_equal(prices.min(axis=-1).sum(axis=1),grid[:,7]),"Cell minimum changed")
    q,a,b = previous(y)
    check(np.array_equal(graph[:,0],q[:,0]),"Marginal and XOR differ")
    return dict(y=y,cells=cells,actions=actions,rotated=rotated,lags=lags,online=online,
                graph=graph,counts=usage(ids,lags),winners=winners,grid=grid,indices=indices,
                prices=prices,q=q,a=a,b=b)


def build(job):
    train,visits = job
    def bits(x):
        return np.unpackbits(np.frombuffer(x,dtype=np.uint8)).astype(np.int64)
    totals = []
    for source in train:
        y = bits(source)
        cells,actions = bank(y)[:2]
        totals.append(tables.totals(y,cells,actions))
    return np.stack(totals),[record(bits(x)) for x in visits]


def prepare(data):
    jobs = [([s[i:i+128] for i in range(0,1024,128)],[s[j:j+200] for j in OFFSETS]) for s in data]
    with np.load(carry.DEST/"paths.npz",allow_pickle=False) as f:
        historical = f["training"][:,:,0]
    with multiprocessing.get_context("fork").Pool(4,initializer=worker_start) as pool:
        results = pool.map(build,jobs,chunksize=1)
        pool.close()
        pool.join()
    return np.stack([x for x,_ in results]),[r for _,r in results],historical


def policies(training,w,seed):
    selected = training[np.arange(9)!=w,(seed-1)%8]
    rule = tables.fit(selected)
    return np.stack([rule,np.random.default_rng(seed).permutation(rule),tables.fit(training[w])]).astype(np.uint8)


def fit(prepared,w,seed):
    training,_,historical = prepared
    selected = historical[np.arange(9)!=w,(seed-1)%8]
    return policies(training,w,seed),reduce.prior(selected),reduce.prior(selected[:,MEMORYLESS])


def forecasts(row,rules):
    r,f,small = rules
    y,q = row["y"],row["q"]
    earlier = np.column_stack((row["a"],mix.mixture(y,q[:,MEMORYLESS],small),row["b"],mix.mixture(y,q,f)))
    predicted = []
    counts,struct = [row["counts"][0]],[row["counts"][1]]
    for rule in r:
        ids = rule[row["cells"]]
        u,s = usage(ids,row["lags"])
        counts.append(u)
        struct.append(s)
        predicted.append(mix.mixture(y,take(row["actions"],ids)))
    predicted.append(mix.mixture(y,take(row["rotated"],r[0][row["cells"]])))
    output = np.column_stack((earlier,row["graph"],*predicted,row["winners"]))
    return output,dict(rules=r,usage=np.array(counts,dtype=np.uint32),
                       structure=np.array(struct,dtype=np.uint32))


def probe(prepared,rules,w,j,seed,y,native):
    row = prepared[1][w][j]
    check(np.array_equal(row["y"],y),"Recipient drift")
    return forecasts(row,rules)


def growth(training,w):
    other = np.delete(training,w,axis=0)
    return np.stack([tables.fit(other[:,:2*g].reshape(-1,48,5)) for g in range(1,5)]).astype(np.uint8)


def diagnostics(prepared):
    training,rows,_ = prepared
    grown,changes,hashes,removed,rhash = [],[],[],[],[]
    for w,(_,row) in enumerate(rows):
        y = row["y"]
        def path(rule):
            return take(row["actions"],rule[row["cells"]])
        q = np.column_stack([mix.mixture(y,path(rule)) for rule in growth(training,w)])
        grown.append(home.price(y,q))
        hashes.append([sha(x,"<u2") for x in q.T])
        changes.append(np.count_nonzero(q[:,1:]!=q[:,:-1],axis=0))
        widths = [row["online"]]+[path(policies(training,w,i)[0]) for i in range(1,9)]
        codes = np.column_stack([mix.mixture(y,a[:,WIDTHS%8!=r]) for a in widths for r in range(8)])
        removed.append(home.price(y,codes).reshape(9,8,3))
        rhash.append([sha(x,"<u2") for x in codes.T])
    return dict(training=pack(training),grown=np.asarray(grown),changes=np.asarray(changes),
                grown_hashes=np.asarray(hashes,dtype="S64"),removed=np.asarray(removed),
                removed_hashes=np.asarray(rhash,dtype="S64").reshape(9,9,8),
                grid=np.array([[r["grid"] for r in pair] for pair in rows],dtype=np.uint64),
                prices=np.array([[r["prices"] for r in pair] for pair in rows],dtype=np.uint64),
                indices=np.array([[r["indices"] for r in pair] for pair in rows],dtype=np.uint8))


def history(extras,arrays):
    training = unpack(extras["training"])
    rules = np.stack([growth(training,w) for w in range(9)])
    fixed = arrays["costs"][0,:,1][:,[42,41,38,33]]
    values = np.concatenate((extras["grown"],fixed),axis=1)/[25,100,200]
    rates = values.mean(axis=2)
    gains = -np.diff(rates[:,:4],axis=1)
    omit = (gains.sum(axis=0)-gains)/8
    return dict(prefixes=values.mean(axis=0).tolist(),homes=rates.tolist(),means=rates.mean(axis=0).tolist(),
                adjacent=gains.mean(axis=0).tolist(),switches=(rules[:,1:]!=rules[:,:-1]).sum(axis=(0,2)).tolist(),
                changes=extras["changes"].sum(axis=0).tolist(),omit_min=omit.min(axis=0).tolist(),
                omit_max=omit.max(axis=0).tolist())


if __name__=="__main__":
    home.run(sys.modules[__name__])
