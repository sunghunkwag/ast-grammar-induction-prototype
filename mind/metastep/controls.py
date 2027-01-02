"""Reconstruct all previous paths on fresh fragments, retaining the historical fits."""
import numpy as np
from featurefit import screen as prior
from hiring.controls import check

LABELS = prior.LABELS
FILES = (*prior.FILES,"featurefit/results/paths.npz","featurefit/results/summary.json")


def archived():
    with np.load(prior.DEST/"paths.npz",allow_pickle=False) as f:
        samples = f["training"]
    check(samples.shape==(9,8,2,12,12) and samples.dtype==np.int16,"Unexpected feature training")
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
    return dict(feature_projections=9*145,feature_recipient_width_ticks=v*16*(17+2+6*8),
                feature_prefix_adam_steps=18*6*9,
                feature_prefix_objective_width_ticks=18*11*sum(prior.BOUNDARIES)*16,
                feature_prefix_rebuild_width_ticks=18*2*sum(prior.BOUNDARIES)*16,
                **prior.controls.work())
