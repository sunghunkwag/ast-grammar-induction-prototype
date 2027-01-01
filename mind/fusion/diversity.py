"""Descriptive analysis of generated banks, accounting for repeated target births."""
from statistics import fmean
from struct import unpack

from fusion.stats import GENERATIONS, METHODS, SEEDS, WORLDS
from hiring.controls import check


def profile(code):
    values = [x*x+.002 for x in unpack("<64f",bytes.fromhex(code))]
    return [x/sum(values) for x in values]


def canonical(address):
    # Ignore order, repeated taps and gating. This can only hide differences.
    values = bytes.fromhex(address)
    return tuple(frozenset(values[i:i+7])-{0} for i in range(0,64,8))


def describe(traces,states,targets):
    index = {(int(r["seed"]),int(r["generation"]),r["arm"],int(r["world"])):r
             for r in traces}
    priors = {(int(r["seed"]),int(r["generation"])):r for r in states}
    costs = {(int(r["seed"]),int(r["generation"]),r["arm"],int(r["world"])):float(r["prefix25"])
             for r in targets}
    output = {}
    for method in METHODS:
        stats = {}
        for g in GENERATIONS:
            profiles,addresses = [],[]
            total_variation,changed,absent = [],[],0
            for s in SEEDS:
                banks = {index[s,g,method,w]["addresses"] for w in WORLDS}
                check(len(banks)==1,"Unexpected world-specific birth")
                address, = banks
                bank = canonical(address)
                check([len(x) for x in bank]==list(range(8)), "Non-distinct taps")
                addresses.append(bank)
                original = canonical(index[s,g,"joint",WORLDS[0]]["addresses"])
                absent += sum(x not in original for x in bank[2:])
                p = profile(priors[s,g][method])
                profiles.append(tuple(p))
                if g>1:
                    previous = canonical(index[s,g-1,method,WORLDS[0]]["addresses"])
                    changed.append(sum(a!=b for a,b in zip(bank[1:],previous[1:])))
                    q = profile(priors[s,g-1][method])
                    total_variation.append(sum(abs(a-b) for a,b in zip(p,q))/2)
                for w in WORLDS:
                    check(costs[s,g,method,w]==costs[s,g,method+"_frozen",w],"Early local effect")
            stats[str(g)] = dict(distinct_first_draw_distributions=len(set(profiles)),
                                 distinct_canonical_banks=len(set(addresses)),
                                 novel_multi_tap_slots_vs_joint=absent,possible_slots=96,
                                 effective_lags=fmean(1/sum(x*x for x in p) for p in profiles),
                                 mean_changed_slots=fmean(changed) if changed else None,
                                 mean_first_draw_tv=fmean(total_variation) if total_variation else None)
        output[method] = stats
    return output
