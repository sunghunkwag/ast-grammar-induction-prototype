"""External competition among 256 private recurrences at 32 inferred widths."""
import json
import multiprocessing
from pathlib import Path
import sys

import numpy as np

from carry import reduce
from carry.score import LABELS,summarize
from hiring.controls import check
from hiring.run import worker_start
from innovation.screen import sha
from interleave import mix
from judge import home,roles
from judge.carry import MEMORYLESS,SUB,ADD,paths
from judge.interleave import bank
from pooling.tables import _UNIT

ROOT = Path("local/carry")
DEST = Path("carry/results")
FILES = ("carry/SCREEN.md","carry/screen.py","carry/reduce.py","carry/score.py",
         "judge/carry.py","judge/roles.py","judge/phrases.py","judge/pooling.py",
         "interleave/mix.py","judge/interleave.py","pooling/tables.py","interleave/results/summary.json",
         "tests/test_carry_bank.py","tests/test_carry_reduce.py",
         "tests/test_carry_score.py","tests/test_carry_screen.py")
FIELDS = ("costs","hashes","states","weights","small")
OFFSETS = (9625,9825)
CONTROLS = tuple(sorted((*MEMORYLESS,SUB,ADD)))


def work():
    ticks = 72*1024+18*1600
    return dict(native_visits=288*3,compared_packets=288*1600,training_segments=72,
                recipient_segments=18,bank_codes=2*ticks*256*32,width_terms=2*ticks*256*32,
                rule_codes=2*ticks*256,top_bank_terms=18*1600*4*64,
                top_reindexed=18*128*sum(range(13))*4*64,top_suffix_codes=18*1600*4,
                channel_codes=18*1600*224,priors=144*4+36,permutations=144,
                private_terms=18*1600*(16+256*2),uniform_terms=18*1600*256,
                online_terms=288*1600*(16+4*256),frozen_terms=288*1600*256,
                search_replay=18*1600*4,external_prices=288*1600*38,
                history_terms=36*1600*256,history_prices=36*1600)


def raw_bank(y,displaced):
    raw = np.empty((len(y),256,32),dtype=np.uint16)
    for i in range(32):
        raw[:,:,i] = paths(y,2+i,displaced)
    return raw


def best(widths,totals):
    idx = np.unravel_index(widths.argmin(),widths.shape)
    control = widths[list(CONTROLS)]
    j,k = np.unravel_index(control.argmin(),control.shape)
    return (CONTROLS[j],k),idx,totals.argmin(),widths[0].argmin()


def record(y):
    raw = raw_bank(y,False)
    q,widths,totals = reduce.collapse(y,raw)
    ref,opt,single,xor = best(widths,totals)
    hindsight = np.column_stack((raw[:,ref[0],ref[1]],raw[:,opt[0],opt[1]],
                                 q[:,single],raw[:,0,xor])).astype(np.int64)
    expected = [int(n)/_UNIT for n in (widths[ref],widths[opt],totals[single],widths[0,xor])]
    check(np.array_equal(mix.prices(y,hindsight),expected),"Oracle repricing mismatch")
    del raw
    displaced = reduce.collapse(y,raw_bank(y,True))[0]
    shared,split,phase = bank(y)
    top = roles.bank(y)[0][0,:,15]
    partial = q[:,MEMORYLESS]
    base = np.column_stack((top,mix.mixture(y,phase),mix.mixture(y,shared),mix.mixture(y,split),
                            q[:,0],q[:,SUB],q[:,ADD],partial,mix.mixture(y,partial)))
    private = np.column_stack((mix.frozen(q,np.full(256,1/256)),mix.mixture(y,q)))
    off = mix.mixture(y,displaced)
    return y,q,displaced,base,private,off,hindsight,widths,totals


def build(job):
    train,visits = job
    def bits(x):
        return np.unpackbits(np.frombuffer(x,dtype=np.uint8)).astype(np.int64)
    loss = []
    for fragment in train:
        y = bits(fragment)
        loss.append([reduce.collapse(y,raw_bank(y,b))[2] for b in (False,True)])
    return np.asarray(loss),[record(bits(x)) for x in visits]


def prepare(data):
    check(json.loads(Path("interleave/results/summary.json").read_text())["decision"]=="omit",
          "Conditional registration inactive")
    jobs = [([s[i:i+128] for i in range(0,1024,128)],[s[k:k+200] for k in OFFSETS]) for s in data]
    with multiprocessing.get_context("fork").Pool(4,initializer=worker_start) as pool:
        results = pool.map(build,jobs,chunksize=1)
        pool.close()
        pool.join()
    return np.stack([loss for loss,_ in results]),[records for _,records in results]


def fit(prepared,w,seed):
    return reduce.fit(prepared[0],w,seed)


def forecasts(row,rules):
    y,q,displaced,base,private,off,hindsight,_,_ = row
    weights,small = rules
    f,s,l,d = weights
    return np.column_stack((base,mix.mixture(y,q[:,MEMORYLESS],small),private,
                            mix.mixture(y,q,f),mix.mixture(y,q,s),mix.mixture(y,q,l),
                            mix.frozen(q,f),q[:,f.argmax()],mix.mixture(y,displaced,d),off,hindsight))


def probe(prepared,rules,w,j,seed,y,native):
    row = prepared[1][w][j]
    check(np.array_equal(y,row[0]),"Private input drift")
    return forecasts(row,rules),dict(weights=rules[0],small=rules[1])


def growth(loss,w):
    other = np.delete(loss[:,:,0],w,axis=0)
    return np.stack([reduce.prior(other[:,:2*g].reshape(-1,256)) for g in range(1,5)])


def diagnostics(prepared):
    loss,records = prepared
    grown = np.empty((9,4,3))
    hashes = np.empty((9,4),dtype="S64")
    changes = np.empty((9,3),dtype=np.int64)
    for w in range(9):
        y,p = records[w][1][:2]
        q = np.column_stack([mix.mixture(y,p,b) for b in growth(loss,w)])
        grown[w] = home.price(y,q)
        hashes[w] = [sha(t,"<u2") for t in q.T]
        changes[w] = (q[:,1:]!=q[:,:-1]).sum(axis=0)
    return dict(grown=grown,grown_hashes=hashes,changes=changes,training=loss,
                grid=np.asarray([[r[-2] for r in pair] for pair in records]),
                program=np.asarray([[r[-1] for r in pair] for pair in records]))


def history(extras,arrays):
    priors = np.stack([growth(extras["training"],w) for w in range(9)])
    refs = arrays["costs"][0,:,1][:,[33,11,12,10]]
    visits = np.concatenate((extras["grown"],refs),axis=1)/[25,100,200]
    means = visits.mean(axis=2)
    gains = -np.diff(means[:,:4],axis=1)
    omit = (gains.sum(axis=0)-gains)/8
    return dict(prefixes=visits.mean(axis=0).tolist(),homes=means.tolist(),
                means=means.mean(axis=0).tolist(),adjacent=gains.mean(axis=0).tolist(),
                switches=np.abs(np.diff(priors,axis=1)).sum(axis=2).mean(axis=0).tolist(),
                effective=(1/np.square(priors).sum(axis=2)).mean(axis=0).tolist(),
                changes=extras["changes"].sum(axis=0).tolist(),
                omit_min=omit.min(axis=0).tolist(),omit_max=omit.max(axis=0).tolist())


if __name__=="__main__":
    home.run(sys.modules[__name__])
