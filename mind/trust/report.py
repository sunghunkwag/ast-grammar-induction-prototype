"""Verify all seed receipts before publishing the decision, traces and real work."""
import csv
from hashlib import sha256
import json
from math import fsum,isfinite
from pathlib import Path
from statistics import fmean
from struct import unpack

from checkpoint import load
from compare import digest,MANIFEST
from hiring.controls import check
from hiring.stats import _interval
from trust.run import path, protocol, refs
from trust.stats import analyze, SEEDS, GENERATIONS, WORLDS, ARMS
from trust.screen import DEST


def table(filename,rows):
    with (DEST/filename).open("w",newline="") as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def totals(work):
    stages=("home","target","solo")
    index={(r["seed"],r["generation"],r["stage"]):r for r in work}
    check(len(index)==len(work)==16*4*3,"Work ledger has omissions or duplicates")
    for s in SEEDS:
        for g in GENERATIONS:
            for stage,size in zip(stages,(2304,1200,6*(2304*g+200))):
                r=index[s,g,stage]
                check(r["steps"]==256*size and all(isfinite(r[k]) and r[k]>0
                      for k in ("cpu_seconds","wall_seconds")),"Incorrect work")
    out={}
    for stage in (*stages,"total"):
        subset=[r for r in work if stage=="total" or r["stage"]==stage]
        steps=sum(r["steps"] for r in subset)
        out[stage]=dict(steps=steps,paired_ticks=steps//32,gate_updates_including_shadow=6*(steps//32),
                        cpu_seconds=fsum(r["cpu_seconds"] for r in subset),
                        summed_wall_seconds=fsum(r["wall_seconds"] for r in subset))
    return out


def price(raw,g,arm):
    # Counterfactual stand-alone storage and network steps. No billing for
    # shadow controls. As in v2 the program is paid at each scored visit.
    single=arm in ("transfer","cold","solo")
    params=dict(joint=12,errors=4,disagreement=3,intercept=1,frozen=12,
                fresh=12,half=0,solo_blend=12)
    cost=1536 if single else 3072+32*params[arm]
    home=0 if arm in ("solo","solo_blend","cold") else 9*g
    # Local, fixed-half and transfer controls need only the A donor.
    donor_cost=1536 if arm in ("fresh","half","transfer") else cost
    mult=128 if single else 256
    history_steps=128 if arm in ("fresh","half","transfer") else mult
    steps=mult*(200+(2304*g if arm in ("solo","solo_blend") else 0))
    return raw+(cost+steps/65536+home*(donor_cost+256*history_steps/65536)/6)/200


def collect():
    spec=protocol()
    homes,targets,traces,work,states=[],[],[],[],[]
    for s in SEEDS:
        state,m=load(path(s))
        check(m["seed"]==s and m["files"]==spec and len(m["states"])==len(m["rules"])==4
              and sha256(state).hexdigest()==m["states"][-1],"Incomplete state")
        ref=refs(s)
        for name in ("work","homes","traces","targets"):
            check(all(r["seed"]==s for r in m[name]),"Seed mismatch")
        for row in m["homes"]:
            g,w=row["generation"],row["world"]
            check(row["a_sha256"]==ref[g,w,"full"] and row["steps"]==65536,
                  "Original hiring trajectory changed")
            if g==1:
                check(row["b_sha256"]==ref[1,w,"cold"],"Local screen trajectory changed")
            rates=row.pop("rates")
            homes.append({**row,**{k:v["raw_bits"] for k,v in rates.items()}})
        for row in m["traces"]:
            g,w=row["generation"],row["world"]
            solo=row["stage"]=="solo"
            check(row["a_sha256"]==ref[g,w,"solo" if solo else "full"]
                  and (solo or row["b_sha256"]==ref[g,w,"cold"])
                  and row["steps"]==256*(200+(2304*g if solo else 0)),"Target drift")
            traces.append(row)
        for g,rule in enumerate(m["rules"],1):
            params=unpack("<24f",bytes.fromhex(rule))
            check(all(abs(v)<=4 for v in params[:12]) and
                  all(isfinite(v) and v>=0 for v in params[12:]),"Invalid gate")
            states.append(dict(seed=s,generation=g,state_sha256=m["states"][g-1],
                               gate_and_optimizer_le_hex=rule))
        targets.extend(m["targets"])
        work.extend(m["work"])
    home_idx={(r["seed"],r["generation"],r["world"]):r for r in homes}
    trace_idx={(r["seed"],r["generation"],r["world"],r["stage"]):r for r in traces}
    check(len(home_idx)==len(homes)==576 and len(trace_idx)==len(traces)==768,
          "Missing or duplicate traces")
    targets.sort(key=lambda r:(r["seed"],r["generation"],r["world"],r["arm"]))
    d=analyze(targets)
    d.update(files=spec,work=totals(work),home={})
    for g in GENERATIONS:
        base=fsum(home_idx[s,g,w]["transfer"] for s in SEEDS for w in range(9))
        saved=_interval((fsum(home_idx[s,g,w]["transfer"]-home_idx[s,g,w]["joint"]
                                for w in range(9))/2304) for s in SEEDS)
        d["home"][str(g)]=dict(savings=saved,common_tariff_pct=100*saved["mean"]*2304*16/
                              (base+144*1536.5))
        r=d["generations"][str(g)]
        r["mean_trust"]=fmean(trace_idx[s,g,w,"target"]["mean_trust"] for s in SEEDS for w in WORLDS)
        for arm,a in r["arms"].items():
            a["standalone_bpb"]=price(a["raw_bpb"]["200"],g,arm)
    dataset={"targets.csv":targets,"donors.csv":homes,"states.csv":states,
             "traces.csv":traces,"work.csv":work}
    for filename,rows in dataset.items():
        table(filename,rows)
    d["evidence"]={name:digest(DEST/name) for name in dataset}
    return d


def band(r):
    return f'{r["mean"]:+.5f} [{r["lower"]:+.5f}, {r["upper"]:+.5f}]'


def render(d):
    with MANIFEST.open() as f:
        kinds={int(r["id"]):r["kind"] for r in csv.DictReader(f,delimiter="\t")}
    joint=d["learning"]["joint"]
    verdict="passed" if d["wall_pass"] else "failed"
    lines=["# Learning when to trust transfer","",
           f'**The development test {verdict}.** {joint["qualifying_count"]} of 16 seeds met the '
           'three consecutive, positive, nonshrinking gain requirement. The minimum was 12. '
           'The six target streams are exposed development data. No independent exam claim follows.',"",
           "The [registered decision](../PLAN.md) uses the average raw bits per byte at 25, 100 and "
           "200 fresh bytes, averaged over six targets per seed. Lower is better. Positive savings favor "
           "the later generation. Intervals are paired 95% Student intervals conditional on these streams. "
           "The per-kind estimates are descriptive.","",
           "| Transition | Joint savings | Wins | Transfer alone | Additional progress |",
           "| --- | ---: | ---: | ---: | ---: |"]
    for label,v in joint["savings"].items():
        base=d["learning"]["transfer"]["savings"][label]
        lines.append(f'| {label} | {band(v)} | {v["wins"]}/16 | {band(base)} | {band(d["joint_minus_transfer"][label])} |')
    lines += ["","## Joint adaptation","",
              "| Generation | 25 bytes | 100 bytes | 200 bytes | Learning cost | Mean weight on transfer | Steps per birth |",
              "| --- | ---: | ---: | ---: | ---: | ---: | ---: |"]
    for g,r in d["generations"].items():
        v=r["arms"]["joint"]
        x=v["raw_bpb"]
        lines.append(f'| {g} | {x["25"]:.5f} | {x["100"]:.5f} | {x["200"]:.5f} | {v["learning_cost"]:.5f} | {r["mean_trust"]:.3f} | {256*(2304*int(g)+200):,} |')
    lines += ["","## Matched comparison at 200 bytes","",
              "Positive differences favor the joint rule. The matched charge includes two predictors, "
              "12 weights and all allocated steps. The last column estimates each head in isolation using "
              "its own required paths and coefficient count, with donor charges split among six targets. "
              "A cold deployment discards all donor work. Replay spends all prior steps on disclosed target data.",
              "","| Generation | Arm | Raw | Matched | Control minus joint | Standalone |",
              "| --- | --- | ---: | ---: | ---: | ---: |"]
    for g,row in d["generations"].items():
        for arm,v in row["arms"].items():
            delta=band(row["minus_joint"][arm]) if arm!="joint" else "—"
            lines.append(f'| {g} | {arm} | {v["raw_bpb"]["200"]:.5f} | {v["charged_bpb"]:.5f} | {delta} | {v["standalone_bpb"]:.5f} |')
    lines += ["","## Generation 4 differences by kind", "",
              "| Kind | Transfer minus joint | Solo minus joint | Solo blend minus joint |",
              "| --- | ---: | ---: | ---: |"]
    for w,row in d["generations"]["4"]["by_world"].items():
        lines.append(f'| {kinds[int(w)]} | {band(row["transfer"])} | {band(row["solo"])} | {band(row["solo_blend"])} |')
    lines += ["","## Home comparison with the perfect selector","",
              "Only the first home pass uses the observations in the [feasibility screen](screen.json). "
              "Use the same original common tariff here to isolate the forecast change. "
              "The real program costs in the target comparison remain separate.","",
              "| Generation | Transfer minus joint | Reduction at original tariff |",
              "| --- | ---: | ---: |"]
    for g,v in d["home"].items():
        lines.append(f'| {g} | {band(v["savings"])} | {v["common_tariff_pct"]:+.5f}% |')
    lines += ["","## Measured work","",
              "| Shared execution | Neuron steps | Paired ticks | CPU seconds | Sum of job seconds |",
              "| --- | ---: | ---: | ---: | ---: |"]
    for key,v in d["work"].items():
        lines.append(f'| {key} | {v["steps"]:,} | {v["paired_ticks"]:,} | {v["cpu_seconds"]:.2f} | {v["summed_wall_seconds"]:.2f} |')
    lines += ["","Each tick includes both networks, their speculative updates, both hiring passes and six trust calculations "
              "including discarded updates. Shared donor training and common predictions are counted once. "
              "The solo comparison spends the entire historical budget per target. Timing includes native workers "
              "and scoring. Four jobs overlap. Calibration, reporting, benchmark, checkpoint I/O and restoration "
              "are separate. Earlier prefixes match sample counts, with less cumulative replay compute than at 200 bytes.",
              "","[Decisions and paired intervals](summary.json) · [All target observations](targets.csv) · "
              "[Forecast hashes](traces.csv) · [Donor visits](donors.csv) · [Checkpoints and weights](states.csv) · "
              "[Work receipts](work.csv)",""]
    return "\n".join(lines)


if __name__=="__main__":
    data=collect()
    (DEST/"summary.json").write_text(json.dumps(data,indent=2,allow_nan=False)+"\n")
    (DEST/"RESULTS.md").write_text(render(data))
    print(data["checks"],data["wall_pass"])
