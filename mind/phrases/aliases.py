"""Post hoc check of structural duplicates in the published admission bank."""
from fractions import Fraction
from math import fsum

import numpy as np

from hiring.controls import check
from phrases.screen import DEST
from phrases.verify import verify
from renewal.report import write


def canonical(mask):
    # The high-disagreement cell at the first visit is unreachable.
    if mask&1:
        return 1
    # Always accepting the second occurrence precludes any later decision.
    if mask&12==12:
        return 12
    return mask&~2


def render(a):
    groups = {}
    for mask in range(64):
        groups.setdefault(canonical(mask),[]).append(mask)
    check(len(groups)==14,"Structural count mismatch")
    max_gap = max(Fraction(n,2*(n+1)*(n+2)) for n in range(1600))
    check(max_gap==Fraction(1,12),"Unexpected gap bound")
    tags = a["hashes"][...,41:].reshape(16,9,2,64,2)
    for indices in groups.values():
        for values in (tags,a["stats"],a["training"][...,None]):
            check(np.all(values[...,indices,:]==values[...,indices[:1],:]),"Alias drift")
    q = tags[0,:,1,:,0]
    counts = [len(set(row)) for row in q]
    equal = (q==q[:,63:]).sum(axis=1)
    check((equal==32).all(),"Unexpected immediate matches")
    same = int((a["hashes"][:,:,1,35]==a["hashes"][:,:,1,15]).sum())
    costs = a["costs"][:,:,1,:,-1].reshape(144,-1)
    gate = [27,28,33,34,*[41+2*i+j for i in groups for j in range(2)]]
    winners = np.minimum(costs[:,:27].min(axis=1),costs[:,gate].min(axis=1))
    all_masks = np.minimum(costs[:,:27].min(axis=1),costs[:,[27,28,33,34,*range(41,169)]].min(axis=1))
    check(np.array_equal(winners,all_masks),"Duplicate removal changed the gate")
    gain = fsum(costs[:,:27].min(axis=1)-winners)
    return f"""# Why only a few phrase rules are distinct

This is a structural audit after seeing the [primary results](RESULTS.md). It does not alter any predictor. Let n denote earlier visits to the current prefix and m the number of those visits with the same previous phrase. On the first occurrence of either extension, all n earlier outcomes at this prefix were the opposite bit. Measured as probabilities of the new bit, the short and long estimates are

    p0 = 1 / (2(n+1))
    p1 = 2 p0 / (m+2)
    |p1 − p0| = m / (2(n+1)(m+2)) ≤ n / (2(n+1)(n+2)) ≤ 1/12

The last inequality follows from (n−1)(n−2) ≥ 0 for integer n. Binary complementation leaves the absolute gap unchanged. The high-disagreement threshold is 1/8. Cell 1 therefore cannot be reached.

All 32 masks accepting cell 0 insert every eligible extension at its first occurrence. Length and capacity limits cannot subsequently relax. Of the other masks, ignoring bit 1 leaves 16 choices. Four of these always admit at the second occurrence, making their higher bits irrelevant. That leaves at most **1 + 16 − 3 = 14** distinct behaviors.

The [offline check](../aliases.py) compared all historical cost vectors, recipient usage counters and standalone and blended digests within each predicted group. The structural groups contain {', '.join(str(len(g)) for g in groups.values())} nominal masks. The actual counts of distinct query paths in manifest order were {', '.join(map(str,counts))}. Exactly 32 masks matched immediate admission on every query. The highest-weight foreign rule matched no admission in **{same} of 144** query visits.

Keeping one representative per structural group reproduced every retrospective minimum and all {gain:.6f} bits of saving. This establishes invariance of the fixed-mask search with the two mixtures held unchanged. Duplicate actions can still affect the weight of a mixture. The [history intervention](HISTORY.md) separately varies the initial mass assigned to identical historical loss profiles.
"""


if __name__=="__main__":
    verify()
    with np.load(DEST/"paths.npz",allow_pickle=False) as f:
        write(DEST/"ALIASES.md",render(f))
