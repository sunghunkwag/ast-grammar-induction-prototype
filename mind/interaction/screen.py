"""Bound conditional improvements and measure forward transfer on home continuations."""
import csv
from hashlib import sha256
import json
from math import fsum
import multiprocessing
from pathlib import Path
import platform
import signal
import time

import numpy as np
import scipy

from checkpoint import load
from compare import lock, cpu, digest
from fusion.run import path, protocol
from hiring.controls import check
from hiring.run import interrupt, worker_start
from hiring.stats import SEEDS, _interval
from interaction.fit import features, fit, loss_grad
from judge.interaction import extract
from judge.oracle import _donors

DEST = Path("interaction/results")
BILL = 5504 + 51200 / 65536
KINDS = ("additive", "pair", "delayed")
FILES = ("interaction/SCREEN.md", "interaction/fit.py", "interaction/screen.py",
         "judge/interaction.py", "interaction/observer.c", "build/interaction_observer",
         "fusion/results/states.csv", "worlds/manifest.tsv", "interaction/Makefile")


def fragments():
    prefixes = _donors()
    with Path("worlds/manifest.tsv").open() as f:
        hashes = {int(r["id"]):r["sha256"] for r in csv.DictReader(f, delimiter="\t")
                  if r["split"] == "donor" and int(r["id"]) < 9}
    for w in range(9):
        data = Path(f"worlds/data/{w:02d}.bin").read_bytes()
        check(len(data) >= 1624 and sha256(data).hexdigest() == hashes[w] and
              data.startswith(prefixes[w]), "Home source mismatch")
        yield w, data[1224:1424], data[1424:1624]


def restore(seed):
    with Path("fusion/results/states.csv").open() as f:
        record, = (r for r in csv.DictReader(f) if int(r["seed"]) == seed and r["generation"] == "4")
    state, meta = load(path(seed))
    check(meta["files"] == protocol() and meta["seed"] == seed and len(meta["states"]) == 4 and
          sha256(state).hexdigest() == meta["states"][-1] == record["state_sha256"],
          "Unrecognized donor checkpoint")
    return state


def observe(seed, state, data, row, tag):
    raw, trace, p, x, steps, q = extract(seed, state, data)
    row[tag+"_raw"] = raw
    row[tag+"_trace"] = trace
    row[tag+"_steps"] = steps
    y = np.unpackbits(np.frombuffer(data, dtype=np.uint8)).astype(float)
    q = q.astype(float)
    offset = np.log(q/(65536.-q))
    designs = {k:features(p, x, k) for k in KINDS}
    check(abs(loss_grad(np.zeros(49), designs["additive"], offset, y, 0.)[0]-raw)<1e-8,
          "Zero offset failed to reproduce base")
    return designs, offset, y


def solve(inputs, row, tag, penalty, limit):
    designs, offset, y = inputs
    weights = {}
    for k in KINDS:
        initial = None if k=="additive" else np.pad(weights["additive"], (0, 240))
        result = fit(designs[k], offset, y, penalty, initial, maxiter=limit)
        weights[k] = result.pop("w")
        for name, value in result.items():
            row[f"{tag}_{k}_{name}"] = value
    return weights


def measure(args):
    seed, limit = args
    state = restore(seed)
    rows = []
    for w, support, query in fragments():
        row = dict(seed=seed, world=w)
        earlier = observe(seed, state, support, row, "support")
        frozen = [solve(earlier, row, tag, penalty, 500)
                  for tag, penalty in (("free", 0.), ("ridge", 1.))]
        current = observe(seed, state, query, row, "query")
        for tag, weights in zip(("free", "ridge"), frozen):
            for k in KINDS:
                row[f"{tag}_{k}_forward"] = loss_grad(weights[k], current[0][k], *current[1:], 0.)[0]
        solve(current, row, "oracle", 0., limit)
        rows.append(row)
    print("Measured seed", seed, flush=True)
    return rows


def stats(rows):
    def total(key):
        return fsum(float(r[key]) for r in rows)
    raw = total("query_raw")
    paid = raw + BILL*len(rows)
    a = total("oracle_additive_value")
    p = total("oracle_pair_value")
    lower = fsum(max(0., float(r["oracle_additive_lower"])-float(r["oracle_pair_value"])) for r in rows)
    upper = a-total("oracle_pair_lower")
    out = dict(raw_bits=raw, paid_bits=paid, additive=a, conditional=p,
               delayed=total("oracle_delayed_value"), lower_pct=100*lower/paid,
               upper_pct=100*upper/paid, incremental_pct=100*(a-p)/paid,
               raw_incremental_pct=100*(a-p)/raw, vs_pool_pct=100*(raw-p)/paid,
               raw_vs_pool_pct=100*(raw-p)/raw,
               vs_delayed_pct=100*(total("oracle_delayed_value")-p)/paid)
    for tag in ("free", "ridge"):
        additive, pair, delayed = (total(f"{tag}_{k}_forward") for k in KINDS)
        out.update({tag+"_incremental_pct":100*(additive-pair)/paid,
                    tag+"_vs_pool_pct":100*(raw-pair)/paid,
                    tag+"_vs_delayed_pct":100*(delayed-pair)/paid,
                    tag+"_pair_bits":pair, tag+"_additive_bits":additive,
                    tag+"_delayed_bits":delayed})
    return out


def summarize(rows):
    check(len(rows)==144 and {(int(r["seed"]), int(r["world"])) for r in rows} ==
          {(s,w) for s in SEEDS for w in range(9)}, "Unpaired visits")
    check(all(int(r[t+"_steps"])==102400 for t in ("support","query") for r in rows),
          "Invalid work")
    overall = stats(rows)
    by_seed = [stats([r for r in rows if int(r["seed"])==s]) for s in SEEDS]
    by_home = {str(w):stats([r for r in rows if int(r["world"])==w]) for w in range(9)}
    paired = {k:_interval([r[k] for r in by_seed]) for k in overall if k.endswith("_pct")}
    decision = ("implement" if overall["lower_pct"]>=2 else
                "omit" if overall["upper_pct"]<2 else "refine")
    counts = {k:sum(int(r[k]) for r in rows) for k in rows[0] if k.endswith("_calls")}
    capped = {k:sum(str(r[k])=="False" for r in rows) for k in rows[0] if k.endswith("_converged")}
    return dict(decision=decision, pooled=overall, homes=by_home, paired_seed_95=paired,
                evaluations=counts, unconverged=capped, extra_cross_bits=7680,
                steps=144*204800, forward_scores=144*6, trajectories=144*4)


def main():
    with lock():
        signal.signal(signal.SIGTERM, interrupt)
        start, used = time.monotonic(), cpu()
        files = {p:digest(Path(p)) for p in FILES}
        rounds = []
        for limit in (500, 2500, 10000):
            with multiprocessing.get_context("fork").Pool(4, initializer=worker_start) as pool:
                batches = pool.map(measure, [(s,limit) for s in SEEDS])
                pool.close()
                pool.join()
            rows = sum(batches, [])
            summary = summarize(rows)
            rounds.append({k:summary[k] for k in ("decision","pooled","steps","evaluations")})
            print(json.dumps(rounds[-1]), flush=True)
            if summary["decision"]!="refine":
                break
        check(files == {p:digest(Path(p)) for p in FILES}, "Changed screen")
        DEST.mkdir(exist_ok=True)
        with (DEST/"home.csv").open("w",newline="") as f:
            writer = csv.DictWriter(f, fieldnames=rows[0].keys(), lineterminator="\n")
            writer.writeheader()
            writer.writerows(rows)
        summary.update(files=files, rounds=rounds, home_sha256=digest(DEST/"home.csv"),
                       total_steps=sum(r["steps"] for r in rounds), python=platform.python_version(),
                       numpy=np.__version__, scipy=scipy.__version__, cpu_s=cpu()-used,
                       elapsed_s=time.monotonic()-start)
        (DEST/"summary.json").write_text(json.dumps(summary, indent=2, allow_nan=False)+"\n")
        check(summary["decision"]!="refine", "Needs tighter optimization bounds")


if __name__=="__main__":
    main()
