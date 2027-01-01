"""Reproduce the automata study tables from the verified public evidence."""
import numpy as np

from automata import score
from automata.screen import DEPTHS, DEST, FITS
from automata.verify import verify
from innovation.report import HOMES
from pooling.report import destinations, history, opening
from renewal.report import menus, write


def optimization(doc,a):
    z = doc["history"]
    # Each fragment's hindsight fit is independent of the native seed.
    loss,slack,rounding = a["bounds"][0,:,1].transpose(2,0,1)
    floor = np.maximum(0.,loss-slack-rounding)
    out = ["## How much could better fitting recover?","",
           f"**The numerical upper estimate is {z['upper_pct']:.6f}% of the original charge.** "
           "It allows each query to use its own best depth and any fixed distribution over the 513 programs. "
           "All keys in that query start with the same distribution. The comparison retains free fallback to Base.","",
           "These are averages over the nine queries at each depth, in bits per 200 bytes. Each distinct key costs one neutral first prediction. "
           "The unrounded loss includes those first visits. The optimization slack bounds further savings against the unrounded fit. "
           "Subtracting that slack and the favorable rounding allowance gives the estimated cost floor.","",
           "| Depth | First visits | Unrounded loss | Mean slack | Largest slack | Rounding allowance | Mean floor |",
           "| ---: | ---: | ---: | ---: | ---: | ---: | ---: |"]
    for j,d in enumerate(DEPTHS):
        first = a["first"][0,:,1,j].mean()
        out.append(f"| {d} | {first:.2f} | {loss[:,j].mean():.5f} | {slack[:,j].mean():.6f} | "
                   f"{slack[:,j].max():.6f} | {rounding[:,j].mean():.6f} | {floor[:,j].mean():.5f} |")
    out.extend(["","The judge checked the product of the sequential probabilities against the likelihood of each complete fragment. "
                "For the concave log likelihood, the maximum gradient component minus the number of eligible keys gives a tangent bound in nats. "
                "The judge converts this to bits and allows half a wire unit of favorable rounding at every tick. "
                "The diagnostic uses floating-point arithmetic. Its scope excludes switching depths, key-specific starting priors and refits within the query. "
                "Only the registered search determines eligibility.",""])
    return out


def accounting(doc,a):
    w = doc["physical"]
    wake = doc["wake"]
    stats = a["fit_stats"].sum(axis=0)
    out = ["## Fitting and evaluation work","",
           "Each row in a fit represents a key with at least one transition in an independent fragment. Repeated uses of a key in different fits count again. "
           "An expectation-maximization step uses two matrix-vector products over the likelihood table. The final column counts one cell per row, program and iteration. "
           "It measures the size of these updates, without counting every arithmetic instruction.","",
           "| Prior | Programs | Fits | Key rows | Iterations | Row × program × iteration |",
           "| --- | ---: | ---: | ---: | ---: | ---: |"]
    for label,row in zip(FITS,stats,strict=True):
        width = 5 if label=="reduced" else 513
        out.append(f"| {label.capitalize()} | {width} | "+" | ".join(f"{v:,}" for v in row)+" |")
    out.append("| Total | — | "+" | ".join(f"{v:,}" for v in stats.sum(axis=0))+" |")
    out.extend(["",f"The screen used **{doc['cpu_s']:.2f} CPU seconds** and **{doc['elapsed_s']:.2f} elapsed seconds**. "
                f"It included {w['full_fits']:,} full fits and {w['reduced_fits']:,} reduced fits. The history and hindsight diagnostics are included in these totals.","",
                f"* Native execution used {w['native_visits']:,} visits and compared {w['compared_packets']:,} complete packets under two schedules. "
                f"The 81-byte restart matched all {wake['next_predictions']:,} remaining packets and the synchronized state. "
                f"Total native work was {doc['steps_with_wake']:,} neuron steps, including {wake['steps']:,} restart steps.",
                f"* The judge used {w['training_segments']} training segments and {w['recipient_segments']} support or query fragments. "
                f"At three depths and including prefix refits, it processed {w['processed_bits']:,} bits. "
                f"The two Beta controls produced {2*w['processed_bits']:,} intermediate predictions. "
                f"Only {w['beta_predictions']:,} were needed for the complete recipient trajectories.",
                f"* Shared generation produced {w['model_predictions']:,} mixture forecasts and {w['diagnostic_forecasts']:,} additional growing-history forecasts. "
                f"After reusing common predictions across seeds, the judge priced {w['prices']:,} external method outputs in the main comparison. "
                "A full prior uses 4,104 bytes at binary64 precision, before private state or search memory.",
                "* For eligibility the denominator charges original pool loss plus 5,504 program bits and 51,200 steps at 1/65,536 bit per step per query. "
                "It waives extra fitting, support, evaluation and storage. The reduced and full controls have unequal costs. "
                "This home screen cannot establish a matched-compute advantage or generalization to unseen kinds.",""])
    return out


def render(doc,a):
    p = doc["pooled"]
    z = doc["history"]
    threshold = "missed" if doc["decision"]=="omit" else "reached"
    out = ["# Transferring a distribution over transition programs","",opening(doc),"",
           f"The [registered search](../SCREEN.md) **{threshold} the 2% implementation threshold**. "
           "Its retrospective expansion adds the three hindsight fits and the three ordinary foreign fits. "
           "The forward comparisons exclude all hindsight fits.","",
           f"Support selected the foreign addition in {p['full_adapt_selected']} of 144 visits with native options and "
           f"{p['restricted_full_adapt_selected']} of 144 without them. "
           f"The foreign prior used {p['adapt_bpb200']:.5f} bits per byte at 200 bytes. "
           f"The private refit used {p['private_bpb200']:.5f}, the historical local prior {p['local_bpb200']:.5f}, "
           f"and the simple frequency of ones {p['beta_bpb200']:.5f}. "
           "Each method here chose its own depth on earlier support. The [disjoint windows](WINDOWS.md) compare methods at a common depth.","",
           *optimization(doc,a),
           "## Reading the controls","",
           "Beta estimates the frequency of ones within a key. Change estimates its frequency of transitions. "
           "Uniform starts with equal program weights. Private refits the prior using only disclosed data every 400 ticks, then conditions on the earlier transitions at each key. "
           "It reuses that prefix for fitting and conditioning.","",
           "Adapt uses the prior learned from the other eight homes. Shuffle permutes rule identities within noise levels. "
           "Local trains on 1,024 historical bytes from the destination. Frozen skips posterior updates. Reduced fits five order-independent alternatives. "
           "The first visit to each key has no transition.","",
           f"The {doc['distinct_query']+doc['duplicate_query']:,} forward-eligible query trajectories included "
           f"{doc['duplicate_query']:,} duplicates within a visit. Including hindsight and both phases, "
           f"{doc['duplicate_within']:,} of {doc['duplicate_within']+doc['distinct_within']:,} trajectories repeated another forecast in that visit. "
           "The same foreign panels occur in seeds eight apart.","",
           "## Depth held fixed for the history comparison","",
           "The first round chooses a suffix depth for each home using only the preceding support. The four rounds and their four controls retain that depth. "
           "Each round adds two earlier segments from each other home. Prior movement is the mean sum of absolute changes in weights per destination. "
           "Forecast changes count differing wire codes across 14,400 query ticks. Increasing historical work and repeated destinations limit this comparison.","",
           ", ".join(f"{name} {d}" for name,d in zip(HOMES,z['depths'],strict=True))+".",""]
    names = ("R1","R2","R3","R4","Beta","Change","Uniform","Private")
    display = dict(z,switches=[f"{v:.6f}" for v in z["switches"]])
    out.extend([*history(display,names,"Prior movement"),"",
                "The mean prefix cost increased in round two, then decreased in rounds three and four. "
                "The final saving was smaller than the preceding one. These changes fail the sustained improvement pattern.","",
                *destinations(doc,names),""])
    body = menus(doc,score)
    body[2] = ("Each row gives cumulative query loss in raw bits per byte. Lower is better. Choose on all 200 support bytes and retain the index at every prefix. "
               "Base includes the seven original options plus Beta, Change, Uniform and Private. Full adds Adapt. Null adds Shuffle. "
               "Restricted versions remove the six native forecasts and retain a neutral half.")
    out.extend([*body,*accounting(doc,a),
                "[Design](../SCREEN.md) · [Receipt](summary.json) · [Costs and digests](paths.npz) · [Generator](../report.py)"])
    return "\n".join(out)+"\n"


if __name__=="__main__":
    doc = verify()
    with np.load(DEST/"paths.npz",allow_pickle=False) as a:
        write(DEST/"RESULTS.md",render(doc,a))
