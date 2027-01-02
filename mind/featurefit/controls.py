"""Rebuild the preceding 242 trajectories from their original training receipts."""
import numpy as np

from hiring.controls import check
from ridge import screen as prior
from judge import ridge

LABELS = prior.LABELS
FILES = (*prior.FILES,"ridge/results/paths.npz","ridge/results/summary.json")


def archived():
    with np.load(prior.DEST/"paths.npz",allow_pickle=False) as f:
        samples = f["training"]
    check(samples.shape==(9,8,152,17) and samples.dtype==np.int64,"Unexpected Ridge training")
    return np.stack([prior.all_fits(samples,w) for w in range(9)]),None,prior.controls.archived()


def fit(old,w,seed):
    return prior.fit(old,w,seed)


def record(y,previous):
    laws,earlier = previous
    return prior.record(y,ridge.features(y),laws,earlier)


def forecasts(row,rules):
    q,_ = prior.probe((None,[[row]],None),rules,0,0,rules[0],row["y"],None)
    return q


def work():
    v = 18*1600
    return dict(ridge_fits=1260,ridge_projections=81,ridge_full_updates=6*v*16*17,
                ridge_diagonal_updates=v*16*17,ridge_online_prices=v*16*17,
                ridge_intervention_terms=v*16*16*13,**prior.controls.work())
