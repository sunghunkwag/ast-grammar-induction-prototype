"""Replay only the causal controls inherited from the merging experiment."""
import numpy as np

from hiring.controls import check
from interleave import mix
from judge import merging
from merging import screen as prior

LABELS = prior.LABELS[:76]+("fresh_pairs",)
FILES = (*prior.FILES,"merging/results/paths.npz","merging/results/summary.json",
         "merging/VETO.md","merging/pairs.py","tests/test_duration_controls.py")


def archived():
    """Use historical prices only, leaving all recipient arrays unopened."""
    with np.load(prior.DEST/"paths.npz",allow_pickle=False) as f:
        training = f["training"]
    check(training.shape==(9,8,256) and training.dtype==np.uint64,"Historical merge prices")
    return dict(training=training),None,prior.controls.archived()


def fit(old,w,seed):
    return prior.fit(old,w,seed)


def _fresh(y,bank):
    """Validate each pair on the first half of its scheduled block, then apply."""
    private,shared = bank["codes"][:,:,3],bank["codes"][:,:,4]
    out = private.copy()
    for block in bank["_blocks"]:
        w = block.width-2
        mid = len(block.contexts)//2
        ids = merging._pair_ids(4*block.width,block.pairs)[block.contexts]
        first = np.flatnonzero(ids[:mid]>=0)
        t = block.start+first
        saved = merging._gain(y[t],private[t,w],shared[t,w],ids[first],len(block.pairs))
        later = mid+np.flatnonzero(ids[mid:]>=0)
        t = block.start+later[saved[ids[later]]>0]
        out[t,w] = shared[t,w]
    return out


def _path(y,bank,mask):
    codes = bank["codes"]
    share = prior.POLICIES[mask,bank["cells"]]
    selected = np.where(share,codes[:,:,4],codes[:,:,3])
    return mix.mixture(y,np.ascontiguousarray(selected))


def record(y):
    """Shared per-fragment work, with no retrospective policy search."""
    bank = merging.bank(y)
    old = prior.controls.record(y)
    baseline = [mix.mixture(y,np.ascontiguousarray(q))
                for q in bank["codes"][:,:,:3].transpose(2,0,1)]
    check(np.array_equal(baseline[1],old["baseline"][:,0]),"Phase control drift")
    baseline.extend(_path(y,bank,m) for m in (0,255,170,204))
    fresh = mix.mixture(y,_fresh(y,bank))
    return dict(y=y,row=bank,old=old,baseline=np.column_stack(baseline),fresh=fresh)


def forecasts(row,rules):
    """Emit columns 7–76. Native workers supply columns 0–6."""
    masks,older = rules
    y,bank = row["y"],row["row"]
    inherited = prior.controls.forecasts(row["old"],older)
    fitted = [_path(y,bank,m) for m in masks]
    random,_ = merging.random(y,bank,int(masks[0]))
    control = mix.mixture(y,np.ascontiguousarray(random))
    return np.column_stack((inherited,row["baseline"],*fitted[:3],control,*fitted[3:],row["fresh"]))


def work():
    """Account for the causal paths only. Pair counts vary by fragment."""
    n,fragments,visits,fits = 1600,18,288,144
    ticks = fragments*n*32
    post = fragments*(n-merging.BLOCK)*32
    inherited = prior.controls.work()
    inherited["inherited_prices"] = visits*n*70
    return dict(merge_width_ticks=ticks,merge_bank_codes=ticks*5,
                merge_private_terms=ticks*8,merge_fitted_terms=visits*n*32*6,
                merge_fits=fits*2,merge_permutations=fits,
                merge_fit_prices=fits*2*8*256,merge_fresh_ticks=post,
                merge_fresh_max_prices=2*(post//2),**inherited)
