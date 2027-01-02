"""Reconstruct all previous forward paths using their original training segments."""
import numpy as np

from consolidation import screen as prior
from hiring.controls import check
from interleave import mix
from judge import consolidation

LABELS = prior.LABELS[:114]
FILES = (*prior.FILES,"consolidation/results/paths.npz","consolidation/results/summary.json")


def archived():
    with np.load(prior.DEST/"paths.npz",allow_pickle=False) as f:
        training = f["training"]
    check(training.shape==(9,8,256) and training.dtype==np.uint64,"Wrong historical grid")
    return dict(training=training),None,prior.controls.archived()


def fit(old,w,seed):
    return prior.fit(old,w,seed)


def record(y):
    row = consolidation.bank(y)
    table = np.column_stack([mix.mixture(y,np.ascontiguousarray(row["codes"][:,:,m]))
                             for m in range(256)]).astype(np.int32)
    old = prior.controls.record(y)
    check(np.array_equal(row["immediate"],old["row"]["codes"][:,:,3]) and
          np.array_equal(row["stats"],old["row"]["stats"]),"Greedy archive drift")
    return dict(y=y,old=old,table=table,private=mix.mixture(y,table))


def forecasts(row,rules):
    decisions,old = rules
    table = row["table"]
    return np.column_stack((prior.controls.forecasts(row["old"],old),table[:,[0,255,240]],
                            row["private"],table[:,decisions]))


def work():
    v = 18*1600
    return dict(consolidation_width_ticks=v*32,consolidation_bank_codes=v*32*257,
                consolidation_terms=v*32*256,consolidation_private_terms=v*256,
                consolidation_fits=144*2,consolidation_permutations=144,
                consolidation_fit_prices=144*2*8*256,**prior.controls.work())
