"""Collect and independently verify the registered development panel."""
import csv
from hashlib import sha256
import json
from math import fsum,isfinite
from pathlib import Path
from statistics import fmean
from struct import unpack

from checkpoint import load
from compare import digest, MANIFEST
from fusion.run import path,protocol,refs
from fusion.diversity import describe
from fusion.screen import DEST
from fusion.stats import analyze,GENERATIONS,SEEDS,WORLDS,ARMS,METHODS
from hiring.controls import check
from hiring.stats import _interval
from trust.report import band,price


def table(name,rows):
    with (DEST/name).open("w",newline="") as f:
        out = csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator="\n")
        out.writeheader()
        out.writerows(rows)


def costs(work):
    stages = ("home","retention",*ARMS[:11],"solo","solo_local")
    indexed = {(int(r["seed"]),int(r["generation"]),r["stage"]):r for r in work}
    check(len(indexed)==len(work)==len(SEEDS)*4*len(stages),"Work cells")
    for seed in SEEDS:
        for g in GENERATIONS:
            for stage in stages:
                r = indexed[seed,g,stage]
                n = 6*(200+(2304*g if stage in ("solo","solo_local") else 0))
                n = {"home":2304,"retention":1800}.get(stage,n)
                check(int(r["steps"])==256*n and all(isfinite(float(r[k])) and float(r[k])>0
                      for k in ("wall_seconds","cpu_seconds")),"Incorrect physical work")
    summary = {}
    for stage in (*stages,"total"):
        rows = [r for r in work if r["stage"]==stage or stage=="total"]
        steps = sum(int(r["steps"]) for r in rows)
        summary[stage] = dict(steps=steps,paired_ticks=steps//32,
                              cpu_seconds=fsum(float(r["cpu_seconds"]) for r in rows),
                              summed_wall=fsum(float(r["wall_seconds"]) for r in rows))
    return summary


def standalone(raw,g,arm):
    if arm in ("transfer","cold","solo","solo_blend","joint"):
        return price(raw,g,arm)
    if arm=="solo_local":
        return price(raw,g,"solo_blend")
    if arm in ("uniform","local"):
        return price(raw,g,"joint")
    # One generated learner and one donor distribution per visit, amortized over six forks.
    return price(raw,g,"joint")+2048*(1+9*g/6)/200


def retention(rows):
    index = {(int(r["seed"]),int(r["generation"]),int(r["world"])):float(r["raw_bits"])/200
             for r in rows}
    check(len(index)==len(rows)==16*4*9,"Retention cells")
    values = {str(g):[fmean(index[s,g,w] for w in range(9)) for s in SEEDS] for g in GENERATIONS}
    return dict(raw_by_generation={g:fmean(v) for g,v in values.items()},
                forgetting=_interval(y-x for x,y in zip(values["1"],values["4"])),
                by_world={str(w):_interval(index[s,4,w]-index[s,1,w] for s in SEEDS)
                          for w in range(9)})


def audit(targets,traces,homes):
    expected = {(s,g,w,a) for s in SEEDS for g in GENERATIONS for w in WORLDS
                for a in (*ARMS[:11],"solo","solo_local")}
    records = {(int(r["seed"]),int(r["generation"]),int(r["world"]),r["arm"]):r for r in traces}
    check(set(records)==expected and len(records)==len(traces),"Missing trace")
    seen = {s:refs(s) for s in SEEDS}
    for r in homes:
        check(seen[int(r["seed"])].pop((int(r["generation"]),int(r["world"]),"home"))==
              r["trace_sha256"],"Donor drift")
    for (s,g,w,a),r in records.items():
        solo = a in ("solo","solo_local")
        ref = records[s,g,w,"solo" if solo else "joint"]
        check(r["b_sha256"]==ref["b_sha256"],"Private second bank drift")
        if a in ("joint","solo"):
            check(seen[s].pop((g,w,"solo" if solo else "target"))==r["trace_sha256"],
                  "Joint trajectory drift")
        if a in METHODS:
            frozen = records[s,g,w,a+"_frozen"]
            check(all(r[k]==frozen[k] for k in ("addresses","prior_sha256")),"Birth changed")
        if a=="uniform":
            check(r["addresses"]==records[s,g,w,"local"]["addresses"],"Local initialization drift")
        n = 0 if a in ("joint","solo") else 7*(6+72*g*int(solo))
        check([int(r[k]) for k in ("visits","blocks","syntheses","proposals","changed","steps")]==
              [9*g,72*g+6,9*g+1,n,n,256*(200+2304*g*int(solo))],"Counter mismatch")
    check(not any(seen.values()),"Missing reference")
    with Path("trust/results/targets.csv").open() as f:
        old = {(int(r["seed"]),int(r["generation"]),int(r["world"]),r["arm"]):r
               for r in csv.DictReader(f) if r["arm"] in ("joint","cold","transfer","solo","solo_blend")}
    check(len(old)==1920,"Reference count")
    for t in targets:
        if t["arm"] in ("joint","cold","transfer","solo","solo_blend"):
            r = old.pop((int(t["seed"]),int(t["generation"]),int(t["world"]),t["arm"]))
            check(all(float(t[k])==float(r[k]) for k in ("prefix25","prefix100","raw_bits","steps")),
                  "Reference costs changed")
    check(not old,"Missing baseline")
    return dict(baseline_packets=1344,baseline_costs=1920,trace_count=len(traces),
                proposed_changes=sum(int(r["changed"]) for r in traces))


def collect():
    spec = protocol()
    tables = {k:[] for k in ("donors","targets","traces","work","states","retention")}
    for seed in SEEDS:
        state,m = load(path(seed))
        check(m["seed"]==seed and m["files"]==spec and len(m["states"])==len(m["rules"])==4
              and sha256(state).hexdigest()==m["states"][-1],"Incomplete checkpoint")
        for k in ("work","targets","traces","retention"):
            check(all(r["seed"]==seed for r in m[k]),"Seed drift")
            tables[k].extend(m[k])
        for r in m["homes"]:
            rates = r.pop("rates")
            tables["donors"].append({**r,"raw_bits":rates["joint"]["raw_bits"]})
        for g,policies in enumerate(m["rules"],1):
            for code in policies:
                check(all(0<=v<=1 for v in unpack("<64f",bytes.fromhex(code))),"Invalid policy")
            tables["states"].append(dict(seed=seed,generation=g,state_sha256=m["states"][g-1],
                                         **dict(zip(METHODS,policies,strict=True))))
    hashes = {}
    for key,rows in tables.items():
        rows.sort(key=lambda r:(r["seed"],r["generation"],r.get("world",0),r.get("arm","")))
        name = key+".csv"
        table(name,rows)
        hashes[name] = digest(DEST/name)
    d = analyze(tables["targets"])
    for g,row in d["generations"].items():
        for a,v in row["arms"].items():
            v["standalone_bpb"] = standalone(v["raw_bpb"]["200"],int(g),a)
    d.update(files=spec,evidence=hashes,work=costs(tables["work"]),
             diversity=describe(tables["traces"],tables["states"],tables["targets"]),
             retention=retention(tables["retention"]),
             audit=audit(tables["targets"],tables["traces"],tables["donors"]))
    return d


def render(d,diagnostic):
    with MANIFEST.open() as f:
        kinds = {str(int(r["id"])):r["kind"] for r in csv.DictReader(f,delimiter="\t")}
    lines = ["# Causal generation of address programs","",
             "**Development result — "+(", ".join(d["qualified"]) or "all three methods failed")+".**",
             "","The [registered decision](../PLAN.md) requires three successive positive, nonshrinking "
             "savings in the same 12 or more of 16 seeds. Each cost averages raw bits per byte at "
             "25, 100 and 200 bytes and then across six fixed public newcomers. Positive savings favor "
             "the later generation or the method under test. Brackets show two-sided 95% paired "
             "Student intervals over seeds. The gate also requires the 98⅓% lower bounds to be positive "
             "for three transitions and all ten final controls. This adjustment covers the three methods "
             "in this study only. Repeated use of development data makes these results exploratory.","",
             "| Method | Qualifying seeds | 1 → 2 | 2 → 3 | 3 → 4 | 1 → 4 |",
             "| --- | ---: | ---: | ---: | ---: | ---: |"]
    for method in (*METHODS,"joint","transfer","solo_blend","solo_local"):
        v = d["learning"][method]
        gains = " | ".join(band(r) for r in v["savings"].values())
        lines.append(f'| {method} | {v["qualifying_count"]}/16 | {gains} |')
    lines += ["","## Starting addresses and later rewrites","",
              "These [secondary comparisons](../DIAGNOSTIC.md) replay generation 4 and keep the "
              "initial address program identical. The birth-only control applies the original local "
              "mutation scheme. The first 512 predictions match exactly within each pair. Of six generated "
              "trials per nonconstant slot, five have a full evaluation window before the end of the 200-byte "
              "visit. Promotions count switches to those challengers. Values are descriptive savings in "
              "bits per byte, with 96 visits per method.","",
              "| Method | Birth only vs joint | Added by rewrites | Total vs joint | Promotions |",
              "| --- | ---: | ---: | ---: | ---: |"]
    for method in METHODS:
        v = diagnostic["results"][method]
        lines.append(f'| {method} | {band(v["birth"])} | {band(v["rewrite"])} | {band(v["total"])} | '
                     f'{v["promoted"]}/{v["eligible"]} |')
    lines += ["","## Learning curves and costs","",
              "Lower is better. All columns use bits per fresh byte. The matched and standalone "
              "columns price the 200-byte endpoint. The latter charges the necessary program, separates "
              "smaller controls and shares donor costs across six recipients. The fixed matched price "
              "includes 5,504 bits and 1/65,536 bit per neuron step. Dynamic memory is excluded. "
              "A transferred lag vector alone costs 2,048 bits, or 10.24 bits per byte at this length.","",
              "| Generation | Method | 25 | 100 | 200 | Learning cost | Matched | Standalone |",
              "| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |"]
    for g,row in d["generations"].items():
        for arm in ARMS:
            v = row["arms"][arm]
            rates = " | ".join(f"{x:.5f}" for x in v["raw_bpb"].values())
            lines.append(f'| {g} | {arm} | {rates} | {v["learning_cost"]:.5f} | '
                         f'{v["charged_bpb"]:.5f} | {v["standalone_bpb"]:.5f} |')
    final = d["generations"]["4"]
    lines += ["","## Matched savings at generation 4, 200 bytes","",
              "Local clears the lag prior while preserving upstream transfer. Solo local uses only disclosed "
              "target history. Frozen keeps the birth prior fixed during proposals. Frozen contrasts are diagnostic.","",
              "| Method | Comparator | Comparator minus method | Adjusted lower | Wins |",
              "| --- | --- | ---: | ---: | ---: |"]
    for method in METHODS:
        for arm in d["methods"][method]["required"]+[method+"_frozen"]:
            r = final["minus"][method][arm]
            lines.append(f'| {method} | {arm} | {band(r)} | {r["lower_adj"]:+.5f} | {r["wins"]}/16 |')
    lines += ["","## Per-stream savings over prior joint trust at generation 4","",
              "| Stream | Pool | Agree | Residual |","| --- | ---: | ---: | ---: |"]
    for w,v in final["by_world"].items():
        lines.append("| "+kinds[w]+" | "+" | ".join(band(v[m]["joint"]) for m in METHODS)+" |")
    lines += ["","## How the generated addresses changed","",
              "This descriptive check counts one bank per seed. All six recipients have the same birth "
              "before observing their private streams. The effective number of lags is the reciprocal of "
              "the sum of squared first-draw probabilities. Distance is total variation between successive "
              "first-draw distributions. Changed slots ignore tap order. Novel counts are out of 96 "
              "multi-tap slots per method and generation, relative to the same seed’s original joint birth.","",
              "| Method | Generation | Distinct distributions | Banks | Effective lags | Distance | Changed slots of 7 | Novel slots |",
              "| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |"]
    for method,rows in d["diversity"].items():
        for g,v in rows.items():
            tv = "—" if g=="1" else f'{v["mean_first_draw_tv"]:.4f}'
            change = "—" if g=="1" else f'{v["mean_changed_slots"]:.2f}'
            lines.append(f'| {method} | {g} | {v["distinct_first_draw_distributions"]} | '
                         f'{v["distinct_canonical_banks"]} | {v["effective_lags"]:.2f} | {tv} | {change} | '
                         f'{v["novel_multi_tap_slots_vs_joint"]} |')
    r = d["retention"]
    labels = ", ".join(f'{v:.5f}' for v in r["raw_by_generation"].values())
    lines += ["","## Familiar-data retention","",
              f'The common donor continuation cost {labels} bits per byte in order from generation 1 to 4. '
              f'The change was {band(r["forgetting"])}. Positive values mean deterioration. These '
              'probes use the same first 200 bytes from each home, in isolates. They measure repeated '
              'exposure with the original donor network. They cannot establish long-term retention '
              'of the new generators or generalization to unseen examples.',"",
              "| Stream | Generation 4 cost minus generation 1 |","| --- | ---: |"]
    for w,v in r["by_world"].items():
        lines.append(f"| {kinds[w]} | {band(v)} |")
    lines += ["","## Physical work","",
              "The original matched trajectories supplied joint, transfer and cold. The same solo "
              "execution supplied cyclic replay and the original replay blend. Each shared path counts once. "
              "Every arm was allocated 2,410,496 steps at the last endpoint. Historical compute increases "
              "across generations. The earlier checkpoints match fresh observations while solo replay spends "
              "its budget gradually. CPU times include judge work and are measured per stage. Four workers overlap.","",
              "| Stage | Neuron steps | CPU seconds | Sum of job seconds |","| --- | ---: | ---: | ---: |"]
    for name,v in d["work"].items():
        lines.append(f'| {name} | {v["steps"]:,} | {v["cpu_seconds"]:.2f} | {v["summed_wall"]:.2f} |')
    lines += ["","Screening, calibration, supplementary intervention, restoration, timing, report "
              "generation and checkpoint I/O are separate from this table. The executable checks the "
              "same number of paired neuron steps, blocks, visits and synthesis calls. Equal counts "
              "do not imply identical wall time.","",
              "[Decision details](study.json) · [All targets](targets.csv) · [Births and trace hashes](traces.csv) · "
              "[Retention](retention.csv) · [State hashes and priors](states.csv) · [Work receipts](work.csv) · "
              "[Counterfactuals](intervention.csv)",""]
    return "\n".join(lines)


if __name__=="__main__":
    data = collect()
    diagnostic = json.loads((DEST/"intervention.json").read_text())
    (DEST/"study.json").write_text(json.dumps(data,allow_nan=False,separators=(",",":"))+"\n")
    (DEST/"RESULTS.md").write_text(render(data,diagnostic))
    print("Development qualification",data["qualified"],data["audit"],data["work"]["total"])
