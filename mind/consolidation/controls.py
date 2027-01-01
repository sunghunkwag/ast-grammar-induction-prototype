"""Replay only forward comparisons from earlier studies, using historical fits."""
import numpy as np

from hiring.controls import check
from interleave import mix
from judge import regimes
from regimes import screen as prior

LABELS = prior.LABELS[:103]
FILES = (*prior.FILES,"regimes/results/paths.npz","regimes/results/summary.json",
         "tests/test_consolidation_controls.py")


def archived():
    with np.load(prior.DEST/"paths.npz",allow_pickle=False) as f:
        training = f["training"]
    check(training.shape==(9,8,256) and training.dtype==np.uint64,"Regime archive changed")
    return dict(training=training),None,prior.controls.archived()


def fit(old,w,seed):
    return prior.fit(old,w,seed)


def record(y):
    b = regimes.bank(y)
    table = np.column_stack([mix.mixture(y,prior.member(b,m)) for m in range(256)]).astype(np.int32)
    fixed = np.column_stack([mix.mixture(y,np.ascontiguousarray(q)) for q in
                             (b["codes"][:,:,1],b["extra"][:,:,0],b["extra"][:,:,1])])
    return dict(y=y,row=b,fixed=fixed,table=table,private=mix.mixture(y,table),
                old=prior.controls.record(y))


def forecasts(row,rules):
    decisions,old = rules
    y,table = row["y"],row["table"]
    swapped = mix.mixture(y,prior.member(row["row"],int(decisions[0]),swap=True))
    priors = prior.controls.forecasts(row["old"],old)
    return np.column_stack((priors,table[:,[0,255]],row["fixed"],row["private"],
                            table[:,decisions[:3]],swapped,table[:,decisions[3:]]))


def work():
    v = 18*1600
    return dict(regime_width_ticks=v*32,regime_bank_codes=v*32*6,regime_terms=v*32*256,
                regime_fixed_terms=v*32*3,regime_private_terms=v*256,
                regime_identity_terms=288*1600*32,regime_fits=144*2,regime_permutations=144,
                regime_fit_prices=144*2*8*256,**prior.controls.work())
