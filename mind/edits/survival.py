"""Describe promotion and later utility from the public, per-depth event totals."""
from pathlib import Path
import json
import numpy as np
from compare import digest
from edits import score
from hiring.controls import check
from metastep.retention import SCALE
from renewal.report import write

DEST = Path("edits/results")


def totals(a):
    # Nine homes, eight panels, thirteen arms. Count one copy of repeated panels.
    x = a["trials"][:,1]
    rounds = a["rounds"]
    check(x.shape==(9,8,13,3,2,9) and rounds.shape==(9,4,3,2,9),"Invalid edit events")
    check(np.array_equal(x[:,:,:7],np.broadcast_to(x[:,:1,:7],x[:,:,:7].shape)),
          "Panel-dependent control")
    check(not x[:,:,5].any() and not x[:,:,9,1:].any() and not x[:,:,10,:,1].any(),
          "Forbidden branch in a control")
    check((x[:,:,11,...,0]==x[:,:,11,...,3]).all(),"Unchecked rejected an edit")
    for group in (x,rounds):
        proposed,validated,positive,accepted,wins,ties,_,saved,ticks = np.moveaxis(group,-1,0)
        check((proposed==validated).all() and (positive<=accepted).all() and
              (accepted<=validated).all() and (wins+ties<=accepted).all() and
              (ticks>=64*accepted).all() and (ticks<=128*accepted).all() and
              (np.abs(saved)<=7*ticks*SCALE).all(),"Inconsistent event totals")
    arms = [row[:1] if j<7 else row for j,row in enumerate(x.transpose(2,1,0,3,4,5))]
    return [row.sum(axis=(0,1)) for row in arms],rounds.sum(axis=0),x[:,:,7].sum(axis=1)


def line(name,r):
    n,v,positive,accepted,wins,ties,gain,saving,ticks = r
    rate = f"{100*wins/accepted:.2f}%" if accepted else "—"
    value = f"{saving*8/(ticks*SCALE):+.6f}" if ticks else "—"
    return (f"| {name} | {n:,} | {v:,} | {positive:,} | {accepted:,} | {wins:,} | {ties:,} | "
            f"{rate} | {gain/SCALE:+.3f} | {saving/SCALE:+.3f} | {value} |")


def render(a):
    methods,rounds,homes = totals(a)
    headers = ["| Group | Proposed | Validated | Positive | Accepted | Won again | Tied | Won % | Validation bits | Next bits | Next b/B |",
               "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |"]
    out = ["# Did an accepted edit still help one block later?","",
           "Every proposal counted here has time for both validation and a subsequent test on "
           "the query. A proposed child normally has to beat its parent over the next 128 disclosed "
           "bits. Compare every accepted child with the same parent on the following 128 bits or "
           "the final 64 bits. The two paths retain all earlier observations. Positive values "
           "mean the child cost less. Ties count as neither wins nor losses.","",
           "Validation bits sum the gains of all proposed actions including losses. Next bits "
           "sum gains only after adoption. The percentage divides wins by acceptances. The last "
           "column divides next bits by the number of tested width ticks and multiplies by eight. "
           "These totals include overlapping views of the same bits, with prices rounded to "
           "2⁻²⁰ bits. They measure the edit locally. The [primary comparisons](RESULTS.md) "
           "price the actual Bayesian mixture.","",
           "## Proposals across methods","",
           "The first seven methods use one copy per home. The six panel-dependent methods "
           "use one copy of each of eight panels per home. For Exhaustive the proposal column "
           "counts the best action from each eight-way competition in the same validation block. "
           "Its performance on the subsequent block measures selection optimism. Unchecked "
           "accepts every proposal, even after losses.","",*headers]
    for name,m in zip(score.MODES,methods,strict=True):
        out.append(line(name.replace("_"," ").capitalize(),m.sum(axis=(0,1))))
    out += ["","## Paired Edit by operation and resulting depth","",*headers]
    for k,depth in enumerate(methods[7],1):
        for j,name in enumerate(("Refine","Predict error")):
            out.append(line(f"{k} · {name}",depth[j]))
        out.append(line(f"{k} · Both",depth.sum(axis=0)))
    out += ["","A deeper node follows earlier successes. Comparisons by depth therefore "
            "condition on different histories. Shallow removes further composition on the same "
            "streams and is the direct intervention.","","## Paired Edit across destinations","",*headers]
    from edits.capacity import HOMES
    for name,home in zip(HOMES,homes,strict=True):
        out.append(line(name,home.sum(axis=(0,1))))
    out += ["","## Chronological fits","",
            "One policy per home in each round. Every policy uses 256 additional historical "
            "bytes per donor relative to the preceding round.","",*headers]
    for i,r in enumerate(rounds,1):
        out.append(line(str(i),r.sum(axis=(0,1))))
    out += ["","All figures come from the [primary archive](paths.npz). No additional raw "
            "observations or training. The [fixed comparison](../SCREEN.md) remains decisive.",""]
    return "\n".join(out)


if __name__=="__main__":
    d = json.loads((DEST/"summary.json").read_text())
    check(d["evidence"]["paths.npz"]==digest(DEST/"paths.npz"),"Primary digest")
    with np.load(DEST/"paths.npz",allow_pickle=False) as a:
        write(DEST/"SURVIVAL.md",render(a))
