"""Reconstruct all previous paths on fresh fragments, retaining the historical fits."""
import numpy as np
from metastep import screen as prior
from hiring.controls import check

LABELS = prior.LABELS
FILES = (*prior.FILES,"metastep/results/paths.npz","metastep/results/summary.json")


def archived():
    with np.load(prior.DEST/"paths.npz",allow_pickle=False) as f:
        samples = f["training"]
    check(samples.shape==(9,8,5,8) and samples.dtype==np.int16,"Unexpected recurrent optimizer training")
    return np.stack([prior.all_fits(samples,w) for w in range(9)]),None,prior.controls.archived()


def fit(old,w,seed):
    return prior.fit(old,w,seed)


def record(y,previous):
    laws,earlier = previous
    # The paired paths are identical on the support and acquisition code paths.
    # Skip the additional retrospective grid on the new query.
    return dict(y=y,extra=prior.fragment(y,laws,False)["extra"],old=prior.controls.record(y,earlier))


def forecasts(row,rules):
    q,_ = prior.probe((None,[[row]],None),rules,0,0,rules[0],row["y"],None)
    return q


def work():
    v = 18*1600
    return dict(step_projections=9*169,step_recipient_width_ticks=v*16*(9+1+8*8),
                step_prefix_adam_steps=18*6*5,
                step_prefix_objective_width_ticks=18*7*sum(prior.BOUNDARIES)*16,
                step_prefix_rebuild_width_ticks=18*2*sum(prior.BOUNDARIES)*16,
                **prior.controls.work())
