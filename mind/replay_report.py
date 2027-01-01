"""Compare the reallocated baseline to the published, frozen shared births."""
import csv
import json
import math
from pathlib import Path
from statistics import fmean

from compare import WIDTH, digest
from judge.reallocate import LENGTH, TARGETS, SEEDS
from summarize import interval, render

DEST = Path("results")
PROGRAM = 128*WIDTH


def read(path):
    with path.open() as f:
        return [{k:(v if k in ("mode","tape_sha256") else float(v)) for k,v in r.items() if v}
                for r in csv.DictReader(f)]


def compute(solo, paired):
    expected = [(s,g,w) for s in SEEDS for g in (1,2) for w in TARGETS]
    if [(r["seed"],r["generation"],r["world"]) for r in solo] != expected:
        raise ValueError("Missing or duplicate solo target")
    history = {(r["seed"],r["generation"],r["world"],r["mode"]):r for r in paired}
    if len(history) != 1440 or len(paired) != len(history):
        raise ValueError("Incomplete original comparison")
    charges = {}
    for r in solo:
        s,g,w = (int(r[key]) for key in ("seed","generation","world"))
        donors = [history[s,h,i,"shared"] for h in range(1,g+1) for i in range(9)]
        steps = sum(x["steps"] for x in donors) + history[s,g,w,"shared"]["steps"]
        if (r["steps"] != steps or r["steps"] != (LENGTH+2304*g)*16*WIDTH
                or r["program_bits"] != PROGRAM or r["fresh_bytes"] != LENGTH
                or r["replay_bytes"] != 2304*g or min(r["cpu_seconds"],r["wall_seconds"]) < 0
                or not 0 <= r["fresh_loss"] <= 128*LENGTH
                or not 0 <= r["replay_loss"] <= 128*2304*g
                or not math.isclose(r["fresh_loss"]+r["replay_loss"],r["total_loss"],rel_tol=1e-15)
                or r["charged_bits"] != r["fresh_loss"]+PROGRAM+steps/65536
                or sum(x["program_bits"] for x in donors) != 9*g*PROGRAM):
            raise ValueError("Replay budget or loss mismatch")
        for mode in ("shared","independent","lottery"):
            old = history[s,g,w,mode]
            if old["bytes"] != LENGTH or old["program_bits"] != PROGRAM or old["steps"] != LENGTH*16*WIDTH:
                raise ValueError("Incompatible target history")
            charges[s,g,w,mode] = (old["raw_bits"]+PROGRAM+steps/65536)/LENGTH
        charges[s,g,w,"replay"] = r["charged_bits"]/LENGTH
    result = {}
    for g in (1,2):
        rows = [r for r in solo if r["generation"]==g]
        common = (PROGRAM+rows[0]["steps"]/65536)/LENGTH
        charged = {m:fmean(charges[s,g,w,m] for s in SEEDS for w in TARGETS)
                   for m in ("shared","independent","lottery","replay")}
        def contrast(mode, worlds):
            return interval([fmean(charges[s,g,w,"replay"]-charges[s,g,w,mode]
                                   for w in worlds) for s in SEEDS])
        result[str(g)] = dict(charged=charged, raw={k:v-common for k,v in charged.items()},
            shared_with_all_donor_programs=charged["shared"]+9*g*PROGRAM/LENGTH,
            shared_with_amortized_programs=charged["shared"]+9*g*PROGRAM/(6*LENGTH),
            replay_minus_shared=contrast("shared",TARGETS),
            replay_minus_independent=contrast("independent",TARGETS),
            replay_minus_shared_by_world={str(w):contrast("shared",[w]) for w in TARGETS},
            steps_per_birth=rows[0]["steps"],
            diagnostic_work={key:math.fsum(r[key] for r in rows) for key in
                             ("fresh_bytes","replay_bytes","steps","cpu_seconds","wall_seconds")})
    return result


def report(result):
    with Path("worlds/manifest.tsv").open() as f:
        names = {int(r["id"]):r["kind"] for r in csv.DictReader(f,delimiter="\t")}
    lines = ["# A lone learner with the full training budget", "",
             "**Sharing remains unproven.** The independent learner in the [original study](RESULTS.md) "
             "remains a necessary control. Repeating past observations can make a learner worse. "
             "Only the [registered replay schedule](../REALLOCATION.md) was tested here. No exam data were used.", "",
             "Lower is better. Entries show raw then charged bits per fresh byte. All arms pay for the same "
             "number of steps per target and one target program. Donor program costs are shown separately.", "",
             "| Generation | Shared | Independent | Lottery | Solo replay | Steps per birth |",
             "| --- | ---: | ---: | ---: | ---: | ---: |"]
    for g,row in result.items():
        costs = " | ".join(f'{row["raw"][m]:.4f} / {row["charged"][m]:.4f}'
                           for m in ("shared","independent","lottery","replay"))
        lines.append(f'| {g} | {costs} | {int(row["steps_per_birth"]):,} |')
    lines += ["","## Paired differences","",
              "Positive savings favor the comparator over replay. Intervals are paired 95% Student intervals "
              "across the 16 seed means conditional on these six public target streams.", "",
              "| Replay minus comparator | Generation 1 | Generation 2 |","| --- | ---: | ---: |"]
    for key in ("shared","independent"):
        values = [x[f"replay_minus_{key}"] for x in result.values()]
        lines.append("| "+key+" | "+" | ".join(f'{render(v)} ({v["wins"]}/16 positive)' for v in values)+" |")
    for w in TARGETS:
        values = [x["replay_minus_shared_by_world"][str(w)] for x in result.values()]
        lines.append("| shared, "+names[w]+" | "+" | ".join(map(render,values))+" |")
    lines += ["", "## Program costs and work", "",
              "Each solo session gets one 1,024-bit target program charge. The historical comparison "
              "also paid for nine donor program bundles per generation. Attributing those charges "
              "to a single newcomer or distributing them over six changes the cost substantially. "
              "The same historical surcharge would apply to independent and lottery donor visits.", ""]
    for g,r in result.items():
        d = r["diagnostic_work"]
        lines.append(f'- Generation {g} cost {r["shared_with_all_donor_programs"]:.4f} shared bits per byte '
                     f'if one newcomer pays all donor program charges, or {r["shared_with_amortized_programs"]:.4f} '
                     f'if six split them. Solo work used {int(d["steps"]):,} steps, {int(d["fresh_bytes"]):,} fresh '
                     f'bytes and {int(d["replay_bytes"]):,} replay bytes in {d["cpu_seconds"]:.2f} CPU seconds '
                     f'and {d["wall_seconds"]:.2f} elapsed seconds.')
    lines += ["","The same donor history served six frozen births in the original run. Each solo birth "
              "received all those steps. The replay losses are logged separately and do not count as "
              "fresh outcomes. The learner received no scoring mask. See the [traces](reallocation.csv) "
              "and [recomputed results](reallocation.json).",""]
    return "\n".join(lines)


if __name__ == "__main__":
    replay = Path("build/reallocation.csv")
    reference = DEST/"paired.csv"
    result = compute(read(replay),read(reference))
    files = {str(p):digest(p) for p in (Path("REALLOCATION.md"),Path("judge/reallocate.py"),
             Path("replay_report.py"),Path("build/learner"),replay,reference)}
    (DEST/"reallocation.csv").write_bytes(replay.read_bytes())
    (DEST/"reallocation.json").write_text(json.dumps(dict(results=result,files=files),
                                                    indent=2,allow_nan=False)+"\n")
    (DEST/"REALLOCATION.md").write_text(report(result))
    print(report(result))
