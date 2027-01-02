"""Recreate all earlier trajectories using only previously fitted historical evidence."""
import numpy as np

from copula import screen as prior
from hiring.controls import check
from judge import copula

LABELS = prior.LABELS
FILES = (*prior.FILES,"copula/results/paths.npz","copula/results/summary.json")
MASKS = (*[1<<i for i in range(8)],0)


def historical(training,w):
    return np.stack([prior.fit_subset(training,w,mask) for mask in MASKS])


def archived():
    with np.load(prior.DEST/"paths.npz",allow_pickle=False) as f:
        training = f["training"]
    check(training.shape == (9,8,32,8,8) and training.dtype == np.uint32,"Historical grid drift")
    return np.stack([historical(training,w) for w in range(9)]),None,prior.controls.archived()


def fit(old,w,seed):
    return prior.fit(old,w,seed)


def record(y,previous):
    laws,delta = previous
    f = copula.features(y)
    fixed = copula.fixed(f)
    q = np.stack([copula.controls(f,laws[i%8],laws[-1],i+1,cache=fixed)
                  for i in range(16)])
    return dict(y=y,extra=q,old=prior.controls.record(y,delta))


def forecasts(row,rules):
    q,_ = prior.probe((None,[[row]],None),rules,0,0,rules[0],row["y"],None)
    return q


def work():
    v = 18*1600
    return dict(copula_fits=81,copula_prefix_ticks=v*32*2,copula_fixed_terms=v*32*2,
                copula_intervention_terms=16*v*192,copula_neutral_codes=16*v,**prior.controls.work())
