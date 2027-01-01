"""Recompute the decision and physical work from the public per-visit records."""
import argparse
import csv
import json
from math import fsum
from statistics import fmean

from compare import digest
from coupled.controls import PROOF
from coupled.run import DEST, TABLES, HOMES, STAGES, protocol, refs, timings
from coupled.stats import analyze, GENERATIONS, METHODS, SEEDS, WORLDS, PROGRAM_BITS
from coupled.speed import provenance
from hiring.controls import check
from hiring.stats import _interval
from interaction.verify import verify as interaction
from writegate.verify import verify as writegate


def read(name):
    return json.loads((DEST/name).read_text())


def records():
    out = {}
    for name in TABLES:
        with (DEST/(name+".csv")).open() as f:
            out[name] = list(csv.DictReader(f))
    return out


def check_trajectories(tables):
    checked = {}
    scores = {}
    for s in SEEDS:
        t, v = refs(s)
        checked.update({(s,*k):h for k,h in t.items()})
        scores.update({(s,*k):a for k,a in v.items()})
    work = {}
    for name,stage in (("homes","home"),("retention","retention"),("traces",None)):
        for row in tables[name]:
            s,g,w = (int(row[k]) for k in ("seed","generation","world"))
            arm = stage or row["arm"]
            steps = 256*(256 if arm=="home" else 200+(2304*g if arm.startswith("solo") else 0))
            check(checked.pop((s,g,w,arm))==row["trace_sha256"] and
                  len(bytes.fromhex(row["all_sha256"]))==32 and int(row["steps"])==steps
                  and int(row["program_bits"])==PROGRAM_BITS, "Trace or tariff mismatch")
            work[s,g,arm] = work.get((s,g,arm),0) + steps
    check(not checked, "Missing baseline")
    for r in tables["targets"]:
        key = tuple(int(r[k]) for k in ("seed","generation","world"))+(r["arm"],)
        if key in scores:
            check(scores.pop(key)==tuple(float(r[k]) for k in ("prefix25","prefix100","raw_bits","steps")),
                  "Baseline charge or rate mismatch")
    check(not scores, "Missing controls")
    by_stage = {k:0 for k in ("home","retention",*STAGES)}
    for r in tables["work"]:
        key = int(r["seed"]),int(r["generation"]),r["stage"]
        count = work.pop(key)
        check(count==int(r["steps"]) and float(r["cpu_seconds"])>0 and float(r["wall_seconds"])>0,
              "Inconsistent work")
        by_stage[key[-1]] += count
    check(not work, "Missing work")
    states = {(int(r["seed"]),int(r["generation"])):r for r in tables["states"]}
    check(len(states)==len(tables["states"])==64 and
          len({r["state_sha256"] for r in states.values()})==64 and
          len({r["weights_sha256"] for r in states.values()})==64, "Repeated donor state")
    for s in SEEDS:
        for g in GENERATIONS:
            r = states[s,g]
            for m in METHODS:
                check(r[m+"_sha256"]==r[m+"_reset_sha256"]==r[m+"_frozen_sha256"] and
                      len({r[m+k+"_sha256"] for k in ("","_self","_delay")})==3,
                      "Unmatched donor histories or inactive control")
    restore = read("restore.json")
    check(restore["state_sha256"]==states[16,4]["state_sha256"] and restore["identical_state"]
          and restore["matched_donor_states"]==4 and restore["next_predictions"]==512,
          "Remote reconstruction mismatch")
    return by_stage


def retention(rows):
    def col(m):
        costs = {(int(r["seed"]),int(r["generation"]),int(r["world"])):float(r[m])/200
                 for r in rows}
        means = {g:[fmean(costs[s,g,w] for w in HOMES) for s in SEEDS] for g in GENERATIONS}
        return dict(costs=[fmean(means[g]) for g in GENERATIONS],
                    savings=_interval([x-y for x,y in zip(means[1],means[4])]),
                    final_minus_best_prior=fmean(costs[s,4,w]-min(costs[s,g,w] for g in (1,2,3))
                                                for s in SEEDS for w in HOMES),
                    worlds_worse=sum(fmean(costs[s,4,w]-costs[s,1,w] for s in SEEDS)>0 for w in HOMES))
    return {m:col(m) for m in ("joint",*METHODS)}


def summarize(runs):
    t = records()
    a, b = interaction(), writegate()
    proof = read("controls.json")
    check(proof==json.loads(PROOF.read_text()) and proof["noop_rejections"]==100 and
          proof["suffix_checks"]==100 and proof["replay_paths"]==8 and proof["restored"] and
          proof["gradients"], "Missing controls")
    by_stage = check_trajectories(t)
    restore = read("restore.json")
    speed = read("speed.json")
    check(all(speed[k]==v for k,v in provenance().items()), "Speed build mismatch")
    trials = [r for arm in ("pool","joint") for r in speed[arm]["trials"]]
    check(len(trials)==6 and all(r["steps"]==65536*256 for r in trials), "Speed work mismatch")
    check(len(runs)==1 and runs[0]["complete"], "Review interrupted work separately")
    steps = dict(opportunity=a["total_steps"], writes=b["steps"], calibration=proof["steps"],
                 main=sum(by_stage.values()), wake=restore["steps"], speed=sum(r["steps"] for r in trials))
    cpu = dict(opportunity=a["cpu_s"], writes=b["cpu_s"], calibration=proof["cpu_s"],
               main=runs[0]["cpu_seconds"], wake=restore["cpu_seconds"], speed=fsum(r["cpu_s"] for r in trials))
    results = analyze(t["targets"])
    # Full per-world intervals can be regenerated from CSV without storing a second panel.
    for gen in results["generations"].values():
        gen["world_savings"] = {w:{m:{k:v["mean"] for k,v in c.items()} for m,c in p.items()}
                                for w,p in gen.pop("by_world").items()}
    for m in METHODS:
        results["methods"][m].pop("savings_minus")
    files = [n+".csv" for n in TABLES]+["speed.json","restore.json","controls.json"]
    return dict(results=results, retention=retention(t["retention"]),
                files=protocol(), evidence={p:digest(DEST/p) for p in files}, runs=runs,
                steps=steps, cpu_s=cpu, total_steps=sum(steps.values()), total_cpu_s=fsum(cpu.values()),
                stages=by_stage, physical_pair_ticks=steps["main"]//32,
                readout_predictions=15*(steps["main"]//32),
                scored_packets=(by_stage["home"]+by_stage["retention"]+4*by_stage["pool"])//32)


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--record",action="store_true")
    if parser.parse_args().record:
        d = summarize(timings())
        # Only fresh packets appear on the wire. Internal replay ticks contribute compute.
        (DEST/"evidence.json").write_text(json.dumps(d,allow_nan=False,separators=(",",":"))+"\n")
    else:
        d = read("evidence.json")
        check(summarize(d["runs"])==d, "Evidence mismatch")
    print("Qualified",d["results"]["qualified"])
    print("Steps",d["steps"],d["total_steps"])
    print("CPU seconds",d["cpu_s"],d["total_cpu_s"])
    print("Matched base packets",d["scored_packets"])
