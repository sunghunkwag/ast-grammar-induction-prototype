"""Reuse exactly the previously registered causal duration comparisons."""
import numpy as np

from duration import screen as prior
from hiring.controls import check
from interleave import mix
from judge import duration

LABELS = prior.LABELS[:90]
FILES = (*prior.FILES,"duration/results/paths.npz","duration/results/summary.json",
         "tests/test_regimes_controls.py")


def archived():
    with np.load(prior.DEST/"paths.npz",allow_pickle=False) as f:
        training = f["training"]
    check(training.shape==(9,8,256) and training.dtype==np.uint64,"Duration archive changed")
    return dict(training=training),None,prior.controls.archived()


def fit(old,w,seed):
    return prior.fit(old,w,seed)


def record(y):
    row = duration.bank(y)
    private = mix.mixture(y,row["table"])
    # Build this lazy cache before the fork, once per fragment.
    row["_pooled"] = duration._history(row["_bits"],pooled=True)[3]
    return dict(y=y,row=row,private=private,old=prior.controls.record(y))


def forecasts(row,rules):
    masks,old = rules
    y,bank = row["y"],row["row"]
    table = bank["table"]
    variants = duration.ablate(y,bank,int(masks[0]))
    return np.column_stack((prior.controls.forecasts(row["old"],old),
                            table[:,[0,255,1]],bank["fixed"],row["private"],table[:,masks],variants))


def work():
    v = 18*1600
    return dict(age_width_ticks=v*32,age_areas=v*32*45,age_pooled_ticks=v*32,
                age_terms=v*32*256,age_fixed_terms=v*32*3,age_private_terms=v*256,
                age_ablation_terms=288*1600*32*3,age_fits=144*2,age_permutations=144,
                age_fit_prices=144*2*8*256,**prior.controls.work())
