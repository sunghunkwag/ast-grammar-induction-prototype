"""Structural state symmetries and archive-only price collision checks."""
from functools import lru_cache

import numpy as np

from carry import screen,verify
from hiring.controls import check
from renewal.report import write


@lru_cache(maxsize=1)
def classes():
    """Smallest equivalent program index at each width, then their intersection."""
    ids = np.arange(256,dtype=np.uint8)
    # Joint state (u,v) is bit 2*u+v in a four-bit set. Each transition
    # applies the same input (x,y) to both programs. Enumerate all inputs.
    step = np.zeros((4,256,256),dtype=np.uint8)
    for state in range(4):
        u,v = divmod(state,2)
        for offset in (0,2,4,6):
            left = (ids>>(offset+u))&1
            right = (ids>>(offset+v))&1
            step[state] |= 1 << (2*left[:,None]+right)
    reach = np.ones((256,256),dtype=np.uint8)
    good = np.ones((256,256),dtype=bool)
    labels = []
    for pos in range(33):
        # Bits 0 and 3 indicate equal states, bits 1 and 2 unequal.
        check(reach.all(),"Empty joint state set")
        good &= ((reach&9)==0)|((reach&6)==0)
        if pos>=1:
            first = good.argmax(axis=1)
            # Equality of representatives is reflexive, symmetric and
            # transitive. Require it to reproduce the complete relation.
            check(np.array_equal(good,first[:,None]==first),"Invalid equivalence relation")
            labels.append(first)
        if pos<32:
            nxt = np.zeros_like(reach)
            for s,targets in enumerate(step):
                np.bitwise_or(nxt,targets,out=nxt,where=(reach&(1<<s))!=0)
            reach = nxt
    labels = np.stack(labels)
    joint = (labels[:,None,:]==labels[:,:,None]).all(axis=0)
    check(np.array_equal(good,joint),"Cross-width class drift")
    labels.flags.writeable = False
    return labels


def representatives(labels,allowed=range(256)):
    """Choose the lowest permitted member, even if the global leader is excluded."""
    first = {}
    for j in sorted(allowed):
        first.setdefault(labels[j],j)
    return tuple(first.values())


def collisions(costs,labels):
    """Count exact whole-loss profiles separately from structural identity."""
    values = np.asarray(costs).reshape(-1,256)
    check(np.array_equal(values,values[:,labels]),"Equivalent program price mismatch")
    unique = len(np.unique(values,axis=1).T)
    counts = [len(np.unique(row)) for row in values]
    return unique,min(counts),max(counts)


def analyze(grid,program,training):
    check(grid.shape==(9,2,256,32) and program.shape==(9,2,256) and
          training.shape==(9,8,2,256),"Changed program layouts")
    labels = classes()
    fixed = [representatives(row) for row in labels]
    controls = [representatives(row,screen.CONTROLS) for row in labels]
    xor = [representatives(row,[0]) for row in labels]
    joint = representatives(labels[-1])
    widths = [(k+2,len(fixed[k]),len(controls[k]),*collisions(grid[...,k],row))
              for k,row in enumerate(labels)]
    profiles = [collisions(x,labels[-1]) for x in (program,training[:,:,0],training[:,:,1])]
    for prices,costs in zip(grid.reshape(18,256,32),program.reshape(18,256),strict=True):
        def cheapest(groups):
            # Tie order is program first, then width, even across classes.
            return min((int(prices[p,k]),p,k) for k,g in enumerate(groups) for p in g)[1:]
        winner = min(joint,key=lambda p:(int(costs[p]),p))
        reduced = cheapest(controls),cheapest(fixed),winner,cheapest(xor)[1]
        check(reduced==screen.best(prices,costs),"Representative changed an optimum")
    return widths,profiles


def render(grid,program,training):
    widths,profiles = analyze(grid,program,training)
    full = sum(row[1] for row in widths)
    restricted = sum(row[2] for row in widths)
    n = widths[-1][1]
    lines = ["# Structural equivalence of carry programs","",
        "The [registered check](../REDUNDANCY.md) compares every ordered pair of truth tables. "
        "Start in joint state (0,0). At each position take the union of next states over the four possible inputs shared by both programs. "
        "A pair passes when its reachable states always have a constant XOR within each position. The constant can vary across positions. "
        "This is a sufficient test because the symmetric count prior and inversion cancel any consistent complementation. "
        "The test allows more input sequences than some actual streams can produce.","",
        f"The joint partition across all 32 widths has **{n} classes among 256 programs**. "
        "All 32 pair relations passed the transitivity check. Their intersection equals the width-33 relation because each wider test retains every earlier position. "
        "This comparison holds width fixed within a pair.","",
        f"Keeping one representative per class and width left **{full:,} of 8,192** fixed candidates "
        f"and **{restricted:,} of 576** restricted candidates. Each restricted representative is the smallest permitted program in its class. "
        "All four optimum identities and prices were unchanged on each of 18 support and query fragments. "
        "The [primary gate](RESULTS.md), priors and online mixtures retain their original definitions.","",
        "## Structural classes and observed prices","",
        "Classes and control classes count equivalence groups from the state test. Profiles count distinct vectors of exact loss totals over all 18 fragments. "
        "The last two columns count distinct losses within a single fragment. All price counts include the full bank. "
        "Every structural class passed the exact price check. Equal whole-path prices alone cannot establish equal predictions.","",
        "| Width | Classes | Control classes | Profiles | Min distinct | Max distinct |",
        "| ---: | ---: | ---: | ---: | ---: | ---: |"]
    lines.extend("| "+" | ".join(map(str,row))+" |" for row in widths)
    lines.extend(["","## After averaging over widths","",
        "Every member of a joint class had the same exact price on each recipient fragment and each training segment of both layouts. "
        "The table distinguishes program identities that happen to share an observed price profile from the joint equivalences guaranteed above.","",
        "| Bank | Fragments | Profiles | Min distinct | Max distinct |",
        "| --- | ---: | ---: | ---: | ---: |"])
    for name,count,(unique,low,high) in zip(("Regular recipients","Regular training","Displaced training"),
                                           (18,72,72),profiles,strict=True):
        lines.append(f"| {name} | {count} | {unique} | {low} | {high} |")
    lines.extend(["","[Verification code](../redundancy.py) · [Synthetic chronological tests](../../tests/test_carry_redundancy.py) · [Archive](paths.npz)",""])
    return "\n".join(lines)


if __name__=="__main__":
    verify.verify()
    with np.load(screen.DEST/"paths.npz",allow_pickle=False) as a:
        write(screen.DEST/"REDUNDANCY.md",render(a["grid"],a["program"],a["training"]))
