"""Render the registered carry comparisons using the verified cost archive."""
import numpy as np

from carry import score,screen
from innovation.report import HOMES,interval
from judge.carry import MEMORYLESS,SUB,ADD
from pooling.report import destinations,history,opening
from renewal.report import menus,write
from roles.report import windows


def bounds(doc,a):
    p = doc["pooled"]
    threshold = "reached" if doc["decision"]=="implement" else "missed"
    lo,hi = doc["omit_ranges"]["restriction_bpb200"]
    out = ["## What did the retrospective search add?","",
           f"The [registered search](../SCREEN.md) **{threshold} the 2% threshold**. The reference takes the cheapest "
           "whole query from Base and the best fixed arithmetic or memoryless control at any width. The expansion adds "
           "the best fixed program and width, the best program with online width averaging, Adapt and Frozen. "
           f"All retain free fallback. Savings were {p['raw_opportunity_pct']:.6f}% relative to raw pooled loss.","",
           "The following prices describe four searches without fallback. Each uses the same 200-byte fragment for "
           "choosing and pricing. None enters a support menu. The 16 seeds repeat the same nine query grids.","",
           "| Search | Candidates | Raw bits per byte |",
           "| --- | ---: | ---: |"]
    for label,k,n in (("XOR at one width","xor_fixed",32),("Restricted rule and width","control",18*32),
                      ("Full rule and width","grid",256*32),("Rule with width averaging","widths",256)):
        out.append(f"| {label} | {n:,} | {p[k+'_bpb200']:.6f} |")
    out.extend(["",f"Restricting the fixed-width grid to the 18 control programs cost {p['restriction_bpb200']:.6f} "
                f"bits per byte. Dropping each home once gave [{lo:+.6f}, {hi:+.6f}]. Over the repeated queries this is "
                f"{p['restriction_bits']:.3f} bits or {p['restriction_pct']:.6f}% of the original denominator. This raw grid "
                "gap cannot determine eligibility because the reference also includes native and online methods.","",
                "## Fixed optima by home","",
                "Each cell with two numbers gives program / width. Widths range from 2 to 33. The online width mixture "
                "selects only the program retrospectively. Ties prefer the smaller program and then the smaller width. "
                "The last column shows the extra raw cost of restricting the fixed grid in bits per byte.","",
                "| Phase | Home | Control | Full | XOR width | Width mixture rule | Extra cost |",
                "| --- | --- | ---: | ---: | ---: | ---: | ---: |"])
    extrema = []
    for j,phase in enumerate(("Support","Query")):
        counts = np.zeros(3,dtype=int)
        selected = []
        for w,name in enumerate(HOMES):
            (r,s),(u,v),m,x = screen.best(a["grid"][w,j],a["program"][w,j])
            counts += (np.array([s,v,x])+2)%8==0
            selected.append(u)
            delta = (a["costs"][0,w,j,41,2]-a["costs"][0,w,j,42,2])/200
            out.append(f"| {phase} | {name} | {r} / {s+2} | {u} / {v+2} | {x+2} | {m} | {delta:.6f} |")
        extrema.append(f"{phase} chose widths divisible by eight on {counts[0]} of nine restricted optima, "
                       f"{counts[1]} of nine full optima and {counts[2]} of nine XOR optima. "
                       f"The full grid selected {len(set(selected))} distinct programs.")
    return [*out,"",*extrema]


def priors(doc,a):
    values = a["weights"][:,:,1]
    weights = values[:,:,0]
    out = ["## Which rules received the most initial mass?","",
           "A rule number encodes its eight transition bits. Each row counts all 144 paired query visits. "
           "A maximum uses the first tie. The effective count is the reciprocal of the sum of squared prior masses, "
           "averaged over visits. The last columns give mean initial probability assigned to the three controls. "
           "The restricted prior has no subtraction or addition program.","",
           "| Prior | Distinct vectors | Distinct maxima | Effective rules | XOR | Subtraction | Addition |",
           "| --- | ---: | ---: | ---: | ---: | ---: | ---: |"]
    for name,rows,ids in (("Foreign",weights,range(256)),("Shuffle",values[:,:,1],range(256)),
                          ("Local",values[:,:,2],range(256)),("Displaced",values[:,:,3],range(256)),
                          ("Restricted",a["small"][:,:,1],MEMORYLESS)):
        distinct = len(np.unique(rows.reshape(-1,len(ids)),axis=0))
        maxima = len(np.unique(rows.argmax(axis=2)))
        effective = (1/(rows**2).sum(axis=2)).mean()
        masses = [f"{rows[:,:,ids.index(k)].mean():.6f}" if k in ids else "—" for k in (0,SUB,ADD)]
        out.append(f"| {name} | {distinct} | {maxima} | {effective:.3f} | "+" | ".join(masses)+" |")
    out.extend(["","The next table lists the highest-mass foreign program for each of the eight eligible segment "
                "panels. Seeds eight apart have identical training observations. The four growing histories reuse only "
                "earlier foreign segments. All rows use the same query within each home.","",
                "| Home | Panels 1 through 8 | Round 1 | Round 2 | Round 3 | Round 4 |",
                "| --- | --- | ---: | ---: | ---: | ---: |"])
    for w,name in enumerate(HOMES):
        panels = ", ".join(map(str,weights[:8,w].argmax(axis=1)))
        top = screen.growth(a["training"],w).argmax(axis=1)
        out.append(f"| {name} | {panels} | "+" | ".join(map(str,top))+" |")
    h = a["hashes"][:,:,1]
    hard = h[:,:,score.MENUS["hard"][0]]
    controls = h[:,:,11:30]
    common = int((controls==hard[...,None]).any(axis=2).sum())
    out.extend(["",f"Hard produced the same forecast as an arithmetic or memoryless control on {common} of 144 queries. "
                f"Among {doc['distinct_query']+doc['duplicate_query']:,} feasible query trajectories, "
                f"{doc['duplicate_query']:,} repeated an earlier forecast in their visit. Across support and query "
                f"including hindsight, {doc['duplicate_within']:,} of {doc['duplicate_within']+doc['distinct_within']:,} were "
                "duplicates. Identity here requires a matching digest of all 1,600 wire codes. XOR and Memory0 coincide by design."])
    return out


def accounting(doc,a):
    w,wake = doc["physical"],doc["wake"]
    return ["## Physical work and checkpoint checks","",
            f"Historical fitting, both private fragments, the grid searches, history diagnostics and the native restart took "
            f"**{doc['cpu_s']:.2f} CPU seconds** and **{doc['elapsed_s']:.2f} elapsed seconds**. The counts below "
            "measure work sizes. One mixture term is one input to a weighted prediction.","",
            f"* Native execution used {w['native_visits']:,} visits and compared {w['compared_packets']:,} complete "
            f"packets across both schedules. The seed 16 wake at support byte 81 reproduced all {wake['next_predictions']:,} "
            f"remaining packets and the synchronized state. Native work was {doc['steps_with_wake']:,} neuron steps "
            f"including {wake['steps']:,} restart steps.",
            f"* Across {w['training_segments']} historical segments and {w['recipient_segments']} private fragments, "
            f"the regular and displaced banks produced {w['bank_codes']:,} individual wire predictions. "
            f"Width averaging used {w['width_terms']:,} terms and yielded {w['rule_codes']:,} rule forecasts. "
            f"The four retrospective paths required {w['search_replay']:,} independent price checks.",
            f"* The top-four control computed {w['top_bank_terms']:,} lag forecasts, reindexed {w['top_reindexed']:,} earlier "
            f"entries and generated {w['top_suffix_codes']:,} suffix codes. The channel controls used {w['channel_codes']:,} codes.",
            f"* The comparison computed {w['priors']:,} priors including 36 growing priors, plus {w['permutations']:,} "
            "permutations. Verification and reporting reconstruct priors again. A full binary64 prior occupies 2,048 bytes. "
            "A memoryless prior occupies 128 bytes. A single uncompressed 1,600-tick width grid of 16-bit codes occupies "
            f"{1600*32*256*2:,} bytes before reductions and temporary arrays. The stored regular grids and rule costs "
            f"occupy {a['grid'].nbytes+a['program'].nbytes:,} bytes before compression.",
            f"* Uniform-start private updating used {w['private_terms']:,} terms. Frozen uniform averaging used "
            f"{w['uniform_terms']:,}. Learned online mixtures used {w['online_terms']:,} terms and frozen foreign mixtures "
            f"{w['frozen_terms']:,}. History mixtures used {w['history_terms']:,} terms. The judge priced "
            f"{w['external_prices']:,} external outputs and {w['history_prices']:,} growing-history predictions.",
            "* The original denominator adds 5,504 program bits and 51,200 steps at 1/65,536 bit per step to pooled raw loss "
            "per query. Additional fitting, support, search, storage and evaluation costs are waived at this exploratory gate. "
            "The repeated home comparison cannot establish matched-compute superiority, retention or transfer to new kinds.",""]


def render(doc,a):
    p,z = doc["pooled"],doc["history"]
    names = ("R1","R2","R3","R4","Private","XOR","Subtraction","Split")
    display = dict(z,switches=[f"{v:.6f}" for v in z["switches"]])
    effective = ", ".join(f"{v:.3f}" for v in z["effective"])
    body = menus(doc,score)
    body[2] = ("Rates are cumulative raw losses in bits per byte. Lower is better. Choose the first cheapest trajectory "
               "on 200 support bytes and keep its index fixed through every query prefix. Base includes the seven original "
               "choices and all first-group controls through Private. Full adds Adapt. Null adds Shuffle. Restricted excludes "
               "the six native paths and retains neutral. The retrospective searches are absent from every forward menu.")
    out = ["# Transferring a distribution over one-bit state programs","",opening(doc),"",
           f"Earlier support chose Adapt in {p['full_adapt_selected']} of 144 visits with the full reference and "
           f"{p['restricted_full_adapt_selected']} without the native options. Adding Adapt changed {p['full_changed_base']} "
           f"query paths relative to Base. The signed saving was {p['forward_full_vs_base_pct']:+.6f}% of the original charge. "
           f"At 200 bytes Adapt cost {p['adapt_bpb200']:.5f} bits per byte, Private {p['private_bpb200']:.5f}, "
           f"Small {p['small_bpb200']:.5f} and XOR {p['xor_bpb200']:.5f}.","",
           *bounds(doc,a),"","## What the controls measure","",
           "At each bit a program transforms the observation by XOR with the preceding word's matching bit and the incoming "
           "state. It estimates a private transformed rate at that position and inverts it before predicting. Only after "
           "disclosure does it update counts and the state. The state resets at each word boundary. All regular programs "
           "average widths 2 through 33 online, starting uniformly, except in the fixed-width diagnostic searches.","",
           f"XOR uses program 0. Subtraction uses program {SUB} and addition {ADD}. Memory0 through Memory15 use programs "
           f"{', '.join(map(str,MEMORYLESS))}, respectively. These updates ignore the incoming state when computing the next state. "
           "Small private begins with equal masses on the 16 memoryless programs. Small learns those masses on other homes. "
           "Uniform keeps equal masses on all 256 programs. Private updates those masses online.","",
           "Adapt starts from an average of historical votes over the full bank, with 1/32 uniform smoothing. Each eligible "
           "128-byte foreign segment gets one vote. Shuffle permutes that prior. Local learns from an equal volume of "
           "historical destination data. Frozen holds the foreign weights fixed while the individual programs continue adapting. "
           "Hard uses the highest initial foreign mass. Displaced replaces the matching bit with the next cyclic position in "
           "the previous completed word and refits the prior. Displaced private uses that bank from a uniform start.","",
           "Top4 uses four ranked private lags. Phase estimates separate marginal rates per channel. Shared and Split use "
           "ordered channel histories, with counts shared across channels or kept separate, respectively.","",
           *priors(doc,a),"",*windows(doc),"","## History intervention","",
           "Each round adds two 128-byte segments per other home, retaining equal votes and fixed smoothing. The query "
           "stays unchanged. Prior movement is the mean sum of absolute weight changes across the nine homes. Changed "
           "forecasts count wire differences out of 14,400 predictions. The final four controls have fixed histories.","",
           f"The mean effective rule counts over rounds one through four were {effective}. These deterministic curves "
           "cannot establish sustained transfer across generations.","",
           *history(display,names,"Prior movement"),"",*destinations(doc,names),"",*body,*accounting(doc,a),
           "[Design](../SCREEN.md) · [Receipt](summary.json) · [Costs and digests](paths.npz) · [Generator](../report.py)"]
    return "\n".join(out)+"\n"


if __name__=="__main__":
    from carry.verify import verify
    doc = verify()
    with np.load(screen.DEST/"paths.npz",allow_pickle=False) as a:
        write(screen.DEST/"RESULTS.md",render(doc,a))
