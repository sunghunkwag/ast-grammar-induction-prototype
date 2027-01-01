"""Exact tree and subset comparisons on private raw-bit histories."""
from pathlib import Path
import sys

import numpy as np

from branching.score import LABELS, summarize
from branching.trees import layout, fixed_program
from hiring.controls import check
from innovation.screen import sha
from judge import home
from judge.branching import costs, forecast
from judge.cycle import LOSS

ROOT = Path("local/branching")
DEST = Path("branching/results")
FILES = ("branching/SCREEN.md","branching/screen.py","branching/score.py","branching/trees.py",
         "judge/branching.py","tests/test_branching_counts.py","tests/test_branching_score.py",
         "tests/test_branching_trees.py","tests/test_branching_screen.py")
FIELDS = ("costs","hashes","states","programs","occupancy")
OFFSETS = (7225,7425)
UNIT = 1 << 49


def work():
    fits = 18+9+72+36
    return dict(native_visits=288*3, compared_packets=288*1600, training_segments=72,
                recipient_segments=18, table_codes=2517*(72*1024+18*1600),
                fits=fits, fixed_candidates=fits*2517, split_candidates_per_strategy=fits*65456,
                replay_codes=288*15*1600, history_codes=36*1600)


def encode(program):
    """Store the lag only at internal nodes in breadth-first heap order."""
    result = np.zeros(15,dtype=np.uint8)
    def visit(tree,i,used):
        if tree:
            lag,left,right = tree
            check(i<15 and 1<=lag<=16 and lag not in used,"Invalid query")
            result[i] = lag
            visit(left,2*i+1,used|{lag})
            visit(right,2*i+2,used|{lag})
    visit(program,0,set())
    return result


def permute(tree,permutation):
    if not tree:
        return ()
    k,left,right = tree
    return (int(permutation[k-1]),permute(left,permutation),permute(right,permutation))


def bits(data):
    return np.unpackbits(np.frombuffer(data,dtype=np.uint8)).astype(np.int64)


def pooled(rows):
    # Up to 65536 bits. A single segment fits uint64, a sum of segments may not.
    return np.sum(rows,axis=0,dtype=object)


def prepare(data):
    grid = layout()
    check(grid.size==34113 and len(grid.subsets)==2517,"Wrong lag inventory")
    training = np.empty((9,8,grid.size),dtype=np.uint64)
    records,local = [],[]
    for w,stream in enumerate(data):
        for j in range(8):
            y = bits(stream[128*j:128*(j+1)])
            training[w,j] = costs(y,grid)
        local.append(grid.solve(pooled(training[w]))["exact"][0])
        rows = []
        for offset in OFFSETS:
            y = bits(stream[offset:offset+200])
            rows.append((y,grid.solve(costs(y,grid))))
        records.append(rows)
    foreign,history = [],[]
    # Every fit starts by excluding the destination. No private query enters it.
    for w in range(9):
        others = np.delete(training,w,axis=0)
        panels = [pooled(others[:,j]) for j in range(8)]
        foreign.append([grid.solve(row) for row in panels])
        cumulative = np.zeros(grid.size,dtype=object)
        rounds = []
        for j,row in enumerate(panels):
            cumulative += row
            if j%2:
                rounds.append(grid.solve(cumulative)["exact"][0])
        history.append(rounds)
    return records,local,foreign,history


def triple(solution):
    return [solution[k][0] for k in ("fixed","greedy","exact")]


def fit(prepared,w,seed):
    records,local,foreign,_ = prepared
    shared = triple(foreign[w][(seed-1)%8])
    null = permute(shared[-1],np.random.default_rng(seed).permutation(np.arange(1,17)))
    suffixes = [fixed_program(tuple(range(1,n+1))) for n in range(5)]
    return suffixes+triple(records[w][0][1])+shared+[null,local[w]]


def exact_price(y,q):
    return sum(int(v*UNIT) for v in LOSS[np.where(y,q,65536-q)])


def probe(prepared,bank,w,j,seed,y,native):
    original,best = prepared[0][w][j]
    check(np.array_equal(y,original),"Changed stream")
    programs = bank+[best["fixed"][0],best["exact"][0]]
    q = np.empty((1600,15),dtype=np.int64)
    occupancy = np.empty((15,2),dtype=np.int64)
    for i,tree in enumerate(programs):
        code,leaf = forecast(y,tree)
        q[:,i] = code
        occupancy[i] = len(np.unique(leaf)),np.bincount(leaf).max()
    for i,name in ((13,"fixed"),(14,"exact")):
        check(exact_price(y,q[:,i])==best[name][1],"Replay disagrees with optimum")
    if j==0:
        for i,name in enumerate(("fixed","greedy","exact"),5):
            check(exact_price(y,q[:,i])==best[name][1],"Support replay drift")
    return q,dict(programs=np.stack([encode(t) for t in programs]),occupancy=occupancy)


def diagnostics(prepared):
    records,_,_,rounds = prepared
    grown = np.empty((9,4,3))
    hashes = np.empty((9,4),dtype="S64")
    programs = np.empty((9,4,15),dtype=np.uint8)
    changes = np.empty((9,3),dtype=np.int64)
    for w in range(9):
        y = records[w][1][0]
        q = np.stack([forecast(y,t)[0] for t in rounds[w]],axis=1)
        grown[w] = home.price(y,q)
        hashes[w] = [sha(row,"<u2") for row in q.T]
        programs[w] = [encode(t) for t in rounds[w]]
        changes[w] = (q[:,1:]!=q[:,:-1]).sum(axis=0)
    return dict(grown=grown,grown_hashes=hashes,grown_programs=programs,changes=changes)


def history(extras,arrays):
    # Four rounds, support, historical local, hindsight fixed, hindsight tree.
    controls = arrays["costs"][0,:,1][:,[14,19,20,21]]
    visits = np.concatenate((extras["grown"],controls),axis=1)/[25,100,200]
    means = visits.mean(axis=2)
    gains = -np.diff(means[:,:4],axis=1)
    omit = (gains.sum(axis=0)-gains)/8
    progs = extras["grown_programs"]
    return dict(prefixes=visits.mean(axis=0).tolist(), homes=means.tolist(),
                means=means.mean(axis=0).tolist(), adjacent=gains.mean(axis=0).tolist(),
                switches=(progs[:,1:]!=progs[:,:-1]).any(axis=2).sum(axis=0).tolist(),
                changes=extras["changes"].sum(axis=0).tolist(),
                omit_min=omit.min(axis=0).tolist(),omit_max=omit.max(axis=0).tolist())


if __name__=="__main__":
    home.run(sys.modules[__name__])
