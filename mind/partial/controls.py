"""Regenerate all preceding forecasts with the original, historical-only tables."""
import numpy as np

from analogy import screen as prior
from hiring.controls import check
from judge import analogy

LABELS = prior.LABELS
FILES = (*prior.FILES,"analogy/results/paths.npz","analogy/results/summary.json")
MASKS = (*[1<<i for i in range(8)],0)


def historical(training,w):
    base = [prior.fit_subset(training,w,mask) for mask in MASKS]
    reduced = [prior.fit_subset(training,w,m,omit=k)
               for k in ("match","votes","support") for m in MASKS[:8]]
    return np.stack(base+reduced)


def archived():
    with np.load(prior.DEST/"paths.npz",allow_pickle=False) as f:
        training = f["training"]
    check(training.shape==(9,8,16,109,2) and training.dtype==np.uint32,"Historical grid drift")
    return np.stack([historical(training,w) for w in range(9)]),None,prior.controls.archived()


def fit(old,w,seed):
    return prior.fit(old,w,seed)


def record(y,previous):
    laws,earlier = previous
    f = analogy.features(y)
    fixed = analogy.fixed(f)
    def panel(i):
        return laws[[i,9+i,17+i,25+i]]
    q = np.stack([analogy.controls(f,panel(i%8),laws[8],i+1,cache=fixed)
                  for i in range(16)])
    del f,fixed
    return dict(y=y,extra=q,old=prior.controls.record(y,earlier))


def forecasts(row,rules):
    q,_ = prior.probe((None,[[row]],None),rules,0,0,rules[0],row["y"],None)
    return q


def work():
    v = 18*1600
    return dict(analogy_panel_fits=81,analogy_removals=216,analogy_prefix_ticks=v*16,
                analogy_intervention_terms=v*16*13*16,analogy_recipient_votes=52935984,
                **prior.controls.work())
