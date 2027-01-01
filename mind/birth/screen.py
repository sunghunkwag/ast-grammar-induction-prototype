"""Bound decisions made before the first target bit, replaying each trajectory."""
import csv
import json
import multiprocessing
import signal
import time
from math import fsum
from pathlib import Path

from compare import digest, lock
from hiring.run import interrupt, worker_start, protocol
from hiring.stats import SEEDS, _interval
from hiring.controls import check
from judge.birth_screen import measure
from lens.stats import analyze

DEST = Path("birth/results")


def files():
    base = protocol()
    check(base == json.loads(Path("hiring/results/summary.json").read_text())["files"],
          "Changed hiring baseline")
    with Path("lens/results/targets.csv").open() as f:
        prior = analyze(list(csv.DictReader(f)))
    check(not prior["qualified"], "Prior selectors still active")
    for p in ("birth/Makefile","birth/SCREEN.md","birth/screen.py","birth/observer.c",
              "judge/birth_screen.py","judge/oracle.py","build/birth_screen",
              "lens/stats.py","lens/results/targets.csv","hiring/results/donors.csv"):
        base[p] = digest(Path(p))
    return base


def totals(rows):
    full = fsum(r["full"] for r in rows)
    best = fsum(r["best"] for r in rows)
    local = fsum(r["local"] for r in rows)
    charged = full+len(rows)*(1536+32768/65536)
    common = min(fsum(column) for column in zip(*(r["mask_losses"] for r in rows),strict=True))
    return dict(full=full, best=best, local=local, common=common, charged=charged,
                raw_pct=100*(full-best)/full, ceiling_pct=100*(full-best)/charged,
                common_pct=100*(full-common)/charged, local_pct=100*(full-local)/charged)


def summarize(rows):
    check(len(rows)==144 and {(r["seed"],r["world"]) for r in rows}==
          {(s,w) for s in SEEDS for w in range(9)}, "Missing visit")
    for r in rows:
        m = r["mask_losses"]
        check(len(m)==256 and m[0]==r["full"] and m[255]==r["local"] and
              0 < r["best"]==min(m)==m[r["winning_mask"]], "Inconsistent panel")
    t = totals(rows)
    return dict(overall=t, eligible=t["ceiling_pct"]>=2, threshold_pct=2,
                seed_pct=_interval(totals([r for r in rows if r["seed"]==s])["ceiling_pct"]
                                   for s in SEEDS),
                by_world=[totals([r for r in rows if r["world"]==w]) for w in range(9)])


def main():
    with lock():
        signal.signal(signal.SIGTERM,interrupt)
        spec = files()
        t = time.monotonic()
        with multiprocessing.get_context("fork").Pool(4,initializer=worker_start) as pool:
            samples = pool.map(measure,SEEDS)
        rows = [row for records,_ in samples for row in records]
        jobs = [item for _,item in samples]
        check(spec==files(),"Changed protocol")
        result = summarize(rows)
        DEST.mkdir(exist_ok=True)
        out = DEST/"home.csv"
        with out.open("w",newline="") as f:
            writer = csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator="\n")
            writer.writeheader()
            for row in rows:
                writer.writerow(dict(row,mask_losses=json.dumps(row["mask_losses"],separators=(",",":"))))
        result.update(files=spec, home_sha256=digest(out), jobs=jobs,
                      steps=sum(j["steps"] for j in jobs),
                      cpu_seconds=fsum(j["cpu_seconds"] for j in jobs),
                      elapsed=time.monotonic()-t)
        (DEST/"summary.json").write_text(json.dumps(result,indent=2,allow_nan=False)+"\n")
        print(result["overall"],result["seed_pct"],result["eligible"])


if __name__=="__main__":
    main()
