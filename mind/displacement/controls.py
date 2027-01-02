"""Reapply the previous causal controls, using only archived historical fits."""
import numpy as np

from hiring.controls import check
from influence import screen as prior

LABELS = prior.LABELS
FILES = (*prior.FILES,"influence/results/paths.npz","influence/results/summary.json")


def archived():
    with np.load(prior.DEST/"paths.npz",allow_pickle=False) as f:
        matrices = f["matrices"]
    check(matrices.shape==(9,136,16,16) and matrices.dtype==np.int16,"Historical fit drift")
    return dict(matrices=matrices),None,prior.controls.archived()


def fit(old,w,seed):
    return prior.fit(old,w,seed)


def record(y):
    return prior.record(y)


def forecasts(row,rules):
    # prior.probe uses only its current visit, the matching raw stream and historical rules.
    q,_ = prior.probe((None,[[row]],None),rules,0,0,rules[2],row["f"]["y"],None)
    return q


def work():
    v = 18*1600
    return dict(influence_base_terms=v*129,influence_design_entries=v*256,
                influence_online_steps=v,influence_dot_products=v+288*1600*8,
                influence_retrieval=18*sum(min(64,t) for t in range(1600)),
                **prior.controls.work())
