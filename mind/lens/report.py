"""Produce the development report from checked receipts, preserving every arm."""
import csv
from hashlib import sha256
import json
from math import fsum
from statistics import fmean
from pathlib import Path

from checkpoint import load
from compare import digest, MANIFEST
from hiring.controls import check
from hiring.stats import _interval
from lens.run import path, protocol, refs
from lens.screen import DEST, PRICE
from lens.stats import analyze, SEEDS, GENERATIONS, METHODS
from trust.report import band, price, totals


def standalone(raw, g, arm):
    if arm.startswith("solo_"):
        return price(raw,g,"solo_blend")
    if arm.endswith("_reset"):
        return price(raw,g,"fresh")
    if arm in ("transfer","cold","solo","half"):
        return price(raw,g,arm)
    return price(raw,g,"joint")


def write_csv(name, rows):
    with (DEST/name).open("w", newline="") as f:
        writer = csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def collect():
    spec = protocol()
    homes, targets, traces, work, states = [], [], [], [], []
    for seed in SEEDS:
        state,m = load(path(seed))
        check(m["seed"]==seed and m["files"]==spec and len(m["states"])==len(m["rules"])==4
              and sha256(state).hexdigest()==m["states"][-1], "Incomplete checkpoint")
        reference = refs(seed)
        for name in ("work","homes","traces","targets"):
            check(all(r["seed"]==seed for r in m[name]),"Seed mismatch")
        for row in m["homes"] + m["traces"]:
            g,w,stage = row["generation"],row["world"],row.get("stage","home")
            check(reference.pop((g,w,stage))==row["trust_sha256"],"Baseline changed")
            n = 256 if stage=="home" else 200 + (2304*g if stage=="solo" else 0)
            check(row["steps"]==256*n and row["program_bits"]==3456,"Incorrect allocation")
            if stage=="home":
                rates = row.pop("rates")
                homes.append({**row, **{k:v["raw_bits"] for k,v in rates.items()}})
            else:
                traces.append(row)
        check(not reference,"Missing trajectories")
        for g,rule in enumerate(m["rules"],1):
            states.append(dict(seed=seed,generation=g,state_sha256=m["states"][g-1],
                               **dict(zip(METHODS,rule,strict=True))))
        targets.extend(m["targets"])
        work.extend(m["work"])
    targets.sort(key=lambda r:(r["seed"],r["generation"],r["world"],r["arm"]))
    with Path("trust/results/targets.csv").open() as f:
        old = {(int(r["seed"]),int(r["generation"]),int(r["world"]),r["arm"]):r
               for r in csv.DictReader(f) if r["arm"] in ("joint","cold","transfer","solo","solo_blend")}
    check(len(old)==1920,"Reference count")
    for t in targets:
        if t["arm"] in ("joint","cold","transfer","solo","solo_blend"):
            r = old.pop((t["seed"],t["generation"],t["world"],t["arm"]))
            check(all(t[k]==float(r[k]) for k in ("prefix25","prefix100","raw_bits","charged_bits")),
                  "Mismatched reference cost")
    check(not old,"Missing reference")
    d = analyze(targets)
    d.update(files=spec, work=totals(work), home={}, trust_traces=len(homes)+len(traces))
    for item in d["work"].values():
        item["trust_updates"] = item.pop("gate_updates_including_shadow")
        item["selector_updates_including_shadow"] = 9*item["paired_ticks"]
    for g in GENERATIONS:
        visits = [r for r in homes if r["generation"]==g]
        base = fsum(r["joint"]+PRICE for r in visits)
        d["home"][str(g)] = {}
        for method in METHODS:
            pct = 100*fsum(r["joint"]-r[method] for r in visits)/base
            seed_pct = _interval(100*fsum(r["joint"]-r[method] for r in visits if r["seed"]==s)/
                                 fsum(r["joint"]+PRICE for r in visits if r["seed"]==s) for s in SEEDS)
            d["home"][str(g)][method] = dict(pct=pct, seed_pct=seed_pct)
        for arm,a in d["generations"][str(g)]["arms"].items():
            a["standalone_bpb"] = standalone(a["raw_bpb"]["200"],g,arm)
    dataset = {"targets.csv":targets,"donors.csv":homes,"traces.csv":traces,
               "states.csv":states,"work.csv":work}
    for name,rows in dataset.items():
        write_csv(name,rows)
    d["evidence"] = {name:digest(DEST/name) for name in dataset}
    return d


def render(d):
    with MANIFEST.open() as f:
        kinds = {r["id"].lstrip("0"):r["kind"] for r in csv.DictReader(f,delimiter="\t")}
    lines = ["# Choosing hidden representations before decoding","",
             "**Development decision — "+(", ".join(d["qualified"]) or "all three variants failed")+".**",
             "","The [registered test](../PLAN.md) requires the same 12 of 16 seeds to show "
             "three positive, nonshrinking gains. Costs average six development streams and the "
             "25, 100 and 200 byte prefixes equally. Positive savings favor the new method. Brackets "
             "show paired 95% Student intervals over seeds. The decision also requires positive "
             "lower bounds at 98⅓% for the transitions and all required controls. The streams "
             "are fixed and previously exposed. Both sealed panels remain untouched.","",
             "| Method | Qualifying seeds | 1 → 2 | 2 → 3 | 3 → 4 | 1 → 4 |",
             "| --- | ---: | ---: | ---: | ---: | ---: |"]
    for method in (*METHODS,"joint","transfer","solo_blend"):
        v = d["learning"][method]
        gains = " | ".join(band(r) for r in v["savings"].values())
        lines.append(f'| {method} | {v["qualifying_count"]}/16 | {gains} |')
    lines += ["","## Raw learning curves and estimation costs","",
              "Rates are bits per fresh byte. Lower is better. The last two columns charge program and "
              "computation. The standalone estimate uses the previous study’s tariff with the donor "
              "programs split over six recipients. Private dynamic memory is bounded and excluded from "
              "that tariff. The memory rule allocates 8 KiB of extra cell traces per world.","",
              "| Generation | Method | 25 bytes | 100 bytes | 200 bytes | Learning cost | Matched at 200 | Standalone at 200 |",
              "| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |"]
    for g,row in d["generations"].items():
        for arm,v in row["arms"].items():
            rates = " | ".join(f"{x:.5f}" for x in v["raw_bpb"].values())
            lines.append(f'| {g} | {arm} | {rates} | {v["learning_cost"]:.5f} | '
                         f'{v["charged_bpb"]:.5f} | {v["standalone_bpb"]:.5f} |')
    final = d["generations"]["4"]
    lines += ["","## Generation 4 savings against required controls at 200 bytes","",
              "| Selector | Control | Control minus selector | Adjusted lower bound | Wins |",
              "| --- | --- | ---: | ---: | ---: |"]
    for method in METHODS:
        for arm in d["methods"][method]["required"]+[method+"_frozen"]:
            r = final["minus"][method][arm]
            lines.append(f'| {method} | {arm} | {band(r)} | {r["lower_adj"]:+.5f} | {r["wins"]}/16 |')
    lines += ["","## Generation 4 by development stream","",
              "These are descriptive savings against the prior causal trust rule at 200 bytes.","",
              "| Stream | Geometry | Credit | Memory |","| --- | ---: | ---: | ---: |"]
    for w,v in final["by_world"].items():
        lines.append("| "+kinds[w]+" | "+" | ".join(band(v[m]["joint"]) for m in METHODS)+" |")
    lines += ["","## Home comparison","",
              "The [screen](screen.json) used perfect hindsight. Only generation 1 shares the same home prefixes. "
              "Positive percentages indicate savings against joint trust at the common program and step charge.","",
              "| Generation | Geometry | Credit | Memory |","| --- | ---: | ---: | ---: |"]
    for g,v in d["home"].items():
        lines.append("| "+g+" | "+" | ".join(f'{v[m]["pct"]:+.5f}%' for m in METHODS)+" |")
    lines += ["","## Measured shared work","",
              "| Stage | Neuron steps | Paired ticks | CPU seconds | Sum of job seconds |",
              "| --- | ---: | ---: | ---: | ---: |"]
    for key,v in d["work"].items():
        lines.append(f'| {key} | {v["steps"]:,} | {v["paired_ticks"]:,} | '
                     f'{v["cpu_seconds"]:.2f} | {v["summed_wall_seconds"]:.2f} |')
    lines += ["","Every tick evaluates all selectors, controls, speculative neurons and updates. "
              "Training, replay and judging are counted once. Four workers overlap. Screening, "
              "calibration, checkpoint I/O, restoration and speed measurements are separate. "
              "Prior work grows with generation. The 200-byte endpoints match the allocated steps. "
              "The earlier prefixes match fresh bytes and have less cumulative replay work.","",
              "[Decisions and intervals](summary.json) · [Targets](targets.csv) · "
              "[Traces](traces.csv) · [Donors](donors.csv) · [States](states.csv) · [Work](work.csv)",""]
    return "\n".join(lines)


if __name__=="__main__":
    data = collect()
    (DEST/"summary.json").write_text(json.dumps(data,allow_nan=False,separators=(",",":"))+"\n")
    (DEST/"RESULTS.md").write_text(render(data))
    print("Qualified", data["qualified"])
