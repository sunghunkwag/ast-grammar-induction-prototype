"""Home-only opportunity study for locally reassigned lag roles."""
import json
import multiprocessing
from pathlib import Path
import sys

import numpy as np

from hiring.controls import check
from hiring.run import worker_start
from innovation.screen import sha
from judge import home
from judge.roles import bank
from roles import tables
from roles.score import LABELS,summarize

ROOT = Path("local/roles")
DEST = Path("roles/results")
FILES = ("roles/SCREEN.md","roles/screen.py","roles/score.py","roles/tables.py",
         "judge/roles.py","judge/phrases.py","judge/pooling.py","pooling/tables.py",
         "phrases/results/summary.json","tests/test_roles_bank.py","tests/test_roles_tables.py",
         "tests/test_roles_score.py","tests/test_roles_screen.py")
FIELDS = ("costs","hashes","states","rules","actions")
OFFSETS = (8825,9025)
BANKS = (0,1,2,0,0,0,3,0)


def work():
    ticks = 72*1024+18*1600
    blocks = 72*8+18*13
    past = 128*(72*sum(range(8))+18*sum(range(13)))
    return dict(native_visits=288*3,compared_packets=288*1600,training_segments=72,
                recipient_segments=18,ranking_scores=blocks*64,ranking_pairs=past*64,
                reindexed_entries=4*64*past,bank_codes=4*64*ticks,suffix_codes=4*ticks,
                fit_prices=72*1024*64*4,private_prices=18*1600*64,
                panel_fits=144*6,permutations=144,history_fits=36,
                oracle_prices=288*1600*2*64,oracle_replay=288*6*1600,
                path_prices=288*1600*44,history_prices=36*1600)


def build(job):
    train,visits = job
    def bits(x):
        return np.unpackbits(np.frombuffer(x,dtype=np.uint8)).astype(np.int64)
    loss = []
    for fragment in train:
        y = bits(fragment)
        q,cells,_,_ = bank(y)
        loss.append([tables.totals(tables.block_costs(y,row),c)
                     for row,c in zip(q,cells,strict=True)])
    records = []
    for fragment in visits:
        y = bits(fragment)
        q,cells,lags,suffix = bank(y)
        private = tables.private(tables.block_costs(y,q[0]),cells[0])
        records.append((y,q,cells,lags,suffix,private))
    return np.asarray(loss),records


def prepare(data):
    check(json.loads(Path("phrases/results/summary.json").read_text())["decision"]=="omit",
          "Conditional registration inactive")
    jobs = [([s[i:i+128] for i in range(0,1024,128)],[s[k:k+200] for k in OFFSETS]) for s in data]
    with multiprocessing.get_context("fork").Pool(4,initializer=worker_start) as pool:
        results = pool.map(build,jobs,chunksize=1)
        pool.close()
        pool.join()
    return np.stack([loss for loss,_ in results]),[records for _,records in results]


def fit(prepared,w,seed):
    rules,constant = tables.fit(prepared[0],w,seed)
    return np.vstack((rules,np.full(16,constant,dtype=np.uint8)))


def forecasts(record,rules,delayed):
    y,q,cells,_,suffix,private = record
    actions = np.stack([private,*[row[cells[b]] for row,b in zip(rules,BANKS[1:],strict=True)]])
    t = np.arange(len(y))
    codes = [q[b,t,act[t//128]] for b,act in zip(BANKS,actions,strict=True)]
    paths = np.column_stack((suffix,q[0][:,[0,1,3,7,15,31,63]],*codes))
    forward = np.stack((paths,(paths+delayed[:,None]+1)//2),axis=2).reshape(len(y),38)
    replay,hindsight = tables.optimal(y,q[0],cells[0],delayed)
    return np.column_stack((forward,replay)),np.vstack((actions,hindsight))


def probe(prepared,rules,w,j,seed,y,native):
    record = prepared[1][w][j]
    check(np.array_equal(y,record[0]),"Private stream drift")
    paths,actions = forecasts(record,rules,native[:,1])
    return paths,dict(rules=rules,actions=actions)


def growth(loss,w):
    other = np.delete(loss[:,:,0],w,axis=0).astype(object)
    return np.stack([other[:,:2*g].sum(axis=(0,1)).argmin(axis=1)
                     for g in range(1,5)]).astype(np.uint8)


def diagnostics(prepared):
    loss,records = prepared
    cells = np.asarray([[row[2] for row in rows] for rows in records],dtype=np.uint8)
    lags = np.asarray([[row[3] for row in rows] for rows in records],dtype=np.uint8)
    grown = np.empty((9,4,3))
    hashes = np.empty((9,4),dtype="S64")
    changes = np.empty((9,3),dtype=np.int64)
    t = np.arange(1600)
    for w in range(9):
        y,q = records[w][1][:2]
        act = growth(loss,w)[:,cells[w,1,0]]
        paths = q[0,t,act[:,t//128]].T
        grown[w] = home.price(y,paths)
        hashes[w] = [sha(row,"<u2") for row in paths.T]
        changes[w] = (paths[:,1:]!=paths[:,:-1]).sum(axis=0)
    return dict(grown=grown,grown_hashes=hashes,changes=changes,training=loss,cells=cells,lags=lags)


def history(extras,arrays):
    rules = np.stack([growth(extras["training"],w) for w in range(9)])
    refs = arrays["costs"][0,:,1][:,[29,17,21,27]]
    visits = np.concatenate((extras["grown"],refs),axis=1)/[25,100,200]
    means = visits.mean(axis=2)
    gains = -np.diff(means[:,:4],axis=1)
    omit = (gains.sum(axis=0)-gains)/8
    return dict(prefixes=visits.mean(axis=0).tolist(),homes=means.tolist(),
                means=means.mean(axis=0).tolist(),adjacent=gains.mean(axis=0).tolist(),
                switches=(rules[:,1:]!=rules[:,:-1]).sum(axis=(0,2)).tolist(),
                changes=extras["changes"].sum(axis=0).tolist(),
                omit_min=omit.min(axis=0).tolist(),omit_max=omit.max(axis=0).tolist())


if __name__=="__main__":
    home.run(sys.modules[__name__])
