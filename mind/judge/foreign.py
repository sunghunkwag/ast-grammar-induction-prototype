"""Home-only counterfactuals. Discard every alternate birth after scoring it."""
import csv
import json
from hashlib import sha256
from math import fsum, isfinite
from pathlib import Path
import time

from compare import BINARY, calibrations, cpu, digest, lock
from .oracle import DONORS, LENGTH, SEEDS, WIDTH, _donors
from .referee import Session
from summarize import interval

STEP_COUNT = WIDTH * 2 * 8 * LENGTH
PROGRAM = 128 * WIDTH
CHILD_BITS = 128 * 4 * 32 + 128  # one C memory table and its Program only
RESULTS = Path("results")


def analyze(rows):
    losses = {}
    for r in rows:
        key = (r["seed"], r["world"], r["donor"])
        cost = r["raw_bits"] + PROGRAM + STEP_COUNT / 65536
        if (key in losses or not isfinite(cost) or r["raw_bits"] < 0 or
                r["charged_bits"] != cost or r["steps"] != STEP_COUNT or
                r["program_bits"] != PROGRAM or r["bytes"] != LENGTH):
            raise ValueError("Duplicate, invalid or mispriced trajectory")
        losses[key] = cost
    if set(losses) != {(s,w,d) for s in SEEDS for w in DONORS for d in range(-1,w)}:
        raise ValueError("Incomplete set of possible prior donors")
    tariff = PROGRAM + STEP_COUNT / 65536
    runs = []
    for s in SEEDS:
        baseline = [losses[s,w,w-1] for w in DONORS]
        best = [min(losses[s,w,d] for d in range(-1,w)) for w in DONORS]
        upper = max(fsum(cost-tariff for w,cost in enumerate(baseline) if w != home)
                    for home in DONORS)
        runs.append(dict(seed=s, ordinary=fsum(baseline), oracle=fsum(best),
                         max_foreign_bits=upper, can_afford=upper >= CHILD_BITS))
    base = fsum(r["ordinary"] for r in runs)
    oracle = fsum(r["oracle"] for r in runs)
    pct = 100 * (base - oracle) / base
    raw = base - len(DONORS) * len(SEEDS) * tariff
    return dict(ordinary_charged_bits=base, oracle_charged_bits=oracle,
                savings_bits=base-oracle, charged_ceiling_pct=pct,
                raw_ceiling_pct=100*(base-oracle)/raw,
                paired_seed_pct=interval([100*(r["ordinary"]-r["oracle"])/r["ordinary"]
                                          for r in runs]),
                dense_child_bits=CHILD_BITS,
                max_possible_foreign_bits=max(r["max_foreign_bits"] for r in runs),
                omit_bundle_selection=pct < 2,
                omit_upfront_dense_birth=not any(r["can_afford"] for r in runs),
                trajectories=len(rows), all_diagnostic_steps=STEP_COUNT*len(rows),
                steps_per_selected_arm=STEP_COUNT*len(DONORS)*len(SEEDS), seeds=runs)


def measure():
    with lock():
        files = calibrations()
        reference = json.loads((RESULTS/"oracle.json").read_text())
        if digest(BINARY) != json.loads((RESULTS/"controls.json").read_text())["binary_sha256"]:
            raise RuntimeError("Use the frozen learner")
        with (RESULTS/"paired.csv").open() as f:
            record = {(int(r["seed"]),int(r["world"]),r["mode"]):float(r["charged_bits"])
                      for r in csv.DictReader(f)
                      if int(r["generation"]) == 1 and int(r["world"]) in DONORS}
        streams = _donors()
        start, used = time.monotonic(), cpu()
        rows = []
        for s in SEEDS:
            states = [b""]
            for w in DONORS:
                # Each fork comes from the ordinary prefix ending at d. The only
                # continuing fork is d=w-1, chosen before seeing any predictions.
                for d in range(-1,w):
                    with Session(BINARY,s,WIDTH,states[d+1]) as branch:
                        if d == -1:
                            branch.configure(0)
                        stats = branch.score(streams[w],w)
                        if d == w-1:
                            states.append(branch.snapshot())
                    for mode,donor in (("independent",-1),("shared",w-1)):
                        if d == donor and stats["charged_bits"] != record[s,w,mode]:
                            raise RuntimeError(f"{mode} mismatch at seed {s}, world {w}")
                    rows.append(dict(seed=s,world=w,donor=d,**stats))
            if sha256(states[-1]).hexdigest() != reference["state_sha256"][str(s)]:
                raise RuntimeError(f"Final state mismatch for seed {s}")
            print("Verified seed", s, flush=True)
        result = analyze(rows)
        result.update(wall_seconds=time.monotonic()-start, cpu_seconds=cpu()-used,
                      verified_snapshots=len(SEEDS), verified_shared_rows=144,
                      verified_empty_rows=144, binary=files[str(BINARY)],
                      plan=digest(Path("FOREIGN.md")), script=digest(Path(__file__)),
                      donor_minus_one="empty birth")
        with Path("build/foreign.csv").open("w",newline="") as f:
            writer = csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator="\n")
            writer.writeheader()
            writer.writerows(rows)
        result["csv_sha256"] = digest(Path("build/foreign.csv"))
        Path("build/foreign.json").write_text(json.dumps(result,indent=2,allow_nan=False)+"\n")
        print(json.dumps({k:v for k,v in result.items() if k not in ("seeds","paired_seed_pct")}))


if __name__ == "__main__":
    measure()
