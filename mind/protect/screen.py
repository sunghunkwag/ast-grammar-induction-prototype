"""Evaluate one fixed consolidation decision per home continuation."""
import csv
import json
from math import fsum, isfinite
import multiprocessing
from pathlib import Path
import signal
import time

from compare import digest,lock
from fusion.run import protocol
from hiring.controls import check
from hiring.run import interrupt,worker_start
from hiring.stats import SEEDS,_interval
from judge.protect import measure

DEST = Path("protect/results")
CHARGE = 5504+51200/65536


def files():
    base = protocol()
    check(base==json.loads(Path("fusion/results/study.json").read_text())["files"],"Prior mismatch")
    for p in ("build/protect","protect/observer.c","protect/SCREEN.md","protect/Makefile",
              "judge/protect.py","protect/screen.py","fusion/results/states.csv",
              "hiring/results/states.csv","trust/results/states.csv"):
        base[p] = digest(Path(p))
    return base


def totals(rows):
    base = fsum(r["full"] for r in rows)
    best = fsum(r["best"] for r in rows)
    old = fsum(r["old"] for r in rows)
    paid = base+len(rows)*CHARGE
    return dict(full=base,old=old,best=best,charged=paid,ceiling_pct=100*(base-best)/paid,
                old_pct=100*(base-old)/paid,raw_pct=100*(base-best)/base,
                unique_banks=sum(r["unique_banks"] for r in rows))


def summarize(rows):
    check([(r["seed"],r["world"]) for r in rows]==[(s,w) for s in SEEDS for w in range(9)],
          "Missing visit")
    for r in rows:
        m = r["mask_losses"]
        check(len(m)==128 and m[0]==r["full"] and m[-1]==r["old"] and
              r["best"]==min(m)==m[r["winning_mask"]] and all(isfinite(x) and x>0 for x in m),
              "Invalid mask losses")
        a,b = bytes.fromhex(r["g3_hex"]),bytes.fromhex(r["g4_hex"])
        check(len(a)==len(b)==64 and a[:8]==b[:8],"Invalid birth")
        groups = {}
        for mask,v in enumerate(m):
            key = b"".join((a if mask>>j&1 else b)[8*j+8:8*j+16] for j in range(7))
            check(groups.setdefault(key,v)==v,"Duplicate forecast loss mismatch")
        check(len(groups)==r["unique_banks"],"Incorrect unique count")
    t = totals(rows)
    return dict(overall=t,eligible=t["ceiling_pct"]>=2,threshold_pct=2,
                seed_pct=_interval(totals(rows[i:i+9])["ceiling_pct"] for i in range(0,144,9)),
                by_world=[totals(rows[w::9]) for w in range(9)])


def verify():
    data = json.loads((DEST/"summary.json").read_text())
    check(data["files"]==files() and digest(DEST/"home.csv")==data["home_sha256"],"Changed protocol")
    with (DEST/"home.csv").open() as f:
        rows = [{k:v if k.endswith(("hex","sha256")) else json.loads(v) for k,v in r.items()}
                for r in csv.DictReader(f)]
    check(all(data[k]==v for k,v in summarize(rows).items()),"Changed decision")
    return data


def main():
    with lock():
        signal.signal(signal.SIGTERM,interrupt)
        spec = files()
        wall = time.monotonic()
        with multiprocessing.get_context("fork").Pool(4,initializer=worker_start) as pool:
            samples = pool.map(measure, SEEDS)
        rows = [r for records,_ in samples for r in records]
        jobs = [job for _,job in samples]
        check(files()==spec and sum(j["steps"] for j in jobs)==144*129*51200,"Budget drift")
        result = summarize(rows)
        DEST.mkdir(exist_ok=True)
        out = DEST/"home.csv"
        with out.open("w",newline="") as f:
            writer = csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator="\n")
            writer.writeheader()
            for row in rows:
                writer.writerow(dict(row,mask_losses=json.dumps(row["mask_losses"],separators=(",",":"))))
        result.update(files=spec,home_sha256=digest(out),jobs=jobs,
                      steps=sum(j["steps"] for j in jobs),
                      cpu_seconds=fsum(j["cpu_seconds"] for j in jobs),elapsed=time.monotonic()-wall)
        (DEST/"summary.json").write_text(json.dumps(result,indent=2,allow_nan=False)+"\n")
        print(verify()["overall"],result["eligible"])


if __name__=="__main__":
    main()
