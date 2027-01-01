"""Judge-only intervention on complete home trajectories with a forward check."""
import csv
from hashlib import sha256
import json
from math import fsum, isfinite
import multiprocessing
from pathlib import Path
import signal
import time

from compare import cpu, digest, lock
from hiring.controls import check
from hiring.run import interrupt, worker_start
from hiring.stats import SEEDS, _interval
from interaction.screen import restore, BILL
from judge.oracle import _donors
from judge.writegate import evaluate

ROOT = Path("writegate/results")
FILES = ("writegate/SCREEN.md","writegate/Makefile","writegate/memory.c","writegate/observer.c",
         "writegate/screen.py","judge/writegate.py","build/writegate","core/mind.c","fusion/worker.c",
         "fusion/results/states.csv","interaction/screen.py","worlds/manifest.tsv")
GROUPS = (tuple(range(5)), tuple(range(15)), tuple(range(5))+tuple(range(15,25)))


def run(seed):
    state, prefixes = restore(seed), _donors()
    with Path("worlds/manifest.tsv").open() as f:
        hashes = {int(r["id"]):r["sha256"] for r in csv.DictReader(f, delimiter="\t")
                  if r["split"] == "donor" and int(r["id"]) < 9}
    rows = []
    for w in range(9):
        data = Path(f"worlds/data/{w:02d}.bin").read_bytes()
        check(len(data)>=2024 and sha256(data).hexdigest()==hashes[w] and
              data.startswith(prefixes[w]), "Invalid home data")
        for label, start in (("support",1624), ("query",1824)):
            rows.append(dict(seed=seed, world=w, phase=label,
                             **evaluate(seed, state, data[start:start+200])))
    print("Finished seed", seed, flush=True)
    return rows


def stats(pairs):
    neutral = fsum(q[0] for _,q in pairs)
    paid = neutral + len(pairs)*BILL
    out = dict(neutral_bits=neutral, paid_bits=paid)
    for label in ("query","support"):
        wins = []
        for group, ids in zip(("self","live","delayed"),GROUPS):
            selected = [min(ids, key=(q if label=="query" else s).__getitem__) for s,q in pairs]
            total = fsum(q[i] for i,(_,q) in zip(selected,pairs,strict=True))
            wins.append(total)
            out[f"{label}_{group}_bits"] = total
            out[f"{label}_{group}_cross_choices"] = sum(i>=5 for i in selected)
        a,b,c = wins
        out[f"{label}_incremental_pct"] = 100*(a-b)/paid
        out[f"{label}_raw_incremental_pct"] = 100*(a-b)/neutral
        out[f"{label}_vs_pool_pct"] = 100*(neutral-b)/paid
        out[f"{label}_vs_delayed_pct"] = 100*(c-b)/paid
    return out


def summarize(rows):
    cells = {}
    for r in rows:
        key = (int(r["seed"]),int(r["world"]),r["phase"])
        v = [float(r[f"path{i}"]) for i in range(25)]
        check(key not in cells and all(isfinite(x) and 0<x<=25600 for x in v) and
              int(r["steps"])==26*51200 and len(bytes.fromhex(r["trace"]))==
              len(bytes.fromhex(r["neutral"]))==32, "Bad receipt")
        cells[key] = v
    check(len(cells)==288,"Incomplete study")
    pairs = {(s,w):(cells[s,w,"support"],cells[s,w,"query"]) for s in SEEDS for w in range(9)}
    pooled = stats(list(pairs.values()))
    homes = {str(w):stats([pairs[s,w] for s in SEEDS]) for w in range(9)}
    seeds = [stats([pairs[s,w] for w in range(9)]) for s in SEEDS]
    ci = {k:_interval([v[k] for v in seeds]) for k in pooled if k.endswith("_pct")}
    return dict(pooled=pooled, homes=homes, paired_seed_95=ci, steps=288*26*51200,
                paths=288*26, decision="implement" if pooled["query_incremental_pct"]>=2 else "omit")


def main():
    with lock():
        signal.signal(signal.SIGTERM,interrupt)
        start, used = time.monotonic(), cpu()
        files = {p:digest(Path(p)) for p in FILES}
        with multiprocessing.get_context("fork").Pool(4,initializer=worker_start) as pool:
            rows = sum(pool.map(run, SEEDS), [])
            pool.close()
            pool.join()
        check(files=={p:digest(Path(p)) for p in FILES}, "Input change")
        summary = summarize(rows)
        ROOT.mkdir(exist_ok=True)
        with (ROOT/"home.csv").open("w",newline="") as f:
            writer = csv.DictWriter(f,fieldnames=rows[0].keys(),lineterminator="\n")
            writer.writeheader()
            writer.writerows(rows)
        summary.update(files=files, home_sha256=digest(ROOT/"home.csv"),
                       elapsed_s=time.monotonic()-start,cpu_s=cpu()-used)
        (ROOT/"summary.json").write_text(json.dumps(summary,indent=2,allow_nan=False)+"\n")
        print(summary["pooled"], summary["decision"], flush=True)


if __name__=="__main__":
    main()
