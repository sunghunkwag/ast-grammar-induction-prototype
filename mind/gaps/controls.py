"""Recreate all earlier trajectories using only previously fitted historical evidence."""
import numpy as np

from spectrum import screen as prior
from hiring.controls import check
from judge import spectrum

LABELS = prior.LABELS
FILES = (*prior.FILES,"spectrum/results/paths.npz","spectrum/results/summary.json")
MASKS = (*[1<<i for i in range(8)],0)


def historical(training,w):
    base = [prior.fit_subset(training,w,mask) for mask in MASKS]
    reduced = [prior.fit_subset(training,w,m,omit=k)
               for k in ("movement","population","long") for m in MASKS[:8]]
    return np.stack(base+reduced)


def archived():
    with np.load(prior.DEST/"paths.npz",allow_pickle=False) as f:
        training = f["training"]
    check(training.shape == (9,8,16,162,2) and training.dtype == np.uint32,"Historical grid drift")
    return np.stack([historical(training,w) for w in range(9)]),None,prior.controls.archived()


def fit(old,w,seed):
    return prior.fit(old,w,seed)


def record(y,previous):
    laws,earlier = previous
    f = spectrum.features(y)
    fixed = spectrum.fixed(f)
    def panel(i):
        return laws[[i,9+i,17+i,25+i]]
    q = np.stack([spectrum.controls(f,panel(i%8),laws[8],i+1,cache=fixed)
                  for i in range(16)])
    return dict(y=y,extra=q,old=prior.controls.record(y,earlier))


def forecasts(row,rules):
    q,_ = prior.probe((None,[[row]],None),rules,0,0,rules[0],row["y"],None)
    return q


def work():
    v = 18*1600
    return dict(spectrum_panel_fits=81,spectrum_removals=216,spectrum_prefix_ticks=v*16,spectrum_intervention_terms=16*v*192,
                **prior.controls.work())
