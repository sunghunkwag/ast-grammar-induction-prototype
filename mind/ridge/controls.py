"""Regenerate all preceding forecasts with the original, historical-only tables."""
import numpy as np

from partial import screen as prior
from hiring.controls import check
from judge import partial

LABELS = prior.LABELS
FILES = (*prior.FILES,"partial/results/paths.npz","partial/results/summary.json")
MASKS = (*[1<<i for i in range(8)],0)


def historical(training,w):
    base = [prior.fit_subset(training,w,mask) for mask in MASKS]
    reduced = [prior.fit_subset(training,w,m,omit=k)
               for k in ("depth","count","disagreement") for m in MASKS[:8]]
    return np.stack(base+reduced)


def archived():
    with np.load(prior.DEST/"paths.npz",allow_pickle=False) as f:
        training = f["training"]
    check(training.shape==(9,8,16,36,17) and training.dtype==np.int64,"Historical grid drift")
    return np.stack([historical(training,w) for w in range(9)]),None,prior.controls.archived()


def fit(old,w,seed):
    return prior.fit(old,w,seed)


def record(y,previous):
    laws,earlier = previous
    f = partial.features(y)
    fixed = partial.fixed(f)
    def panel(i):
        return laws[[i,9+i,17+i,25+i]]
    q = np.stack([partial.controls(f,panel(i%8),laws[8],i+1,cache=fixed)
                  for i in range(16)])
    del f,fixed
    return dict(y=y,extra=q,old=prior.controls.record(y,earlier))


def forecasts(row,rules):
    q,_ = prior.probe((None,[[row]],None),rules,0,0,rules[0],row["y"],None)
    return q


def work():
    v = 18*1600
    return dict(partial_panel_fits=81,partial_removals=216,partial_prefix_ticks=v*16,
                partial_intervention_terms=v*16*13*16,partial_recipient_suffix_updates=7191396,partial_online_prices=7774236,
                **prior.controls.work())
