"""Forward controls for the state-merging study, without the older hindsight searches."""
import numpy as np

from causes import generalization,policies,screen as previous
from hiring.controls import check
from interleave import mix
from judge import causes

LABELS = previous.LABELS[:61]+("mixture_growth","local_mixture_growth")
FILES = (*previous.FILES,*generalization.FILES,"causes/results/objectives.npz",
         "causes/results/objectives.json")


def archived():
    """Read historical statistics and masks only. No earlier recipient records."""
    with np.load(previous.DEST/"paths.npz",allow_pickle=False) as f:
        training = f["train_bins"],f["training"]
    with np.load(generalization.ARCHIVE,allow_pickle=False) as f:
        # Each fitted mask in this archive used only the 72 historical cells.
        masks = f["masks"][:,:,[0,2,3]]
    check(masks.shape==(9,8,3) and masks.dtype==np.uint16 and np.all(masks<4096)
          and np.all(masks[:,:,2]==masks[:,:1,2]),"Changed historical mask layout")
    return (training,None,previous.archived()),masks


def fit(old,w,seed):
    prepared,masks = old
    rules = previous.fit(prepared,w,seed)
    stage,foreign,local = masks[w,(seed-1)%8]
    bits = np.arange(12)
    check(int(rules[0][0] @ (1<<bits))==stage,"Stage mask disagrees with historical fit")
    extra = ((np.array([foreign,local])[:,None]>>bits)&1).astype(np.uint8)
    return rules,extra


def record(y):
    """One empty private recipient, with the fixed trajectories computed only once."""
    codes,bins,_ = causes.bank(y)
    private = policies.picks(bins,previous.PRIVATE)
    methods = [codes[:,:,j] for j in (17,0,18)]+[previous.choose(codes,private)]
    baseline = np.column_stack([mix.mixture(y,p) for p in methods])
    earlier = previous.earlier.record(y)
    check(np.array_equal(baseline[:,0],earlier["controls"][0][:,0]),"Independent probability changed")
    old = dict(controls=earlier["controls"],regular=earlier["detail"][0],mixed=earlier["mixed"])
    return dict(y=y,codes=codes,bins=bins,baseline=baseline,old=old)


def forecasts(row,rules):
    """Emit columns 7 through 62. The judge supplies the first seven."""
    inherited,extra = rules
    y,codes = row["y"],row["codes"]
    prior = previous.controls(y,row["old"],inherited[1:])
    ids = [policies.picks(row["bins"],r) for r in (*inherited[0],*extra)]
    # Forward growth rules, the same foreign schedule on three ablations,
    # then the two fits that minimized historical online mixture loss.
    paths = [previous.choose(codes,k) for k in ids[:3]]
    paths.extend(previous.choose(codes,ids[0],offset) for offset in (4,8,12))
    paths.extend(previous.choose(codes,k) for k in ids[3:])
    return np.column_stack((prior,row["baseline"],*[mix.mixture(y,p) for p in paths]))


def work():
    """Costs for the existing non-native methods on the new support and query."""
    n,fragments,visits,fits = 1600,18,288,144
    old = {k:v for k,v in previous.work().items()
           if k.startswith(("span_","recurrence_","graph_","channel_","top_"))}
    widths = range(2,34)
    tests = [(s,g) for s in widths for g in previous.STAGES if g*s<n]
    latent = fragments*n*32*18
    return dict(cause_codes=latent,cause_configurations=latent*4,
                cause_background_codes=fragments*n*32,
                cause_updates=fragments*18*sum(n//s for s in widths),
                cause_decisions=fragments*len(tests),
                cause_gram_products=fragments*sum(g*s*s for s,g in tests),
                cause_pairs=fragments*sum(s*(s-1)//2 for s,_ in tests),
                cause_private_terms=fragments*n*32*4,cause_fitted_terms=visits*n*32*8,
                cause_fits=fits*2,cause_permutations=fits,cause_mask_reads=fits*3,
                cause_schedule_checks=(fragments+5*visits)*32*4,
                inherited_prices=visits*n*56,**old)
