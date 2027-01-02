"""Reconstruct all previous paths on fresh fragments, retaining the historical fits."""
import numpy as np
from drift import screen as prior
from hiring.controls import check

LABELS = prior.LABELS
FILES = (*prior.FILES,"drift/results/paths.npz","drift/results/summary.json")


def archived():
    with np.load(prior.DEST/"paths.npz",allow_pickle=False) as f:
        samples = f["training"]
    check(samples.shape==(9,8,3) and samples.dtype==np.int16,"Unexpected filter dynamics training")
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
    return dict(drift_projections=9*136,drift_recipient_width_ticks=v*16*(9+80+27+1),
                drift_replay_width_ticks=18*sum(min(t+256,1600) for t in prior.BOUNDARIES)*16,
                drift_grid_mix_terms=27*v,drift_replay_refits=108,**prior.controls.work())
