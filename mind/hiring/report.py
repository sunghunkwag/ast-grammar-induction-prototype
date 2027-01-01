"""Validate the completed experiment and regenerate readable and machine-readable evidence."""
import csv
from hashlib import sha256
import json
import math
from pathlib import Path
from statistics import fmean
import struct

from checkpoint import load
from compare import MANIFEST, digest
from hiring.controls import check
from hiring.run import path, protocol, paired
from hiring.stats import ARMS, GENERATIONS, SEEDS, WORLDS, analyze, _interval

DEST = Path("hiring/results")


def table(name, rows):
    with (DEST/name).open("w",newline="") as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def ledger(work):
    jobs = {(t["seed"],t["generation"],t["stage"]):t for t in work}
    stages = ("donors",*ARMS)
    expected = {(s,g,a) for s in SEEDS for g in GENERATIONS for a in stages}
    check(len(work)==len(expected) and set(jobs)==expected,"Incomplete measured work")
    for (s,g,a),r in jobs.items():
        size = 2304 if a=="donors" else 6*(200+(2304*g if a=="solo" else 0))
        check(r["steps"]==size*128 and all(math.isfinite(r[k]) and r[k]>0
              for k in ("cpu_seconds","wall_seconds")),"Bad work receipt")
    totals = {}
    for a in (*stages,"total"):
        group = [r for r in work if a=="total" or a==r["stage"]]
        steps = sum(r["steps"] for r in group)
        totals[a] = dict(steps=steps,router_ticks=steps//16,resident_updates=steps//2,
                         challenger_updates=steps//2,cpu_seconds=math.fsum(r["cpu_seconds"] for r in group),
                         summed_job_wall_seconds=math.fsum(r["wall_seconds"] for r in group))
    return totals


def home_summary(homes):
    ix = {(r["seed"],r["generation"],r["world"]):r for r in homes}
    check(len(ix)==len(homes)==576,"Bad donor table")
    result = {}
    for g in GENERATIONS:
        def mean(s,key):
            return fmean(ix[s,g,w][key]/256 for w in range(9))
        old = [mean(s,"original_bits") for s in SEEDS]
        full = [mean(s,"raw_bits") for s in SEEDS]
        result[str(g)] = dict(full=fmean(full),legacy=fmean(old),
                              savings=_interval([a-b for a,b in zip(old,full)]),
                              equal_v1_tariff_pct=100*(fmean(old)-fmean(full))/
                              (fmean(old)+(1024+32768/65536)/256))
    return result


def collect():
    files = protocol()
    homes, targets, work, states = [], [], [], []
    for seed in SEEDS:
        state,m = load(path(seed))
        check(m["seed"]==seed and m["files"]==files and
              len(m["rules"])==len(m["states"])==4 and
              m["states"][-1]==sha256(state).hexdigest(),"Final state or protocol mismatch")
        reference = paired(seed)
        for g,rule in enumerate(m["rules"],1):
            vals = struct.unpack("<16f",bytes.fromhex(rule))
            check(all(abs(v)<=2 for v in vals),"Unbounded matrix")
            states.append(dict(seed=seed,generation=g,state_sha256=m["states"][g-1],
                               matrix_le_hex=rule,norm=math.sqrt(sum(v*v for v in vals))))
        for r in m["homes"]+m["rows"]:
            g,w,a=r["generation"],r["world"],r.get("arm","donors")
            check(r["seed"]==seed,"Cross-seed data")
            if g<=2 and a!="solo":
                mode = "independent" if a in ("cold","rule_only") else "shared"
                check(reference[g,w,mode]==r["original_bits"],"Historical reference drift")
        targets.extend(m["rows"])
        homes.extend(m["homes"])
        work.extend(m["work"])
    targets.sort(key=lambda r:(r["seed"],r["generation"],r["world"],r["arm"]))
    result = analyze(targets)
    # The cold birth's behavior must be invariant to the duration of the
    # discarded training. This check uses every probability, including legacy.
    ix = {(r["seed"],r["generation"],r["world"],r["arm"]):r for r in targets}
    for s in SEEDS:
        for w in WORLDS:
            check(len({ix[s,g,w,"cold"]["trace_sha256"] for g in GENERATIONS})==1,
                  "Cold learner depends on donor history")
    result.update(home=home_summary(homes),work=ledger(work),files=files)
    for g in GENERATIONS:
        arms = result["generations"][str(g)]["arms"]
        for arm,record in arms.items():
            record["steps_per_birth"] = (200+2304*g)*128
            # Under the original accounting rule each scored donor visit pays
            # for its program again. Put the full 512-bit matrix on each visit.
            price = 1024 if arm=="legacy" else 1536
            record["charged_amortized"] = (record["charged_bpb"]-(1536-price)/200+
                (0 if arm=="solo" else 9*g*price/(6*200)))
    for name,rows in (("targets.csv",targets),("donors.csv",homes),
                      ("work.csv",work),("states.csv",states)):
        table(name,rows)
        result.setdefault("evidence",{})[name]=digest(DEST/name)
    return result


def band(test):
    return f'{test["mean"]:+.5f} [{test["lower"]:+.5f}, {test["upper"]:+.5f}]'


def render(d):
    with MANIFEST.open() as f:
        names={int(r["id"]):r["kind"] for r in csv.DictReader(f,delimiter="\t")}
    status = "passed" if d["wall_pass"] else "failed"
    full = d["learning"]["full"]
    lines = ["# Can better hiring break the transfer wall?", "",
        f'**The development test {status}.** {full["qualifying_count"]} of 16 seeds improved '
        "on all three transitions with gains that never shrank. Twelve were required. "
        "No sealed kind was opened. All six targets are public development data. "
        "These results cannot establish a qualitative leap.", "",
        "The primary measure averages raw bits per byte at 25, 100 and 200 bytes within each kind, "
        "then weights the six kinds equally. Lower is better. Positive savings favor the later generation. "
        "Intervals are two-sided paired 95% Student intervals across the same 16 seeds. "
        "They describe these files and do not include uncertainty over new kinds.", "",
        "## Learning over four generations", "",
        "| Transition | Hiring savings | Positive seeds | Original savings | Extra progress from hiring |",
        "| --- | ---: | ---: | ---: | ---: |"]
    for label,v in full["savings"].items():
        old = d["learning"]["legacy"]["savings"][label]
        lines.append(f'| {label} | {band(v)} | {v["wins"]}/16 | {band(old)} | {band(d["full_minus_legacy"][label])} |')
    lines += ["", "## Fresh targets at 200 bytes", "",
        "All conditions pay the same step budget and target program allocation in the matched columns. "
        "Savings equal control minus full. The last column removes the dormant 512 bits for legacy and "
        "splits all prior donor program charges across six recipients. The solo learner has no donor charges.", "",
        "| Generation | Arm | Fresh raw | Matched cost | Savings vs control | Amortized cost |",
        "| ---: | --- | ---: | ---: | ---: | ---: |"]
    for g,row in d["generations"].items():
        for a,v in row["arms"].items():
            saving = band(row["minus_full"][a]) if a!="full" else "—"
            lines.append(f'| {g} | {a} | {v["raw_bpb"]["200"]:.5f} | {v["charged_bpb"]:.5f} | {saving} | {v["charged_amortized"]:.5f} |')
    lines += ["","## Adaptation and differences across worlds","",
              "| Generation | 25 bytes | 100 bytes | 200 bytes | Learning cost | Neuron steps per birth |",
              "| --- | ---: | ---: | ---: | ---: | ---: |"]
    for g,row in d["generations"].items():
        v = row["arms"]["full"]
        x = v["raw_bpb"]
        lines.append(f'| {g} | {x["25"]:.5f} | {x["100"]:.5f} | {x["200"]:.5f} | {v["learning_cost"]:.5f} | {v["steps_per_birth"]:,} |')
    lines += ["","Final-generation savings at 200 bytes are descriptive by kind. "
              "Earlier prefixes match fresh samples. Solo spends its additional compute gradually.", "",
              "| Kind | Legacy minus full | Solo minus full |","| --- | ---: | ---: |"]
    for w,row in d["generations"]["4"]["by_world"].items():
        lines.append(f'| {names[int(w)]} | {band(row["legacy"])} | {band(row["solo"])} |')
    lines += ["","## Home check against the earlier 24.17% ceiling", "",
        "The original selector knew each correct next bit and always picked its best voter. "
        "The causal matrix only sees learned voices before prediction. The percentage here uses "
        "the original common tariff to isolate prediction gains. Only the first generation uses "
        "the original oracle observations. The full matrix incurs additional cost in deployment.", "",
        "| Generation | Legacy raw | Full raw | Savings | Reduction under common version 1 tariff |",
        "| --- | ---: | ---: | ---: | ---: |"]
    for g,r in d["home"].items():
        lines.append(f'| {g} | {r["legacy"]:.5f} | {r["full"]:.5f} | {band(r["savings"])} | {r["equal_v1_tariff_pct"]:+.4f}% |')
    lines += ["","## Work actually executed","","| Stage | Steps | Router ticks | CPU seconds | Sum of job seconds |",
              "| --- | ---: | ---: | ---: | ---: |"]
    for a,r in d["work"].items():
        lines.append(f'| {a} | {r["steps"]:,} | {r["router_ticks"]:,} | {r["cpu_seconds"]:.2f} | {r["summed_job_wall_seconds"]:.2f} |')
    lines += ["","The training path was shared across births, so the physical ledger counts donor work once. "
        "Solo repeated the full budget separately on every target. Matched work covers resident and challenger "
        "learning, search and one routing pass per tick, including shadow updates in controls. CPU time includes "
        "the external scorer and subprocess startup. Jobs overlap across four workers. Checkpoint writes, proof runs, "
        "speed measurements and offline reporting are excluded from this table. Equal steps do not imply equal CPU time.",
        "", "See the [plan](../PLAN.md), [checks before training](controls.json), [all decisions and paired intervals](summary.json), "
        "[target losses](targets.csv), [donor losses](donors.csv), [work](work.csv) and [matrix values and state hashes](states.csv).",""]
    return "\n".join(lines)


if __name__=="__main__":
    DEST.mkdir(exist_ok=True)
    result = collect()
    (DEST/"summary.json").write_text(json.dumps(result,indent=2,allow_nan=False)+"\n")
    (DEST/"RESULTS.md").write_text(render(result))
    print(result["checks"],result["wall_pass"])
