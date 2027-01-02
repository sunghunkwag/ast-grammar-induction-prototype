"""Keep all earlier causal forecasts and refit only from historical counts."""
import numpy as np

from displacement import screen as prior
from hiring.controls import check
from judge import displacement

LABELS = prior.LABELS
FILES = (*prior.FILES,"displacement/results/paths.npz","displacement/results/summary.json")
MASKS = (*[1<<i for i in range(8)],0)


def historical(training,w):
    return np.stack([prior.fit_subset(training,w,mask) for mask in MASKS])


def archived():
    with np.load(prior.DEST/"paths.npz",allow_pickle=False) as f:
        training = f["training"]
    check(training.shape==(9,8,32,5,34) and training.dtype==np.uint16,"Historical grid drift")
    return np.stack([historical(training,w) for w in range(9)]),None,prior.controls.archived()


def fit(old,w,seed):
    return prior.fit(old,w,seed)


def record(y,laws):
    return prior.record(y,displacement.features(y),laws)


def forecasts(row,rules):
    q,_ = prior.probe((None,[[row]],None),rules,0,0,rules[0],row["y"],None)
    return q


def work():
    v = 18*1600
    return dict(displacement_fits=9*9,displacement_prefix_ticks=v*32,
                displacement_fixed_terms=v*32*2,displacement_intervention_terms=16*v*224,
                **prior.controls.work())
