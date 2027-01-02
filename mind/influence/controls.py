"""Reconstruct all previous forward paths using their original training segments."""
import numpy as np

from branching_memory import screen as prior
from hiring.controls import check
from interleave import mix
from judge import branching_memory

LABELS = prior.LABELS[:125]
FILES = (*prior.FILES,"branching_memory/results/paths.npz","branching_memory/results/summary.json")


def archived():
    with np.load(prior.DEST/"paths.npz",allow_pickle=False) as f:
        training = f["training"]
    check(training.shape==(9,8,16) and training.dtype==np.uint64,"Wrong historical grid")
    return dict(training=training),None,prior.controls.archived()


def fit(old,w,seed):
    return prior.fit(old,w,seed)


def record(y):
    row = branching_memory.bank(y)
    table = np.column_stack([mix.mixture(y,np.ascontiguousarray(row["codes"][:,:,m]))
                             for m in range(16)]).astype(np.int32)
    old = prior.controls.record(y)
    check(np.array_equal(row["codes"][:,:,0],old["old"]["row"]["codes"][:,:,3]),"Greedy archive drift")
    return dict(y=y,old=old,table=table,private=mix.mixture(y,table))


def forecasts(row,rules):
    decisions,old = rules
    table = row["table"]
    return np.column_stack((prior.controls.forecasts(row["old"],old),table[:,[0,15,12]],
                            row["private"],table[:,decisions]))


def work():
    v = 18*1600
    return dict(branch_width_ticks=v*32,branch_bank_codes=v*32*16,
                branch_terms=v*32*16,branch_scheduled_parent_ticks=(v*32-18*560)*16*2,
                branch_private_terms=v*16,branch_fits=144*2,branch_permutations=144,
                branch_fit_prices=144*2*8*16,**prior.controls.work())
